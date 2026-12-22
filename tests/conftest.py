import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANCO = ROOT / "tests" / "teste_raizes.db"
if BANCO.exists():
    BANCO.unlink()

os.environ["DATABASE_URL"] = "sqlite:///" + BANCO.as_posix()
os.environ["JWT_SECRET"] = "segredo-de-teste-com-mais-de-trinta-e-dois-bytes"
os.environ["JWT_EXPIRE_MINUTES"] = "60"
os.environ["SEED_ON_STARTUP"] = "true"

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as teste:
        yield teste


def auth(client, email: str, senha: str) -> str:
    resposta = client.post("/auth/login", json={"email": email, "senha": senha})
    assert resposta.status_code == 200, resposta.text
    return resposta.json()["accessToken"]


def bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}
