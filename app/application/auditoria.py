import json

from app.core.tempo import agora
from app.infrastructure.models import Auditoria


def registrar(
    db,
    *,
    acao: str,
    recurso: str,
    recurso_id=None,
    usuario_id: int | None = None,
    unidade_id: int | None = None,
    detalhes: dict | None = None,
    ip: str | None = None,
) -> None:
    db.add(
        Auditoria(
            acao=acao,
            recurso=recurso,
            recurso_id=None if recurso_id is None else str(recurso_id),
            usuario_id=usuario_id,
            unidade_id=unidade_id,
            detalhes=json.dumps(detalhes or {}, ensure_ascii=False, default=str),
            ip=ip,
            created_at=agora(),
        )
    )
    db.flush()
