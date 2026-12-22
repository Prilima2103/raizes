import json

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select

from app.api.deps import get_current_user, get_db
from app.api.schemas import ERROS
from app.application.servico_relatorio import relatorio_vendas
from app.core.tempo import iso
from app.domain.excecoes import SemPermissao
from app.infrastructure.models import Auditoria

auditoria = APIRouter(prefix="/auditoria", tags=["Auditoria"])
relatorios = APIRouter(prefix="/relatorios", tags=["Relatórios"])


@auditoria.get("", responses=ERROS, summary="Trilha das ações sensíveis")
def listar(
    acao: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db=Depends(get_db),
    usuario=Depends(get_current_user),
):
    if usuario.perfil not in {"ADMIN", "GERENTE"}:
        raise SemPermissao("Auditoria restrita à gerência e à matriz.")
    criterios = []
    if usuario.perfil == "GERENTE":
        criterios.append(Auditoria.unidade_id == usuario.unidade_id)
    if acao:
        criterios.append(Auditoria.acao == acao)
    page = max(1, page)
    limit = min(100, max(1, limit))
    consulta = select(Auditoria).order_by(Auditoria.id.desc())
    contagem = select(func.count()).select_from(Auditoria)
    if criterios:
        consulta = consulta.where(*criterios)
        contagem = contagem.where(*criterios)
    total = db.scalar(contagem) or 0
    registros = db.scalars(consulta.offset((page - 1) * limit).limit(limit)).all()
    items = []
    for registro in registros:
        try:
            detalhes = json.loads(registro.detalhes or "{}")
        except json.JSONDecodeError:
            detalhes = {}
        items.append(
            {
                "id": registro.id,
                "usuarioId": registro.usuario_id,
                "unidadeId": registro.unidade_id,
                "acao": registro.acao,
                "recurso": registro.recurso,
                "recursoId": registro.recurso_id,
                "detalhes": detalhes,
                "ip": registro.ip,
                "createdAt": iso(registro.created_at),
            }
        )
    return {"items": items, "page": page, "limit": limit, "total": total}


@relatorios.get("/vendas", responses=ERROS, summary="Vendas por unidade, canal e produto")
def vendas(db=Depends(get_db), usuario=Depends(get_current_user)):
    return relatorio_vendas(db, usuario)
