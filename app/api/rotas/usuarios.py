from fastapi import APIRouter, Depends, Query, Request

from app.api.deps import exigir_perfis, get_current_user, get_db, get_optional_user, ip_de
from app.api.schemas import ERROS, ConsentimentoIn, ConsentimentoOut, PaginaUsuarios, UsuarioIn, UsuarioOut, UsuarioPatch
from app.api.serializacao import pagina, serializar_consentimento
from app.application import servico_usuario as usuarios
from app.domain.enums import Perfil

router = APIRouter(prefix="/usuarios", tags=["Usuários"])


@router.post("", status_code=201, response_model=UsuarioOut, responses=ERROS, summary="Cadastrar cliente ou, se for admin, colaborador")
def criar(dados: UsuarioIn, request: Request, db=Depends(get_db), solicitante=Depends(get_optional_user)):
    usuario = usuarios.criar_usuario(db, dados, solicitante, ip_de(request))
    return usuarios.apresentar(db, usuario, usuario)


@router.get("", response_model=PaginaUsuarios, responses=ERROS, summary="Listar usuários conforme o perfil")
def listar(
    perfil: Perfil | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db=Depends(get_db),
    solicitante=Depends(exigir_perfis("GERENTE")),
):
    itens, page, limit, total = usuarios.listar_usuarios(
        db, solicitante, None if perfil is None else perfil.value, page, limit
    )
    return pagina([usuarios.apresentar(db, item, solicitante) for item in itens], page, limit, total)


@router.get("/{usuario_id}", response_model=UsuarioOut, responses=ERROS, summary="Consultar um usuário")
def obter(usuario_id: int, request: Request, db=Depends(get_db), solicitante=Depends(get_current_user)):
    usuario = usuarios.obter_usuario(db, usuario_id, solicitante, ip_de(request))
    return usuarios.apresentar(db, usuario, solicitante)


@router.patch("/{usuario_id}", response_model=UsuarioOut, responses=ERROS, summary="Atualizar dados cadastrais")
def atualizar(usuario_id: int, dados: UsuarioPatch, request: Request, db=Depends(get_db), solicitante=Depends(get_current_user)):
    usuario = usuarios.atualizar_usuario(db, usuario_id, dados, solicitante, ip_de(request))
    return usuarios.apresentar(db, usuario, solicitante)


@router.post("/{usuario_id}/consentimentos", response_model=ConsentimentoOut, responses=ERROS, summary="Registrar ou revogar consentimento")
def consentir(usuario_id: int, dados: ConsentimentoIn, request: Request, db=Depends(get_db), solicitante=Depends(get_current_user)):
    registro = usuarios.consentir(db, usuario_id, dados, solicitante, ip_de(request))
    return serializar_consentimento(registro)


@router.get("/{usuario_id}/consentimentos", response_model=list[ConsentimentoOut], responses=ERROS, summary="Histórico de consentimentos")
def historico(usuario_id: int, db=Depends(get_db), solicitante=Depends(get_current_user)):
    return [serializar_consentimento(item) for item in usuarios.listar_consentimentos(db, usuario_id, solicitante)]


@router.post("/{usuario_id}/anonimizar", response_model=UsuarioOut, responses=ERROS, summary="Anonimizar identificadores do titular")
def anonimizar(usuario_id: int, request: Request, db=Depends(get_db), solicitante=Depends(get_current_user)):
    usuario = usuarios.anonimizar(db, usuario_id, solicitante, ip_de(request))
    return usuarios.apresentar(db, usuario, solicitante)
