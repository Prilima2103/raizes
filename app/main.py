import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi

from app.api.documentacao import favicon, pagina_swagger
from app.api.erros import registrar_tratadores
from app.api.rotas.governanca import auditoria, relatorios
from app.api.rotas.auth import router as auth_router
from app.api.rotas.catalogo import produtos, promocoes, unidades
from app.api.rotas.estoque import router as estoque_router
from app.api.rotas.fidelidade import router as fidelidade_router
from app.api.rotas.pagamentos import router as pagamento_router
from app.api.rotas.pedidos import router as pedido_router
from app.api.rotas.usuarios import router as usuario_router
from app.core.config import settings
from app.infrastructure.database import inicializar_banco

logger = logging.getLogger("raizes")


@asynccontextmanager
async def ciclo_de_vida(_app: FastAPI):
    inicializar_banco()
    logger.info("Base pronta em %s", settings.database_url)
    yield


DESCRICAO = f"""
**{settings.aluno_nome}** · RU **{settings.aluno_ru}**

Back-end da rede de lanchonetes **Raízes do Nordeste**.

O contrato cobre pedido em vários canais, estoque por unidade, pagamento simulado, fidelidade com consentimento e auditoria.

### Como experimentar
1. Em **POST /auth/login**, entre com `maria.cliente@email.com` e `Cliente@123`.
2. Copie o `accessToken`.
3. Clique em **Authorize** e cole o token. Ele permanece depois de atualizar a página.
4. Crie um pedido em **POST /pedidos** e conclua em **POST /pagamentos/mock**.

O campo **canalPedido** é obrigatório na criação e pode filtrar a listagem: `APP`, `TOTEM`, `BALCAO`, `PICKUP` ou `WEB`.
"""

TAGS = [
    {"name": "Auth", "description": "Login, renovação do token e saída da sessão."},
    {"name": "Pedidos", "description": "Criação, consulta e andamento do pedido na unidade."},
    {"name": "Pagamentos", "description": "Gateway simulado: aprovação, recusa ou falha, sem cartão real."},
    {"name": "Unidades", "description": "Lojas da rede. Consulta pública."},
    {"name": "Produtos", "description": "Cardápio e preço de referência. Consulta pública."},
    {"name": "Promoções", "description": "Campanhas vigentes. Consulta pública."},
    {"name": "Estoque", "description": "Saldo e movimentação por produto e unidade."},
    {"name": "Fidelidade", "description": "Pontos e consentimento para uso de dados."},
    {"name": "Usuários", "description": "Cadastro e papéis. O cliente pode se registrar sem token."},
    {"name": "Auditoria", "description": "Trilha das ações sensíveis, visível à gestão."},
    {"name": "Relatórios", "description": "Indicadores operacionais da rede."},
    {"name": "Sistema", "description": "Saúde da API e índice dos endereços principais."},
]

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=DESCRICAO,
    openapi_tags=TAGS,
    docs_url=None,
    lifespan=ciclo_de_vida,
    servers=[{"url": "http://127.0.0.1:8000", "description": "Ambiente local"}],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def contexto_da_requisicao(request: Request, call_next):
    request.state.request_id = str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Request-Id"] = request.state.request_id
    logger.info("%s %s -> %s", request.method, request.url.path, response.status_code)
    return response


registrar_tratadores(app)
app.include_router(auth_router)
app.include_router(usuario_router)
app.include_router(unidades)
app.include_router(produtos)
app.include_router(promocoes)
app.include_router(estoque_router)
app.include_router(pedido_router)
app.include_router(pagamento_router)
app.include_router(fidelidade_router)
app.include_router(auditoria)
app.include_router(relatorios)


@app.get("/docs", include_in_schema=False)
def documentacao():
    return pagina_swagger()


@app.get("/favicon.svg", include_in_schema=False)
def icone():
    return favicon()


@app.get("/health", tags=["Sistema"], summary="Saúde da API")
def health():
    return {"status": "ok", "servico": settings.app_name}


@app.get("/", tags=["Sistema"], summary="Índice da API")
def raiz():
    return {
        "servico": settings.app_name,
        "versao": settings.app_version,
        "aluna": settings.aluno_nome,
        "ru": settings.aluno_ru,
        "documentacao": "/docs",
        "openapi": "/openapi.json",
        "saude": "/health",
    }


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
        tags=app.openapi_tags,
    )
    schema["components"]["securitySchemes"] = {
        "bearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
    }
    for caminho, metodos in schema.get("paths", {}).items():
        for metodo, operacao in metodos.items():
            if metodo not in {"get", "post", "put", "patch", "delete"}:
                continue
            if metodo == "get" and caminho.split("/")[1] in {"unidades", "produtos", "promocoes", "health"}:
                operacao["security"] = []
            elif (metodo, caminho) in {("post", "/auth/login"), ("post", "/auth/refresh"), ("get", "/")}:
                operacao["security"] = []
            elif (metodo, caminho) == ("post", "/usuarios"):
                operacao["security"] = [{}, {"bearerAuth": []}]
            else:
                operacao["security"] = [{"bearerAuth": []}]
    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi
