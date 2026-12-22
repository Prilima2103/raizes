from fastapi import APIRouter, Depends, Query, Request

from app.api.deps import get_current_user, get_db, ip_de
from app.api.schemas import ERROS, CancelamentoIn, PaginaPedidos, PedidoIn, PedidoOut, StatusIn
from app.api.serializacao import pagina, serializar_pagamento, serializar_pedido
from app.application import servico_pedido as pedidos
from app.application.servico_pagamento import listar_do_pedido
from app.domain.enums import CanalPedido, StatusPedido

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


@router.post("", status_code=201, response_model=PedidoOut, responses=ERROS, summary="Criar pedido e reservar estoque")
def criar(dados: PedidoIn, request: Request, db=Depends(get_db), usuario=Depends(get_current_user)):
    pedido = pedidos.criar_pedido(db, dados, usuario, ip_de(request))
    return serializar_pedido(pedido)


@router.get("", response_model=PaginaPedidos, responses=ERROS, summary="Listar pedidos, com filtro de canal")
def listar(
    canalPedido: CanalPedido | None = None,
    status: StatusPedido | None = None,
    unidadeId: int | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db=Depends(get_db),
    usuario=Depends(get_current_user),
):
    canal = None if canalPedido is None else canalPedido.value
    situacao = None if status is None else status.value
    itens, page, limit, total = pedidos.listar_pedidos(db, usuario, canal, situacao, unidadeId, page, limit)
    return pagina([serializar_pedido(item) for item in itens], page, limit, total)


@router.get("/{pedido_id}", response_model=PedidoOut, responses=ERROS, summary="Consultar pedido")
def obter(pedido_id: int, db=Depends(get_db), usuario=Depends(get_current_user)):
    return serializar_pedido(pedidos.obter_pedido(db, pedido_id, usuario))


@router.patch("/{pedido_id}/status", response_model=PedidoOut, responses=ERROS, summary="Avançar o status de produção")
def status(pedido_id: int, dados: StatusIn, request: Request, db=Depends(get_db), usuario=Depends(get_current_user)):
    pedido = pedidos.atualizar_status(db, pedido_id, dados.status.value, usuario, ip_de(request))
    return serializar_pedido(pedido)


@router.post("/{pedido_id}/cancelar", response_model=PedidoOut, responses=ERROS, summary="Cancelar pedido e estornar estoque")
def cancelar(pedido_id: int, dados: CancelamentoIn, request: Request, db=Depends(get_db), usuario=Depends(get_current_user)):
    pedido = pedidos.cancelar_pedido(db, pedido_id, dados.motivo, usuario, ip_de(request))
    return serializar_pedido(pedido)


@router.get("/{pedido_id}/pagamentos", responses=ERROS, summary="Pagamentos registrados para o pedido")
def pagamentos(pedido_id: int, db=Depends(get_db), usuario=Depends(get_current_user)):
    pedido = pedidos.obter_pedido(db, pedido_id, usuario)
    return [serializar_pagamento(item, pedido) for item in listar_do_pedido(db, pedido_id, usuario)]
