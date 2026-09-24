# =============================================================================
# SERVIÇO DE ESTOQUE (Aplicação 1)
# =============================================================================
# Este arquivo é uma aplicação web (API) feita com FastAPI. Ela guarda os
# produtos e a quantidade de cada um em estoque, e expõe isso através de
# rotas HTTP (endpoints) que outra aplicação pode chamar pela rede.
#
# É esta aplicação que o Serviço de Pedidos (Aplicação 2) chama quando
# precisa reservar ou devolver estoque. Essa comunicação entre as duas
# aplicações é o que os testes de integração (pasta testes_integracao/)
# verificam.
#
# Para rodar esta aplicação sozinha:
#   python servico_estoque.py
# (ela sobe em http://localhost:8001)
# =============================================================================

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# Cria a aplicação FastAPI. É esse objeto "app" que o uvicorn (servidor
# web) usa para saber quais rotas existem e como respondê-las.
app = FastAPI(title="Serviço de Estoque")

# -----------------------------------------------------------------------
# "Banco de dados" em memória
# -----------------------------------------------------------------------
# Para manter o trabalho simples, os produtos ficam guardados apenas na
# memória do programa (um dicionário), em vez de um banco de dados de
# verdade. Isso significa que os dados somem quando a aplicação é
# reiniciada — o que é aceitável para fins didáticos.
produtos = {}       # dicionário: id do produto -> dados do produto
proximo_id = 1       # contador simples para gerar um id novo a cada produto


def _resetar_para_teste():
    """
    Função auxiliar usada SOMENTE pelos testes, para garantir que cada
    teste comece com o estoque vazio (sem isso, um teste poderia
    "herdar" produtos criados por outro teste anterior).
    """
    global proximo_id
    produtos.clear()
    proximo_id = 1


# -----------------------------------------------------------------------
# Modelos de dados (definem o formato esperado do JSON de entrada)
# -----------------------------------------------------------------------

class ProdutoEntrada(BaseModel):
    """Formato esperado ao CRIAR um produto novo."""
    nome: str
    preco: float = Field(gt=0)          # preço precisa ser maior que zero
    quantidade: int = Field(ge=0)        # quantidade não pode ser negativa


class Quantidade(BaseModel):
    """Formato esperado para reservar ou devolver estoque."""
    quantidade: int = Field(gt=0)        # sempre uma quantidade positiva


# -----------------------------------------------------------------------
# Rotas (endpoints) da API
# -----------------------------------------------------------------------

@app.post("/produtos", status_code=201)
def criar_produto(dados: ProdutoEntrada):
    """Cadastra um produto novo e devolve os dados dele (com o id gerado)."""
    global proximo_id
    produto = {
        "id": proximo_id,
        "nome": dados.nome,
        "preco": dados.preco,
        "quantidade": dados.quantidade,
    }
    produtos[proximo_id] = produto
    proximo_id += 1
    return produto


@app.get("/produtos/{produto_id}")
def consultar_produto(produto_id: int):
    """Busca um produto pelo id. Se não existir, responde 404."""
    produto = produtos.get(produto_id)
    if produto is None:
        raise HTTPException(status_code=404, detail="produto_nao_encontrado")
    return produto


@app.patch("/produtos/{produto_id}/reservar")
def reservar(produto_id: int, dados: Quantidade):
    """
    Diminui a quantidade em estoque (chamado pelo Serviço de Pedidos ao
    criar um pedido).
    - 404 se o produto não existir
    - 400 se não houver quantidade suficiente
    """
    produto = produtos.get(produto_id)
    if produto is None:
        raise HTTPException(status_code=404, detail="produto_nao_encontrado")
    if produto["quantidade"] < dados.quantidade:
        raise HTTPException(status_code=400, detail="estoque_insuficiente")
    produto["quantidade"] -= dados.quantidade
    return produto


@app.patch("/produtos/{produto_id}/devolver")
def devolver(produto_id: int, dados: Quantidade):
    """
    Aumenta a quantidade em estoque (chamado pelo Serviço de Pedidos ao
    cancelar um pedido). Responde 404 se o produto não existir.
    """
    produto = produtos.get(produto_id)
    if produto is None:
        raise HTTPException(status_code=404, detail="produto_nao_encontrado")
    produto["quantidade"] += dados.quantidade
    return produto


@app.get("/health")
def health():
    """
    Rota simples só para dizer 'estou no ar'. É usada pelos testes de
    integração para saber quando esta aplicação já terminou de subir.
    """
    return {"status": "ok"}


# -----------------------------------------------------------------------
# Permite rodar esta aplicação diretamente com: python servico_estoque.py
# -----------------------------------------------------------------------
if __name__ == "__main__":  # pragma: no cover - só roda ao executar o arquivo manualmente
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)
