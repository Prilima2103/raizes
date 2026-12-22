from fastapi import APIRouter, Depends, Request

from app.api.deps import get_current_user, get_db, ip_de
from app.api.schemas import ERROS, LoginIn, LogoutIn, RefreshIn, TokenOut
from app.application.servico_usuario import autenticar, encerrar, renovar

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenOut, responses=ERROS, summary="Autenticar e receber o token")
def login(dados: LoginIn, request: Request, db=Depends(get_db)):
    return autenticar(db, dados.email, dados.senha, ip_de(request))


@router.post("/refresh", response_model=TokenOut, responses=ERROS, summary="Renovar o token de acesso")
def refresh(dados: RefreshIn, db=Depends(get_db)):
    return renovar(db, dados.refreshToken)


@router.post("/logout", status_code=204, responses=ERROS, summary="Revogar o token informado")
def logout(dados: LogoutIn, request: Request, db=Depends(get_db), usuario=Depends(get_current_user)):
    encerrar(db, usuario.token_payload, dados.refreshToken, usuario, ip_de(request))


@router.get("/me", responses=ERROS, summary="Dados mínimos do usuário autenticado")
def me(db=Depends(get_db), usuario=Depends(get_current_user)):
    from app.application.servico_usuario import apresentar

    return apresentar(db, usuario, usuario)
