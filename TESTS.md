# Objetivo de cada teste

Cada teste também tem um comentário no código, logo acima da função,
explicando seu objetivo. Este documento reúne todos em um só lugar.

## 1. `servico_estoque/test_estoque.py` — 10 testes unitários

Testam a Aplicação 1 (Estoque) sozinha, usando o `TestClient` do
FastAPI (simula requisições HTTP sem precisar abrir uma porta de rede).

| Teste | Objetivo |
|---|---|
| `test_criar_produto_retorna_201_e_dados_corretos` | Criar produto responde 201 com os dados certos |
| `test_criar_produto_com_preco_invalido_retorna_422` | Preço ≤ 0 é rejeitado pela validação |
| `test_consultar_produto_existente_retorna_200` | Consulta retorna os dados do produto |
| `test_consultar_produto_inexistente_retorna_404` | Consulta a um id inválido responde 404 |
| `test_reservar_diminui_a_quantidade` | Reservar via HTTP diminui a quantidade |
| `test_reservar_sem_estoque_suficiente_retorna_400` | Reservar mais do que existe responde 400 |
| `test_reservar_produto_inexistente_retorna_404` | Reservar em produto inexistente responde 404 |
| `test_devolver_aumenta_a_quantidade` | Devolver via HTTP aumenta a quantidade |
| `test_devolver_produto_inexistente_retorna_404` | Devolver em produto inexistente responde 404 |
| `test_health_retorna_200` | Rota de healthcheck responde 200 |

## 2. `servico_pedidos/test_pedidos.py` — 9 testes unitários

Testam a Aplicação 2 (Pedidos) sozinha. As chamadas para o Serviço de
Estoque (`cliente_estoque.py`) são substituídas por respostas falsas
com `monkeypatch`, para não depender do outro serviço estar no ar.

| Teste | Objetivo |
|---|---|
| `test_criar_pedido_retorna_201_quando_estoque_aceita` | Pedido criado (201) quando o Estoque aceita |
| `test_criar_pedido_retorna_409_quando_estoque_insuficiente` | 400 do Estoque vira 409 aqui |
| `test_criar_pedido_retorna_404_quando_produto_nao_existe` | 404 do Estoque vira 404 aqui |
| `test_consultar_pedido_existente_retorna_200` | Consulta retorna os dados do pedido |
| `test_consultar_pedido_inexistente_retorna_404` | Consulta a um id inválido responde 404 |
| `test_cancelar_pedido_devolve_estoque_e_atualiza_status` | Cancelar chama devolver_produto() e muda o status |
| `test_cancelar_pedido_inexistente_retorna_404` | Cancelar pedido inválido responde 404 |
| `test_cancelar_pedido_ja_cancelado_retorna_409` | Não é possível cancelar duas vezes |
| `test_health_retorna_200` | Rota de healthcheck responde 200 |

## 3. `testes_integracao/test_integracao.py` — 4 testes de integração

Sobem o Serviço de Estoque e o Serviço de Pedidos como servidores web
**reais**, em portas diferentes (8101 e 8102), e fazem chamadas HTTP de
verdade contra o Serviço de Pedidos — que por sua vez chama o Serviço
de Estoque real pela rede. Nada aqui é simulado.

| Teste | Objetivo |
|---|---|
| `test_os_dois_servicos_sobem_e_respondem` | Confirmar que as duas aplicações realmente estão no ar |
| `test_criar_pedido_reserva_estoque_de_verdade` | **Fluxo principal**: criar pedido reduz o estoque real |
| `test_pedido_e_recusado_quando_estoque_real_nao_tem_saldo` | Estoque real recusa e o pedido responde 409 |
| `test_cancelar_pedido_devolve_estoque_de_verdade` | **Segundo fluxo**: cancelar devolve o estoque real |

## Resumo

| Suíte | Testes | Cobertura |
|---|---:|---:|
| Estoque (unitários) | 10 | 100% |
| Pedidos (unitários, com `cliente_estoque`) | 9 | 96%¹ |
| Integração | 4 | — |
| **Total** | **23** | |

¹ As duas linhas não cobertas em `cliente_estoque.py` são as chamadas
HTTP reais (`requests.patch(...)`), que ficam de fora dos testes
unitários de propósito (eles simulam essas chamadas). Essas mesmas
linhas são exercitadas de verdade pelos testes de integração.
