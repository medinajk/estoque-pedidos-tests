# Serviço de Estoque (Aplicação 1)

## O que a aplicação faz

API web (FastAPI) que cadastra produtos e controla quanto de cada um
existe em estoque. É consumida pelo Serviço de Pedidos pela rede
(HTTP), que reserva estoque ao criar um pedido e devolve estoque ao
cancelar um pedido.

Os dados ficam em memória (um dicionário Python), então somem quando a
aplicação é reiniciada — proposital, para manter o código simples.

## Rotas

| Método | Rota | O que faz |
|---|---|---|
| POST | `/produtos` | Cadastra um produto (nome, preço, quantidade) |
| GET | `/produtos/{id}` | Consulta um produto pelo id |
| PATCH | `/produtos/{id}/reservar` | Diminui a quantidade (usado ao criar pedido) |
| PATCH | `/produtos/{id}/devolver` | Aumenta a quantidade (usado ao cancelar pedido) |
| GET | `/health` | Diz se a aplicação está no ar |

## Regras

- Reservar mais do que existe em estoque → HTTP 400 (`estoque_insuficiente`).
- Qualquer operação em produto inexistente → HTTP 404 (`produto_nao_encontrado`).

## Como rodar

```bash
python servico_estoque.py
```
Fica disponível em `http://localhost:8001`. Documentação automática do
FastAPI em `http://localhost:8001/docs`.

## Como testar

```bash
pytest --cov=servico_estoque --cov-report=term-missing
```
