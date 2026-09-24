# =============================================================================
# TESTES DE INTEGRAÇÃO - SERVIÇO DE ESTOQUE + SERVIÇO DE PEDIDOS
# =============================================================================
# Diferente dos testes unitários (que simulam o outro serviço), aqui
# sobem as DUAS aplicações como servidores web DE VERDADE, cada uma em
# uma porta, e fazemos chamadas HTTP reais contra o Serviço de Pedidos
# — que por sua vez chama o Serviço de Estoque real pela rede.
#
# Isso prova que as duas aplicações, funcionando juntas de verdade, se
# comportam como esperado.
# =============================================================================

import os
import sys
import time
import threading

import pytest
import requests
import uvicorn

# Cada aplicação mora numa pasta diferente. Adicionamos as duas ao
# caminho de busca de módulos do Python para poder importá-las aqui.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "servico_estoque"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "servico_pedidos"))

# Portas diferentes das usadas em "produção" (8001/8002), só para não
# conflitar caso alguém já esteja rodando as aplicações manualmente.
PORTA_ESTOQUE = 8101
PORTA_PEDIDOS = 8102
URL_ESTOQUE = f"http://127.0.0.1:{PORTA_ESTOQUE}"
URL_PEDIDOS = f"http://127.0.0.1:{PORTA_PEDIDOS}"

# O Serviço de Pedidos descobre onde está o Serviço de Estoque através
# desta variável de ambiente (veja cliente_estoque.py). Precisamos
# configurá-la ANTES de importar o Serviço de Pedidos.
os.environ["ESTOQUE_SERVICE_URL"] = URL_ESTOQUE

from servico_estoque import app as app_estoque, _resetar_para_teste as resetar_estoque
from servico_pedidos import app as app_pedidos, _resetar_para_teste as resetar_pedidos


def _rodar_servidor_em_thread(app, porta):
    """
    Sobe uma aplicação FastAPI em uma thread separada, usando uvicorn,
    para que ela responda a requisições HTTP reais enquanto os testes
    rodam. Devolve o objeto do servidor, para podermos pará-lo depois.
    """
    config = uvicorn.Config(app, host="127.0.0.1", port=porta, log_level="warning")
    servidor = uvicorn.Server(config)
    thread = threading.Thread(target=servidor.run, daemon=True)
    thread.start()
    return servidor


def _esperar_ficar_no_ar(url, tentativas=50):
    """Espera até a rota /health responder 200, para saber que o servidor já subiu."""
    for _ in range(tentativas):
        try:
            if requests.get(f"{url}/health", timeout=1).status_code == 200:
                return
        except requests.exceptions.ConnectionError:
            pass
        time.sleep(0.1)
    raise RuntimeError(f"Servidor em {url} não respondeu a tempo.")


@pytest.fixture(scope="module")
def dois_servicos_no_ar():
    """
    Objetivo: subir as duas aplicações reais uma única vez para toda a
    suíte de integração (é mais rápido que subir e derrubar a cada
    teste), e garantir que elas sejam encerradas ao final.
    """
    servidor_estoque = _rodar_servidor_em_thread(app_estoque, PORTA_ESTOQUE)
    servidor_pedidos = _rodar_servidor_em_thread(app_pedidos, PORTA_PEDIDOS)

    _esperar_ficar_no_ar(URL_ESTOQUE)
    _esperar_ficar_no_ar(URL_PEDIDOS)

    yield

    servidor_estoque.should_exit = True
    servidor_pedidos.should_exit = True


@pytest.fixture
def produto_no_estoque_real(dois_servicos_no_ar):
    """
    Objetivo: para cada teste, limpar os dados dos dois serviços e
    cadastrar um produto novo no Estoque real, pronto para ser usado
    nos testes de pedidos.
    """
    resetar_estoque()
    resetar_pedidos()
    resposta = requests.post(
        f"{URL_ESTOQUE}/produtos",
        json={"nome": "Produto Teste", "preco": 100.0, "quantidade": 10},
    )
    return resposta.json()


def test_os_dois_servicos_sobem_e_respondem(dois_servicos_no_ar):
    """Objetivo: confirmar que as duas aplicações realmente estão no ar, cada uma na sua porta."""
    assert requests.get(f"{URL_ESTOQUE}/health").status_code == 200
    assert requests.get(f"{URL_PEDIDOS}/health").status_code == 200


def test_criar_pedido_reserva_estoque_de_verdade(produto_no_estoque_real):
    """
    Objetivo (fluxo principal): confirmar que criar um pedido no
    Serviço de Pedidos realmente diminui o estoque no Serviço de
    Estoque — duas aplicações separadas, conversando pela rede.
    """
    produto_id = produto_no_estoque_real["id"]

    resposta_pedido = requests.post(
        f"{URL_PEDIDOS}/pedidos", json={"produto_id": produto_id, "quantidade": 3}
    )
    assert resposta_pedido.status_code == 201

    produto_atualizado = requests.get(f"{URL_ESTOQUE}/produtos/{produto_id}").json()
    assert produto_atualizado["quantidade"] == 7  # 10 - 3


def test_pedido_e_recusado_quando_estoque_real_nao_tem_saldo(produto_no_estoque_real):
    """Objetivo: confirmar que o Estoque real recusa e o Pedido responde 409 (sem alterar o estoque)."""
    produto_id = produto_no_estoque_real["id"]

    resposta = requests.post(
        f"{URL_PEDIDOS}/pedidos", json={"produto_id": produto_id, "quantidade": 999}
    )
    assert resposta.status_code == 409

    produto_atualizado = requests.get(f"{URL_ESTOQUE}/produtos/{produto_id}").json()
    assert produto_atualizado["quantidade"] == 10  # não mudou


def test_cancelar_pedido_devolve_estoque_de_verdade(produto_no_estoque_real):
    """
    Objetivo (segundo fluxo crítico): confirmar que cancelar um pedido
    devolve a quantidade ao estoque real, através de uma chamada HTTP
    real entre as duas aplicações.
    """
    produto_id = produto_no_estoque_real["id"]

    pedido = requests.post(
        f"{URL_PEDIDOS}/pedidos", json={"produto_id": produto_id, "quantidade": 4}
    ).json()

    resposta_cancelamento = requests.post(f"{URL_PEDIDOS}/pedidos/{pedido['id']}/cancelar")
    assert resposta_cancelamento.status_code == 200

    produto_atualizado = requests.get(f"{URL_ESTOQUE}/produtos/{produto_id}").json()
    assert produto_atualizado["quantidade"] == 10  # devolvido integralmente
