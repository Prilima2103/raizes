import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.tempo import agora
from app.domain.excecoes import ErroRegra

logger = logging.getLogger("raizes")

STATUS_HTTP = {
    "NAO_AUTENTICADO": 401,
    "TOKEN_INVALIDO": 401,
    "TOKEN_EXPIRADO": 401,
    "CREDENCIAIS_INVALIDAS": 401,
    "SEM_PERMISSAO": 403,
    "DADOS_INVALIDOS": 422,
    "PONTOS_INVALIDOS": 422,
    "DESCONTO_ACIMA_DO_LIMITE": 422,
    "UNIDADE_NAO_ENCONTRADA": 404,
    "PRODUTO_NAO_ENCONTRADO": 404,
    "PRODUTO_INDISPONIVEL_NA_UNIDADE": 404,
    "PEDIDO_NAO_ENCONTRADO": 404,
    "PAGAMENTO_NAO_ENCONTRADO": 404,
    "USUARIO_NAO_ENCONTRADO": 404,
    "CLIENTE_NAO_ENCONTRADO": 404,
    "ESTOQUE_NAO_ENCONTRADO": 404,
    "NAO_ENCONTRADO": 404,
    "ESTOQUE_INSUFICIENTE": 409,
    "PRODUTO_FORA_DE_TEMPORADA": 409,
    "TRANSICAO_INVALIDA": 409,
    "CONSENTIMENTO_AUSENTE": 409,
    "SALDO_PONTOS_INSUFICIENTE": 409,
    "PAGAMENTO_NAO_PERMITIDO": 409,
    "EMAIL_JA_CADASTRADO": 409,
}

MENSAGENS = {
    "missing": "Campo obrigatório.",
    "enum": "Valor fora do conjunto permitido.",
    "greater_than": "Deve ser maior que zero.",
    "greater_than_equal": "Valor abaixo do mínimo permitido.",
    "less_than_equal": "Valor acima do máximo permitido.",
    "string_too_short": "Texto curto demais.",
    "string_too_long": "Texto longo demais.",
    "too_short": "Informe ao menos um item.",
    "int_parsing": "Informe um número inteiro.",
    "decimal_parsing": "Informe um valor numérico.",
    "date_from_datetime_parsing": "Data inválida.",
    "date_parsing": "Data inválida.",
    "bool_parsing": "Informe verdadeiro ou falso.",
    "list_type": "Informe uma lista.",
}


def corpo_erro(codigo: str, mensagem: str, detalhes: list | None, request: Request) -> dict:
    return {
        "error": codigo,
        "message": mensagem,
        "details": detalhes or [],
        "timestamp": agora().isoformat() + "Z",
        "path": request.url.path,
        "requestId": getattr(request.state, "request_id", None),
    }


def _campo(loc) -> str:
    partes = [str(parte) for parte in loc if parte not in {"body", "query", "path"}]
    return ".".join(partes) if partes else "request"


def registrar_tratadores(app: FastAPI) -> None:
    @app.exception_handler(ErroRegra)
    async def tratar_regra(request: Request, exc: ErroRegra):
        status = STATUS_HTTP.get(exc.codigo, 409)
        return JSONResponse(content=corpo_erro(exc.codigo, exc.mensagem, exc.detalhes, request), status_code=status)

    @app.exception_handler(RequestValidationError)
    async def tratar_validacao(request: Request, exc: RequestValidationError):
        detalhes = []
        for erro in exc.errors():
            tipo = erro.get("type", "")
            chave = tipo.split(".")[-1]
            mensagem = erro.get("msg", "Valor inválido.")
            if chave == "value_error":
                issue = mensagem.removeprefix("Value error, ")
            else:
                issue = MENSAGENS.get(chave, mensagem)
            detalhes.append({"field": _campo(erro.get("loc", ())), "issue": issue})
        return JSONResponse(
            status_code=422,
            content=corpo_erro("DADOS_INVALIDOS", "Revise os campos informados.", detalhes, request),
        )

    @app.exception_handler(StarletteHTTPException)
    async def tratar_http(request: Request, exc: StarletteHTTPException):
        codigo = {401: "NAO_AUTENTICADO", 403: "SEM_PERMISSAO", 404: "NAO_ENCONTRADO"}.get(exc.status_code, "ERRO_HTTP")
        return JSONResponse(status_code=exc.status_code, content=corpo_erro(codigo, str(exc.detail), [], request))

    @app.exception_handler(Exception)
    async def tratar_interno(request: Request, exc: Exception):
        logger.exception("Falha não tratada")
        return JSONResponse(status_code=500, content=corpo_erro("ERRO_INTERNO", "Falha inesperada no servidor.", [], request))
