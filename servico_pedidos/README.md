# Serviço de Pedidos (Aplicação 2)

## O que a aplicação faz

API web (FastAPI) que cria, consulta e cancela pedidos. **Depende do
Serviço de Estoque**: ao criar um pedido, chama o Estoque pela rede
(HTTP) para reservar a quantidade; ao cancelar, chama o Estoque para
devolver a quantidade. Essas chamadas ficam concentradas em
`cliente_estoque.py`.

## Rotas

| Método | Rota | O que faz |
|---|---|---|
| POST | `/pedidos` | Cria um pedido (reserva estoque no outro serviço) |
| GET | `/pedidos/{id}` | Consulta um pedido pelo id |
| POST | `/pedidos/{id}/cancelar` | Cancela e devolve o estoque |
| GET | `/health` | Diz se a aplicação está no ar |

## Regras

- Produto inexistente no Estoque → HTTP 404.
- Estoque insuficiente → HTTP 409.
- Cancelar pedido já cancelado → HTTP 409.

## Arquivos

- `servico_pedidos.py` — rotas e regras de negócio.
- `cliente_estoque.py` — as duas funções que fazem as chamadas HTTP
  reais para o Serviço de Estoque.
- `test_pedidos.py` — testes unitários (usam versões falsas das
  funções de `cliente_estoque.py`, veja abaixo).

## Por que os testes unitários "fingem" o Serviço de Estoque

Um teste unitário deve testar só esta aplicação, sem depender do
Serviço de Estoque estar rodando. Por isso, em `test_pedidos.py`,
substituímos temporariamente as funções `reservar_produto` e
`devolver_produto` de `cliente_estoque.py` por versões falsas
(usando `monkeypatch`, um recurso do pytest), que devolvem a resposta
que quisermos para cada teste.

Os testes de integração (pasta `../testes_integracao`) usam o Serviço
de Estoque real, rodando de verdade — é lá que garantimos que as duas
aplicações realmente conversam direito.

## Como rodar

Com o Serviço de Estoque já rodando na porta 8001:
```bash
python servico_pedidos.py
```
Fica disponível em `http://localhost:8002`.

## Como testar

```bash
pytest --cov=servico_pedidos --cov=cliente_estoque --cov-report=term-missing
```
