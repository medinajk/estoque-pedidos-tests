# =============================================================================
# CLIENTE DO SERVIÇO DE ESTOQUE
# =============================================================================
# Este arquivo tem só duas funções simples, usadas pelo Serviço de
# Pedidos para fazer chamadas HTTP de verdade para o Serviço de
# Estoque (outra aplicação, rodando em outra porta).
#
# Concentrar essas chamadas aqui, em vez de espalhar "requests.patch(...)"
# pelo código do Serviço de Pedidos, tem uma vantagem para os testes:
# nos testes UNITÁRIOS de pedidos, conseguimos substituir (mockar)
# só estas duas funções por versões falsas, sem precisar que o Serviço
# de Estoque esteja rodando de verdade.
# =============================================================================

import os
import requests

# Endereço onde o Serviço de Estoque está rodando. Pode ser configurado
# por variável de ambiente (útil nos testes de integração, que usam uma
# porta diferente da padrão).
URL_BASE = os.environ.get("ESTOQUE_SERVICE_URL", "http://localhost:8001")


def reservar_produto(produto_id: int, quantidade: int):
    """
    Pede ao Serviço de Estoque para reservar (diminuir) uma quantidade.
    Devolve o objeto de resposta HTTP (quem chamou decide o que fazer
    com o status_code: 200 = ok, 400 = sem estoque, 404 = não existe).
    """
    return requests.patch(
        f"{URL_BASE}/produtos/{produto_id}/reservar",
        json={"quantidade": quantidade},
        timeout=5,
    )


def devolver_produto(produto_id: int, quantidade: int):
    """
    Pede ao Serviço de Estoque para devolver (aumentar) uma quantidade.
    Devolve o objeto de resposta HTTP.
    """
    return requests.patch(
        f"{URL_BASE}/produtos/{produto_id}/devolver",
        json={"quantidade": quantidade},
        timeout=5,
    )
