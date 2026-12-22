from fastapi import APIRouter, Depends, Query, Request

from app.api.deps import get_current_user, get_db, ip_de
from app.api.schemas import (
    ERROS,
    CardapioItemOut,
    PaginaProdutos,
    PaginaUnidades,
    ProdutoIn,
    ProdutoOut,
    PromocaoIn,
    PromocaoOut,
    UnidadeIn,
    UnidadeOut,
    UnidadePatch,
)
from app.api.serializacao import pagina
from app.application import servico_catalogo as catalogo
from app.domain.enums import CanalPedido

unidades = APIRouter(prefix="/unidades", tags=["Unidades"])
produtos = APIRouter(prefix="/produtos", tags=["Produtos"])
promocoes = APIRouter(prefix="/promocoes", tags=["Promoções"])


@unidades.get("", response_model=PaginaUnidades, summary="Listar unidades da rede")
def listar_unidades(page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100), db=Depends(get_db)):
    itens, page, limit, total = catalogo.listar_unidades(db, page, limit)
    return pagina([catalogo.serializar_unidade(item) for item in itens], page, limit, total)


@unidades.get("/{unidade_id}", response_model=UnidadeOut, responses=ERROS, summary="Detalhar unidade")
def obter_unidade(unidade_id: int, db=Depends(get_db)):
    return catalogo.serializar_unidade(catalogo.obter_unidade(db, unidade_id))


@unidades.get("/{unidade_id}/cardapio", response_model=list[CardapioItemOut], responses=ERROS, summary="Cardápio e disponibilidade da unidade")
def cardapio(unidade_id: int, db=Depends(get_db)):
    return catalogo.cardapio_da_unidade(db, unidade_id)


@unidades.post("", status_code=201, response_model=UnidadeOut, responses=ERROS, summary="Abrir uma nova unidade")
def criar_unidade(dados: UnidadeIn, request: Request, db=Depends(get_db), usuario=Depends(get_current_user)):
    return catalogo.serializar_unidade(catalogo.criar_unidade(db, dados, usuario, ip_de(request)))


@unidades.patch("/{unidade_id}", response_model=UnidadeOut, responses=ERROS, summary="Atualizar endereço ou situação da unidade")
def atualizar_unidade(unidade_id: int, dados: UnidadePatch, request: Request, db=Depends(get_db), usuario=Depends(get_current_user)):
    return catalogo.serializar_unidade(catalogo.atualizar_unidade(db, unidade_id, dados, usuario, ip_de(request)))


@produtos.get("", response_model=PaginaProdutos, summary="Listar produtos do catálogo")
def listar_produtos(
    categoria: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db=Depends(get_db),
):
    itens, page, limit, total = catalogo.listar_produtos(db, page, limit, categoria)
    return pagina([catalogo.serializar_produto(item) for item in itens], page, limit, total)


@produtos.get("/{produto_id}", response_model=ProdutoOut, responses=ERROS, summary="Detalhar produto")
def obter_produto(produto_id: int, db=Depends(get_db)):
    return catalogo.serializar_produto(catalogo.obter_produto(db, produto_id))


@produtos.post("", status_code=201, response_model=ProdutoOut, responses=ERROS, summary="Cadastrar produto")
def criar_produto(dados: ProdutoIn, request: Request, db=Depends(get_db), usuario=Depends(get_current_user)):
    return catalogo.serializar_produto(catalogo.criar_produto(db, dados, usuario, ip_de(request)))


@promocoes.get("", response_model=list[PromocaoOut], summary="Listar campanhas")
def listar_promocoes(
    canalPedido: CanalPedido | None = None,
    unidadeId: int | None = None,
    vigentes: bool = True,
    db=Depends(get_db),
):
    canal = None if canalPedido is None else canalPedido.value
    return [catalogo.serializar_promocao(item) for item in catalogo.listar_promocoes(db, canal, unidadeId, vigentes)]


@promocoes.post("", status_code=201, response_model=PromocaoOut, responses=ERROS, summary="Criar campanha")
def criar_promocao(dados: PromocaoIn, request: Request, db=Depends(get_db), usuario=Depends(get_current_user)):
    return catalogo.serializar_promocao(catalogo.criar_promocao(db, dados, usuario, ip_de(request)))
