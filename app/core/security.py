import uuid
from datetime import datetime, timedelta

import bcrypt
import jwt

from app.core.config import settings
from app.core.tempo import agora
from app.domain.excecoes import TokenExpirado, TokenInvalido


def hash_senha(senha: str) -> str:
    return bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")


def verificar_senha(senha: str, senha_hash: str) -> bool:
    try:
        return bcrypt.checkpw(senha.encode("utf-8"), senha_hash.encode("utf-8"))
    except ValueError:
        return False


def criar_token(usuario_id: int, perfil: str, tipo: str, minutos: int) -> tuple[str, str, datetime]:
    identificador = str(uuid.uuid4())
    expira_em = agora() + timedelta(minutes=minutos)
    payload = {
        "sub": str(usuario_id),
        "perfil": perfil,
        "type": tipo,
        "jti": identificador,
        "exp": expira_em,
    }
    token = jwt.encode(payload, settings.jwt_secret, algorithm="HS256")
    return token, identificador, expira_em


def decodificar_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
    except jwt.ExpiredSignatureError as exc:
        raise TokenExpirado() from exc
    except jwt.PyJWTError as exc:
        raise TokenInvalido() from exc
