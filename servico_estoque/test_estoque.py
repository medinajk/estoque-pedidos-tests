# =============================================================================
# TESTES UNITÁRIOS - SERVIÇO DE ESTOQUE
# =============================================================================
# Um teste "unitário" testa uma aplicação sozinha. Aqui usamos o
# TestClient do FastAPI, que simula requisições HTTP diretamente contra
# o código da aplicação, sem precisar realmente abrir uma porta de rede.
# Por isso esses testes rodam rápido e não dependem do Serviço de
# Pedidos existir.
# =============================================================================

import pytest
from fastapi.testclient import TestClient

from servico_estoque import app, _resetar_para_teste

cliente = TestClient(app)


@pytest.fixture(autouse=True)
def estoque_limpo():
    """
    Objetivo: rodar antes de CADA teste (autouse=True) para garantir que
    o estoque comece vazio, evitando que um teste interfira no outro.
    """
    _resetar_para_teste()


def test_criar_produto_retorna_201_e_dados_corretos():
    """Objetivo: verificar que criar um produto responde 201 com os dados certos."""
    resposta = cliente.post(
        "/produtos", json={"nome": "Mouse", "preco": 50.0, "quantidade": 10}
    )
    assert resposta.status_code == 201
    corpo = resposta.json()
    assert corpo["nome"] == "Mouse"
    assert corpo["id"] == 1


def test_criar_produto_com_preco_invalido_retorna_422():
    """Objetivo: verificar que a validação recusa preço menor ou igual a zero."""
    resposta = cliente.post(
        "/produtos", json={"nome": "Mouse", "preco": 0, "quantidade": 10}
    )
    assert resposta.status_code == 422


def test_consultar_produto_existente_retorna_200():
    """Objetivo: verificar que consultar um produto cadastrado retorna seus dados."""
    cliente.post("/produtos", json={"nome": "Teclado", "preco": 120.0, "quantidade": 5})
    resposta = cliente.get("/produtos/1")
    assert resposta.status_code == 200
    assert resposta.json()["nome"] == "Teclado"


def test_consultar_produto_inexistente_retorna_404():
    """Objetivo: verificar que consultar um id inválido responde 404."""
    resposta = cliente.get("/produtos/999")
    assert resposta.status_code == 404


def test_reservar_diminui_a_quantidade():
    """Objetivo: verificar que reservar estoque via HTTP diminui a quantidade."""
    cliente.post("/produtos", json={"nome": "Monitor", "preco": 800.0, "quantidade": 10})
    resposta = cliente.patch("/produtos/1/reservar", json={"quantidade": 3})
    assert resposta.status_code == 200
    assert resposta.json()["quantidade"] == 7


def test_reservar_sem_estoque_suficiente_retorna_400():
    """Objetivo: verificar que a API recusa reservar mais do que existe (400)."""
    cliente.post("/produtos", json={"nome": "Cadeira", "preco": 500.0, "quantidade": 2})
    resposta = cliente.patch("/produtos/1/reservar", json={"quantidade": 5})
    assert resposta.status_code == 400


def test_reservar_produto_inexistente_retorna_404():
    """Objetivo: verificar que reservar em um produto que não existe responde 404."""
    resposta = cliente.patch("/produtos/999/reservar", json={"quantidade": 1})
    assert resposta.status_code == 404


def test_devolver_aumenta_a_quantidade():
    """Objetivo: verificar que devolver estoque via HTTP aumenta a quantidade."""
    cliente.post("/produtos", json={"nome": "SSD", "preco": 300.0, "quantidade": 5})
    cliente.patch("/produtos/1/reservar", json={"quantidade": 5})
    resposta = cliente.patch("/produtos/1/devolver", json={"quantidade": 5})
    assert resposta.status_code == 200
    assert resposta.json()["quantidade"] == 5


def test_devolver_produto_inexistente_retorna_404():
    """Objetivo: verificar que devolver em um produto que não existe responde 404."""
    resposta = cliente.patch("/produtos/999/devolver", json={"quantidade": 1})
    assert resposta.status_code == 404


def test_health_retorna_200():
    """Objetivo: verificar que a rota de healthcheck responde 200 com status ok."""
    resposta = cliente.get("/health")
    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}
