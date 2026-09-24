# =============================================================================
# SERVIÇO DE PEDIDOS (Aplicação 2)
# =============================================================================
# Aplicação web (FastAPI) responsável por criar, consultar e cancelar
# pedidos. Ela NÃO controla estoque sozinha: para cada pedido criado,
# chama o Serviço de Estoque (Aplicação 1) pela rede, usando as funções
# de cliente_estoque.py, para reservar a quantidade pedida. Ao cancelar
# um pedido, chama o Serviço de Estoque de novo, para devolver a
# quantidade.
#
# É essa chamada HTTP real entre as duas aplicações que os testes de
# integração (pasta ../testes_integracao) verificam.
#
# Para rodar esta aplicação sozinha (o Serviço de Estoque precisa estar
# rodando também, na porta 8001):
#   python servico_pedidos.py
# (ela sobe em http://localhost:8002)
# =============================================================================

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

import cliente_estoque

app = FastAPI(title="Serviço de Pedidos")

# -----------------------------------------------------------------------
# "Banco de dados" em memória (mesma ideia do Serviço de Estoque)
# -----------------------------------------------------------------------
pedidos = {}
proximo_id = 1


def _resetar_para_teste():
    """Função auxiliar usada SOMENTE pelos testes, para limpar os pedidos entre um teste e outro."""
    global proximo_id
    pedidos.clear()
    proximo_id = 1


class PedidoEntrada(BaseModel):
    """Formato esperado ao criar um pedido novo."""
    produto_id: int
    quantidade: int = Field(gt=0)


@app.post("/pedidos", status_code=201)
def criar_pedido(dados: PedidoEntrada):
    """
    Cria um pedido, mas só depois de reservar o estoque necessário no
    Serviço de Estoque (chamada HTTP real, via cliente_estoque).

    - Se o Estoque disser que o produto não existe -> 404
    - Se o Estoque disser que não há saldo suficiente -> 409
    - Caso contrário, o pedido é criado como "confirmado"
    """
    global proximo_id

    resposta_estoque = cliente_estoque.reservar_produto(
        dados.produto_id, dados.quantidade
    )

    if resposta_estoque.status_code == 404:
        raise HTTPException(status_code=404, detail="produto_nao_encontrado")
    if resposta_estoque.status_code == 400:
        raise HTTPException(status_code=409, detail="estoque_insuficiente")

    pedido = {
        "id": proximo_id,
        "produto_id": dados.produto_id,
        "quantidade": dados.quantidade,
        "status": "confirmado",
    }
    pedidos[proximo_id] = pedido
    proximo_id += 1
    return pedido


@app.get("/pedidos/{pedido_id}")
def consultar_pedido(pedido_id: int):
    """Busca um pedido pelo id. Se não existir, responde 404."""
    pedido = pedidos.get(pedido_id)
    if pedido is None:
        raise HTTPException(status_code=404, detail="pedido_nao_encontrado")
    return pedido


@app.post("/pedidos/{pedido_id}/cancelar")
def cancelar_pedido(pedido_id: int):
    """
    Cancela um pedido e devolve a quantidade reservada ao Serviço de
    Estoque (chamada HTTP real, via cliente_estoque).

    - 404 se o pedido não existir
    - 409 se o pedido já estiver cancelado
    """
    pedido = pedidos.get(pedido_id)
    if pedido is None:
        raise HTTPException(status_code=404, detail="pedido_nao_encontrado")
    if pedido["status"] == "cancelado":
        raise HTTPException(status_code=409, detail="pedido_ja_cancelado")

    cliente_estoque.devolver_produto(pedido["produto_id"], pedido["quantidade"])

    pedido["status"] = "cancelado"
    return pedido


@app.get("/health")
def health():
    """Rota simples só para dizer 'estou no ar' (usada pelos testes de integração)."""
    return {"status": "ok"}


if __name__ == "__main__":  # pragma: no cover - só roda ao executar o arquivo manualmente
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8002)
