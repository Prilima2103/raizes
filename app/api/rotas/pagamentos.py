from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from app.api.deps import get_current_user, get_db, ip_de
from app.api.erros import corpo_erro
from app.api.schemas import ERROS, PagamentoIn, PagamentoOut
from app.api.serializacao import serializar_pagamento
from app.application.servico_pagamento import obter_pagamento, processar_pagamento

router = APIRouter(prefix="/pagamentos", tags=["Pagamentos"])


def registrar(dados: PagamentoIn, request: Request, db=Depends(get_db), usuario=Depends(get_current_user)):
    resultado = processar_pagamento(db, dados, usuario, ip_de(request))
    if resultado.status_http != 200:
        return JSONResponse(
            status_code=resultado.status_http,
            content=corpo_erro("FALHA_GATEWAY", resultado.pagamento.mensagem, [], request),
        )
    return serializar_pagamento(resultado.pagamento, resultado.pedido, resultado.idempotente)


router.add_api_route(
    "",
    registrar,
    methods=["POST"],
    response_model=PagamentoOut,
    responses=ERROS,
    summary="Registrar pagamento no gateway simulado",
)
router.add_api_route(
    "/mock",
    registrar,
    methods=["POST"],
    response_model=PagamentoOut,
    responses=ERROS,
    summary="Atalho explícito do pagamento mock",
)


@router.get("/{pagamento_id}", response_model=PagamentoOut, responses=ERROS, summary="Consultar um pagamento")
def obter(pagamento_id: int, db=Depends(get_db), usuario=Depends(get_current_user)):
    pagamento = obter_pagamento(db, pagamento_id, usuario)
    return serializar_pagamento(pagamento, pagamento.pedido)
