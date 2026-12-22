from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    pass


def _criar_engine(url: str):
    argumentos = {}
    if url.startswith("sqlite"):
        argumentos["connect_args"] = {"check_same_thread": False, "timeout": 30}
    return create_engine(url, **argumentos)


engine = _criar_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


@event.listens_for(engine, "connect")
def _ativar_chaves_estrangeiras(conexao, _registro):
    if engine.dialect.name != "sqlite":
        return
    cursor = conexao.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def inicializar_banco() -> None:
    from app.infrastructure import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    if settings.seed_on_startup:
        from app.infrastructure.seed import popular_se_vazio

        popular_se_vazio()
