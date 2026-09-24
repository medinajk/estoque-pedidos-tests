# Sistema de Estoque e Pedidos (com HTTP)

Duas aplicações web (FastAPI) independentes, cada uma rodando em sua
própria porta, que se comunicam pela rede usando HTTP.

```
┌─────────────────────┐        HTTP         ┌──────────────────────┐
│  Serviço de Pedidos   │ ──────────────────▶ │  Serviço de Estoque    │
│  (porta 8002)         │  reservar/devolver   │  (porta 8001)          │
│  cria/cancela pedidos │                      │  guarda produtos        │
└─────────────────────┘                      └──────────────────────┘
```

O Serviço de Pedidos **depende** do Serviço de Estoque: ao criar um
pedido, reserva estoque via HTTP; ao cancelar, devolve estoque via
HTTP. É essa comunicação real entre as duas aplicações que os testes
de integração verificam.

## Estrutura

```
project_http_simples/
├── servico_estoque/
│   ├── servico_estoque.py     # aplicação FastAPI (código testado)
│   ├── test_estoque.py        # 10 testes unitários
│   └── README.md
├── servico_pedidos/
│   ├── servico_pedidos.py     # aplicação FastAPI (código testado)
│   ├── cliente_estoque.py     # as chamadas HTTP para o Serviço de Estoque
│   ├── test_pedidos.py        # 9 testes unitários
│   └── README.md
├── testes_integracao/
│   └── test_integracao.py     # 4 testes com as duas aplicações reais no ar
├── requirements.txt
├── TESTS.md                    # objetivo de cada um dos 23 testes
└── README.md                    # este arquivo
```

## Como rodar as aplicações (para demonstração ao professor)

Terminal 1:
```bash
cd servico_estoque
pip install -r ../requirements.txt
python servico_estoque.py
```

Terminal 2:
```bash
cd servico_pedidos
python servico_pedidos.py
```

Com as duas rodando, dá pra testar pelo navegador em
`http://localhost:8001/docs` (Estoque) e `http://localhost:8002/docs`
(Pedidos) — o FastAPI gera essa tela de testes automaticamente.

## Como rodar os testes

Testes unitários do Estoque:
```bash
cd servico_estoque
pytest --cov=servico_estoque --cov-report=term-missing
# 10 testes, 100% de cobertura
```

Testes unitários do Pedidos:
```bash
cd servico_pedidos
pytest --cov=servico_pedidos --cov=cliente_estoque --cov-report=term-missing
# 9 testes, 96% de cobertura
```

Testes de integração (as duas aplicações reais, ao mesmo tempo):
```bash
cd testes_integracao
pytest -v
# 4 testes
```

O objetivo de cada teste está detalhado em [`TESTS.md`](TESTS.md).

## Cobertura obtida

| Aplicação | Cobertura |
|---|---:|
| Serviço de Estoque | 100% |
| Serviço de Pedidos (+ cliente HTTP) | 96% |

Ambas acima do mínimo de 90% exigido.
