from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decodificar_token
from app.domain.excecoes import NaoAutenticado, SemPermissao, TokenInvalido
from app.infrastructure.database import SessionLocal
from app.infrastructure.models import TokenRevogado, Usuario
from sqlalchemy import select

bearer = HTTPBearer(auto_error=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def ip_de(request: Request) -> str | None:
    if request.client is None:
        return None
    return request.client.host


def _carregar_usuario(token: str, db: Session, tipo: str) -> Usuario:
    payload = decodificar_token(token)
    if payload.get("type") != tipo:
        raise TokenInvalido("Tipo de token incorreto para esta rota.")
    jti = payload.get("jti")
    if jti and db.scalar(select(TokenRevogado.id).where(TokenRevogado.jti == jti)):
        raise TokenInvalido("Token revogado. Faça login novamente.")
    usuario = db.get(Usuario, int(payload["sub"]))
    if usuario is None or not usuario.ativo:
        raise NaoAutenticado("Usuário inativo ou inexistente.")
    usuario.token_payload = payload
    return usuario


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    db: Session = Depends(get_db),
) -> Usuario:
    if credentials is None or not credentials.credentials:
        raise NaoAutenticado()
    return _carregar_usuario(credentials.credentials, db, "access")


def get_optional_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    db: Session = Depends(get_db),
) -> Usuario | None:
    if credentials is None or not credentials.credentials:
        return None
    return _carregar_usuario(credentials.credentials, db, "access")


def exigir_perfis(*perfis: str):
    def dependencia(usuario: Usuario = Depends(get_current_user)) -> Usuario:
        if usuario.perfil != "ADMIN" and usuario.perfil not in perfis:
            raise SemPermissao()
        return usuario

    return dependencia
