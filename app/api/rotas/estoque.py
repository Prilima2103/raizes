from fastapi import APIRouter, Depends, Query, Request

from app.api.deps import get_current_user, get_db, ip_de
from app.api.schemas import ERROS, EstoqueOut, MovimentoEstoqueIn, PaginaEstoque
from app.api.serializacao import pagina, serializar_estoque
from app.application import servico_estoque as estoque

router = APIRouter(prefix="/estoque", tags=["Estoque"])


@router.get("", response_model=PaginaEstoque, responses=ERROS, summary="Consultar saldo por unidade")
def listar(
    unidadeId: int | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db=Depends(get_db),
    usuario=Depends(get_current_user),
):
    itens, page, limit, total = estoque.listar(db, usuario, unidadeId, page, limit)
    return pagina([serializar_estoque(item) for item in itens], page, limit, total)


@router.post("/movimentos", response_model=EstoqueOut, responses=ERROS, summary="Entrada, saída ou ajuste de estoque")
def movimentar(dados: MovimentoEstoqueIn, request: Request, db=Depends(get_db), usuario=Depends(get_current_user)):
    return serializar_estoque(estoque.movimentar(db, dados, usuario, ip_de(request)))
