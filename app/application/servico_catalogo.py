from datetime import date
from decimal import Decimal

from sqlalchemy import func, select

from app.application.auditoria import registrar
from app.core.tempo import agora, iso
from app.domain.excecoes import ProdutoNaoEncontrado, SemPermissao, UnidadeNaoEncontrada
from app.domain.regras import fora_de_temporada
from app.infrastructure.models import CardapioUnidade, Estoque, Produto, Promocao, Unidade


def _pagina(db, consulta, contagem, page: int, limit: int):
    page = max(1, page)
    limit = min(100, max(1, limit))
    total = db.scalar(contagem) or 0
    itens = db.scalars(consulta.offset((page - 1) * limit).limit(limit)).all()
    return itens, page, limit, total


def listar_unidades(db, page: int, limit: int, somente_ativas: bool = True):
    consulta = select(Unidade).order_by(Unidade.id)
    contagem = select(func.count()).select_from(Unidade)
    if somente_ativas:
        consulta = consulta.where(Unidade.ativa.is_(True))
        contagem = contagem.where(Unidade.ativa.is_(True))
    return _pagina(db, consulta, contagem, page, limit)


def obter_unidade(db, unidade_id: int) -> Unidade:
    unidade = db.get(Unidade, unidade_id)
    if unidade is None:
        raise UnidadeNaoEncontrada()
    return unidade


def criar_unidade(db, dados, usuario, ip: str | None) -> Unidade:
    if usuario.perfil != "ADMIN":
        raise SemPermissao()
    unidade = Unidade(
        nome=dados.nome.strip(),
        cidade=dados.cidade.strip(),
        estado=dados.estado.upper(),
        regiao=dados.regiao.strip().upper(),
        tipo=dados.tipo.value,
        endereco=dados.endereco.strip(),
        ativa=True,
    )
    db.add(unidade)
    db.flush()
    registrar(db, acao="CRIAR_UNIDADE", recurso="unidade", recurso_id=unidade.id, usuario_id=usuario.id, unidade_id=unidade.id, ip=ip)
    return unidade


def atualizar_unidade(db, unidade_id: int, dados, usuario, ip: str | None) -> Unidade:
    unidade = obter_unidade(db, unidade_id)
    if usuario.perfil == "GERENTE" and usuario.unidade_id != unidade.id:
        raise SemPermissao("Gerência atualiza apenas a própria unidade.")
    if usuario.perfil not in {"ADMIN", "GERENTE"}:
        raise SemPermissao()
    if dados.endereco is not None:
        unidade.endereco = dados.endereco.strip()
    if dados.ativa is not None:
        if usuario.perfil != "ADMIN":
            raise SemPermissao("Somente a administração abre ou fecha uma unidade.")
        unidade.ativa = dados.ativa
    return unidade


def cardapio_da_unidade(db, unidade_id: int) -> list[dict]:
    unidade = obter_unidade(db, unidade_id)
    linhas = db.scalars(select(CardapioUnidade).where(CardapioUnidade.unidade_id == unidade.id)).all()
    hoje = date.today()
    resposta = []
    for linha in linhas:
        produto = db.get(Produto, linha.produto_id)
        if produto is None:
            continue
        estoque = db.scalar(
            select(Estoque).where(Estoque.unidade_id == unidade.id, Estoque.produto_id == produto.id)
        )
        quantidade = 0 if estoque is None else estoque.quantidade
        disponivel = True
        motivo = None
        if not produto.ativo or not linha.disponivel:
            disponivel = False
            motivo = "Item desativado no cardápio desta unidade."
        elif fora_de_temporada(produto.sazonal, produto.disponivel_de, produto.disponivel_ate, hoje):
            disponivel = False
            motivo = "Fora da temporada cadastrada para este produto."
        elif quantidade <= 0:
            disponivel = False
            motivo = "Sem estoque nesta unidade."
        resposta.append(
            {
                "produtoId": produto.id,
                "nome": produto.nome,
                "descricao": produto.descricao,
                "categoria": produto.categoria,
                "preco": float(Decimal(linha.preco).quantize(Decimal("0.01"))),
                "sazonal": produto.sazonal,
                "temporada": produto.temporada,
                "disponivel": disponivel,
                "quantidadeEstoque": quantidade,
                "motivoIndisponibilidade": motivo,
            }
        )
    return resposta


def listar_produtos(db, page: int, limit: int, categoria: str | None):
    consulta = select(Produto).where(Produto.ativo.is_(True)).order_by(Produto.nome)
    contagem = select(func.count()).select_from(Produto).where(Produto.ativo.is_(True))
    if categoria:
        consulta = consulta.where(Produto.categoria == categoria)
        contagem = contagem.where(Produto.categoria == categoria)
    return _pagina(db, consulta, contagem, page, limit)


def obter_produto(db, produto_id: int) -> Produto:
    produto = db.get(Produto, produto_id)
    if produto is None:
        raise ProdutoNaoEncontrado(produto_id)
    return produto


def criar_produto(db, dados, usuario, ip: str | None) -> Produto:
    if usuario.perfil != "ADMIN":
        raise SemPermissao()
    produto = Produto(
        nome=dados.nome.strip(),
        descricao=dados.descricao.strip(),
        categoria=dados.categoria.strip(),
        preco_base=Decimal(dados.precoBase).quantize(Decimal("0.01")),
        sazonal=dados.sazonal,
        temporada=dados.temporada,
        disponivel_de=dados.disponivelDe,
        disponivel_ate=dados.disponivelAte,
        ativo=True,
    )
    db.add(produto)
    db.flush()
    registrar(db, acao="CRIAR_PRODUTO", recurso="produto", recurso_id=produto.id, usuario_id=usuario.id, ip=ip)
    return produto


def listar_promocoes(db, canal: str | None, unidade_id: int | None, somente_vigentes: bool):
    hoje = date.today()
    promocoes = db.scalars(select(Promocao).order_by(Promocao.id)).all()
    resposta = []
    for promocao in promocoes:
        if canal and promocao.canal and promocao.canal != canal:
            continue
        if unidade_id and promocao.unidade_id and promocao.unidade_id != unidade_id:
            continue
        if somente_vigentes:
            if not promocao.ativa:
                continue
            if promocao.data_inicio and hoje < promocao.data_inicio:
                continue
            if promocao.data_fim and hoje > promocao.data_fim:
                continue
        resposta.append(promocao)
    return resposta


def criar_promocao(db, dados, usuario, ip: str | None) -> Promocao:
    if usuario.perfil not in {"ADMIN", "GERENTE"}:
        raise SemPermissao()
    if usuario.perfil == "GERENTE":
        if dados.unidadeId not in {None, usuario.unidade_id}:
            raise SemPermissao("Gerência cria campanha apenas para a própria unidade.")
    promocao = Promocao(
        nome=dados.nome.strip(),
        descricao=dados.descricao.strip(),
        tipo=dados.tipo.value,
        valor=Decimal(dados.valor).quantize(Decimal("0.01")),
        canal=None if dados.canal is None else dados.canal.value,
        unidade_id=dados.unidadeId if usuario.perfil == "ADMIN" else (dados.unidadeId or usuario.unidade_id),
        segmento=dados.segmento,
        ativa=True,
        data_inicio=dados.dataInicio,
        data_fim=dados.dataFim,
    )
    db.add(promocao)
    db.flush()
    registrar(
        db,
        acao="CRIAR_PROMOCAO",
        recurso="promocao",
        recurso_id=promocao.id,
        usuario_id=usuario.id,
        unidade_id=promocao.unidade_id,
        ip=ip,
    )
    return promocao


def serializar_promocao(promocao: Promocao) -> dict:
    return {
        "id": promocao.id,
        "nome": promocao.nome,
        "descricao": promocao.descricao,
        "tipo": promocao.tipo,
        "valor": float(Decimal(promocao.valor).quantize(Decimal("0.01"))),
        "canal": promocao.canal,
        "unidadeId": promocao.unidade_id,
        "segmento": promocao.segmento,
        "ativa": promocao.ativa,
        "dataInicio": None if promocao.data_inicio is None else promocao.data_inicio.isoformat(),
        "dataFim": None if promocao.data_fim is None else promocao.data_fim.isoformat(),
    }


def serializar_unidade(unidade: Unidade) -> dict:
    return {
        "id": unidade.id,
        "nome": unidade.nome,
        "cidade": unidade.cidade,
        "estado": unidade.estado,
        "regiao": unidade.regiao,
        "tipo": unidade.tipo,
        "endereco": unidade.endereco,
        "ativa": unidade.ativa,
    }


def serializar_produto(produto: Produto) -> dict:
    return {
        "id": produto.id,
        "nome": produto.nome,
        "descricao": produto.descricao,
        "categoria": produto.categoria,
        "precoBase": float(Decimal(produto.preco_base).quantize(Decimal("0.01"))),
        "sazonal": produto.sazonal,
        "temporada": produto.temporada,
        "disponivelDe": None if produto.disponivel_de is None else produto.disponivel_de.isoformat(),
        "disponivelAte": None if produto.disponivel_ate is None else produto.disponivel_ate.isoformat(),
        "ativo": produto.ativo,
    }
