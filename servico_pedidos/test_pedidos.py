# =============================================================================
# TESTES UNITÁRIOS - SERVIÇO DE PEDIDOS
# =============================================================================
# Testam só esta aplicação. As chamadas para o Serviço de Estoque (as
# funções de cliente_estoque.py) são substituídas por versões falsas
# usando monkeypatch, para que estes testes não dependam do outro
# serviço estar rodando.
# =============================================================================

import pytest
from fastapi.testclient import TestClient

import cliente_estoque
from servico_pedidos import app, _resetar_para_teste

cliente = TestClient(app)


class RespostaFalsa:
    """
    Imita um objeto de resposta HTTP (o que requests.patch(...)
    normalmente devolve), mas só com o campo que usamos: status_code.
    Usada para simular as respostas do Serviço de Estoque nos testes.
    """
    def __init__(self, status_code):
        self.status_code = status_code


@pytest.fixture(autouse=True)
def pedidos_limpos():
    """Objetivo: garantir que cada teste comece com a lista de pedidos vazia."""
    _resetar_para_teste()


def test_criar_pedido_retorna_201_quando_estoque_aceita(monkeypatch):
    """Objetivo: verificar que o pedido é criado (201) quando o Estoque aceita a reserva."""
    monkeypatch.setattr(
        cliente_estoque, "reservar_produto", lambda produto_id, quantidade: RespostaFalsa(200)
    )
    resposta = cliente.post("/pedidos", json={"produto_id": 1, "quantidade": 2})
    assert resposta.status_code == 201
    assert resposta.json()["status"] == "confirmado"


def test_criar_pedido_retorna_409_quando_estoque_insuficiente(monkeypatch):
    """Objetivo: verificar que a API traduz 'sem estoque' (400 do Estoque) em 409 aqui."""
    monkeypatch.setattr(
        cliente_estoque, "reservar_produto", lambda produto_id, quantidade: RespostaFalsa(400)
    )
    resposta = cliente.post("/pedidos", json={"produto_id": 1, "quantidade": 999})
    assert resposta.status_code == 409


def test_criar_pedido_retorna_404_quando_produto_nao_existe(monkeypatch):
    """Objetivo: verificar que a API traduz 'produto inexistente' (404 do Estoque) em 404 aqui."""
    monkeypatch.setattr(
        cliente_estoque, "reservar_produto", lambda produto_id, quantidade: RespostaFalsa(404)
    )
    resposta = cliente.post("/pedidos", json={"produto_id": 999, "quantidade": 1})
    assert resposta.status_code == 404


def test_consultar_pedido_existente_retorna_200(monkeypatch):
    """Objetivo: verificar que consultar um pedido criado retorna os dados corretos."""
    monkeypatch.setattr(
        cliente_estoque, "reservar_produto", lambda produto_id, quantidade: RespostaFalsa(200)
    )
    criado = cliente.post("/pedidos", json={"produto_id": 3, "quantidade": 1}).json()
    resposta = cliente.get(f"/pedidos/{criado['id']}")
    assert resposta.status_code == 200
    assert resposta.json()["produto_id"] == 3


def test_consultar_pedido_inexistente_retorna_404():
    """Objetivo: verificar que consultar um pedido inválido responde 404."""
    resposta = cliente.get("/pedidos/999")
    assert resposta.status_code == 404


def test_cancelar_pedido_devolve_estoque_e_atualiza_status(monkeypatch):
    """Objetivo: verificar que cancelar chama devolver_produto() e muda o status para 'cancelado'."""
    monkeypatch.setattr(
        cliente_estoque, "reservar_produto", lambda produto_id, quantidade: RespostaFalsa(200)
    )
    chamadas_devolver = []
    monkeypatch.setattr(
        cliente_estoque,
        "devolver_produto",
        lambda produto_id, quantidade: chamadas_devolver.append((produto_id, quantidade)),
    )

    criado = cliente.post("/pedidos", json={"produto_id": 5, "quantidade": 3}).json()
    resposta = cliente.post(f"/pedidos/{criado['id']}/cancelar")

    assert resposta.status_code == 200
    assert resposta.json()["status"] == "cancelado"
    assert chamadas_devolver == [(5, 3)]


def test_cancelar_pedido_inexistente_retorna_404():
    """Objetivo: verificar que cancelar um pedido inválido responde 404."""
    resposta = cliente.post("/pedidos/999/cancelar")
    assert resposta.status_code == 404


def test_cancelar_pedido_ja_cancelado_retorna_409(monkeypatch):
    """Objetivo: verificar que não é possível cancelar o mesmo pedido duas vezes."""
    monkeypatch.setattr(
        cliente_estoque, "reservar_produto", lambda produto_id, quantidade: RespostaFalsa(200)
    )
    monkeypatch.setattr(
        cliente_estoque, "devolver_produto", lambda produto_id, quantidade: RespostaFalsa(200)
    )

    criado = cliente.post("/pedidos", json={"produto_id": 1, "quantidade": 1}).json()
    cliente.post(f"/pedidos/{criado['id']}/cancelar")
    resposta = cliente.post(f"/pedidos/{criado['id']}/cancelar")

    assert resposta.status_code == 409


def test_health_retorna_200():
    """Objetivo: verificar que a rota de healthcheck responde 200 com status ok."""
    resposta = cliente.get("/health")
    assert resposta.status_code == 200
