"""Figuras e relatório em PDF da entrega de Back-end."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image as PdfImage,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

RAIZ = Path(__file__).resolve().parents[1]
FIGURAS = RAIZ / "docs" / "figuras"
SAIDA = RAIZ / "5327111_Projeto_Back_End.pdf"
VERDE = "#1F4D3A"
AREIA = "#F7F4EE"
TINTA = "#1F2933"


def fonte(tamanho, negrito=False):
    caminho = "C:/Windows/Fonts/arialbd.ttf" if negrito else "C:/Windows/Fonts/arial.ttf"
    return ImageFont.truetype(caminho, tamanho)


def nova_imagem(largura, altura):
    imagem = Image.new("RGB", (largura, altura), AREIA)
    return imagem, ImageDraw.Draw(imagem)


def retangulo(draw, x, y, largura, altura, titulo, linhas):
    draw.rounded_rectangle((x, y, x + largura, y + altura), radius=14, fill="white", outline=VERDE, width=3)
    draw.rectangle((x, y, x + largura, y + 38), fill=VERDE)
    draw.text((x + 12, y + 8), titulo, fill="white", font=fonte(16, True))
    cursor = y + 50
    for linha in linhas:
        draw.text((x + 12, cursor), linha, fill=TINTA, font=fonte(14))
        cursor += 22


def elipse(draw, x, y, largura, altura, texto):
    draw.ellipse((x, y, x + largura, y + altura), fill="white", outline=VERDE, width=3)
    caixa = draw.textbbox((0, 0), texto, font=fonte(14, True))
    draw.text(
        (x + (largura - (caixa[2] - caixa[0])) / 2, y + (altura - (caixa[3] - caixa[1])) / 2 - 2),
        texto,
        fill=TINTA,
        font=fonte(14, True),
    )


def ator(draw, x, y, nome):
    draw.ellipse((x + 28, y, x + 68, y + 40), fill="white", outline=VERDE, width=3)
    draw.line((x + 48, y + 40, x + 48, y + 78), fill=VERDE, width=3)
    draw.line((x + 18, y + 56, x + 78, y + 56), fill=VERDE, width=3)
    draw.line((x + 48, y + 78, x + 24, y + 112), fill=VERDE, width=3)
    draw.line((x + 48, y + 78, x + 72, y + 112), fill=VERDE, width=3)
    caixa = draw.textbbox((0, 0), nome, font=fonte(15, True))
    draw.text((x + 48 - (caixa[2] - caixa[0]) / 2, y + 122), nome, fill=VERDE, font=fonte(15, True))


def seta(draw, inicio, fim, texto=""):
    draw.line((inicio[0], inicio[1], fim[0], fim[1]), fill=VERDE, width=3)
    draw.polygon([fim, (fim[0] - 8, fim[1] - 8), (fim[0] + 8, fim[1] - 8)], fill=VERDE)
    if texto:
        draw.text(((inicio[0] + fim[0]) / 2 - 40, (inicio[1] + fim[1]) / 2 - 22), texto, fill=TINTA, font=fonte(13))


def figura_casos():
    imagem, draw = nova_imagem(1600, 980)
    draw.rounded_rectangle((230, 40, 1180, 940), radius=16, outline=VERDE, width=3)
    draw.text((620, 55), "Raízes do Nordeste", fill=VERDE, font=fonte(22, True))
    ator(draw, 40, 80, "Cliente")
    ator(draw, 40, 390, "Atendente")
    ator(draw, 40, 700, "Cozinha")
    ator(draw, 1240, 80, "Gerente")
    ator(draw, 1240, 390, "Gateway")
    casos = [
        (360, 120, "Autenticar"),
        (700, 120, "Consultar cardápio"),
        (360, 250, "Realizar pedido"),
        (700, 250, "Solicitar pagamento"),
        (360, 380, "Acompanhar status"),
        (700, 380, "Atualizar status"),
        (360, 510, "Cancelar pedido"),
        (700, 510, "Controlar estoque"),
        (360, 640, "Acumular pontos"),
        (700, 640, "Consultar relatório"),
        (530, 770, "Auditar operação"),
    ]
    for x, y, nome in casos:
        elipse(draw, x, y, 280, 78, nome)
    draw.text((250, 900), "Realizar pedido inclui validar estoque. Solicitar pagamento estende o pedido quando o total é maior que zero.", fill=TINTA, font=fonte(15))
    caminho = FIGURAS / "casos-de-uso.png"
    imagem.save(caminho)
    return caminho


def figura_der():
    imagem, draw = nova_imagem(1700, 1100)
    caixas = [
        (40, 40, "UNIDADE", ["PK id", "nome, cidade, estado", "tipo: COMPLETA | REDUZIDA"]),
        (430, 40, "USUARIO", ["PK id", "FK unidade_id", "perfil, senha_hash"]),
        (820, 40, "PRODUTO", ["PK id", "preco_base", "sazonal, temporada"]),
        (1210, 40, "PROMOCAO", ["PK id", "tipo, valor, canal", "FK unidade_id opcional"]),
        (40, 280, "CARDAPIO_UNIDADE", ["PK id", "FK unidade_id", "FK produto_id, preco"]),
        (430, 280, "ESTOQUE", ["PK id", "FK unidade + produto", "quantidade"]),
        (820, 280, "PEDIDO", ["PK id", "FK unidade, cliente", "canal_pedido, status, total"]),
        (1210, 280, "ITEM_PEDIDO", ["PK id", "FK pedido_id", "produto, qtd, preco"]),
        (40, 560, "PAGAMENTO", ["PK id", "FK pedido_id", "provedor MOCK, status, nsu"]),
        (430, 560, "CONTA_FIDELIDADE", ["PK id", "FK cliente_id", "saldo_pontos"]),
        (820, 560, "CONSENTIMENTO", ["PK id", "FK usuario_id", "finalidade, base_legal"]),
        (1210, 560, "AUDITORIA", ["PK id", "acao, recurso", "usuario, unidade, ip"]),
    ]
    for x, y, titulo, linhas in caixas:
        retangulo(draw, x, y, 360, 180, titulo, linhas)
    draw.text((40, 820), "Cardinalidade principal: uma unidade tem N itens de cardápio e N saldos.", fill=TINTA, font=fonte(18))
    draw.text((40, 855), "Um pedido tem N itens e N tentativas de pagamento. O pagamento não guarda dados de cartão.", fill=TINTA, font=fonte(18))
    draw.text((40, 890), "O cliente tem 1 conta de fidelidade e N consentimentos. A auditoria aponta a ação, não o segredo.", fill=TINTA, font=fonte(18))
    draw.text((40, 960), "Unicidade: e-mail do usuário; unidade+produto no cardápio e no estoque; chave de idempotência do pagamento.", fill=TINTA, font=fonte(18))
    caminho = FIGURAS / "der.png"
    imagem.save(caminho)
    return caminho


def figura_classes():
    imagem, draw = nova_imagem(1600, 980)
    classes = [
        (40, 40, "Pedido", ["canalPedido", "status", "total", "reservarEstoque()", "cancelar()"]),
        (430, 40, "ItemPedido", ["produtoId", "quantidade", "precoUnitario"]),
        (820, 40, "Unidade", ["tipo", "cidade", "ativa"]),
        (1210, 40, "Produto", ["precoBase", "sazonal", "disponivelDe/Ate"]),
        (40, 360, "Pagamento", ["provedor", "status", "chaveIdempotencia"]),
        (430, 360, "Estoque", ["quantidade", "baixar()", "devolver()"]),
        (820, 360, "ContaFidelidade", ["saldoPontos", "resgatar()", "acumular()"]),
        (1210, 360, "Consentimento", ["finalidade", "baseLegal", "revogadoEm"]),
        (430, 680, "GatewayMock", ["processar()", "não recebe cartão"]),
        (820, 680, "Promocao", ["tipo", "canal", "vigencia"]),
    ]
    for x, y, titulo, linhas in classes:
        retangulo(draw, x, y, 340, 250, titulo, linhas)
    caminho = FIGURAS / "classes.png"
    imagem.save(caminho)
    return caminho


def figura_sequencia():
    imagem, draw = nova_imagem(1600, 900)
    nomes = ["Cliente", "API", "Pedido", "Estoque", "Gateway", "Auditoria"]
    xs = [80, 340, 600, 860, 1120, 1380]
    for x, nome in zip(xs, nomes):
        draw.rounded_rectangle((x, 30, x + 150, 80), radius=10, fill=VERDE)
        draw.text((x + 18, 45), nome, fill="white", font=fonte(16, True))
        draw.line((x + 75, 80, x + 75, 820), fill="#8AA898", width=2)
    mensagens = [
        (0, 1, 140, "POST /pedidos"),
        (1, 2, 210, "validar canal e itens"),
        (2, 3, 280, "reservar saldo"),
        (2, 5, 350, "auditar criação"),
        (0, 1, 450, "POST /pagamentos/mock"),
        (1, 4, 520, "processar sem cartão"),
        (4, 1, 590, "APROVADO ou RECUSADO"),
        (1, 2, 660, "RECEBIDO ou RECUSADO"),
        (1, 5, 730, "auditar pagamento"),
    ]
    for origem, destino, y, texto in mensagens:
        x1 = xs[origem] + 75
        x2 = xs[destino] + 75
        draw.line((x1, y, x2, y), fill=VERDE, width=3)
        ponta = 10 if x2 > x1 else -10
        draw.polygon([(x2, y), (x2 - ponta, y - 6), (x2 - ponta, y + 6)], fill=VERDE)
        draw.text((min(x1, x2) + 20, y - 22), texto, fill=TINTA, font=fonte(14))
    caminho = FIGURAS / "sequencia.png"
    imagem.save(caminho)
    return caminho


def figura_arquitetura():
    imagem, draw = nova_imagem(1500, 780)
    camadas = [
        (180, 40, "API", "Rotas, JWT, contrato OpenAPI e erro padronizado"),
        (180, 190, "Application", "Casos de uso: pedido, pagamento, estoque, fidelidade"),
        (180, 340, "Domain", "Regras puras: canal, status, pontos, temporada, desconto"),
        (180, 490, "Infrastructure", "SQLAlchemy, SQLite/PostgreSQL, gateway mock, auditoria"),
    ]
    for _x, y, titulo, texto in camadas:
        draw.rounded_rectangle((180, y, 1320, y + 120), radius=16, fill="white", outline=VERDE, width=3)
        draw.text((210, y + 25), titulo, fill=VERDE, font=fonte(24, True))
        draw.text((210, y + 68), texto, fill=TINTA, font=fonte(18))
    draw.text((180, 650), "A seta de dependência aponta para dentro: a API conhece a aplicação, a aplicação conhece o domínio.", fill=TINTA, font=fonte(16))
    draw.text((180, 690), "O gateway entra pela porta PortaPagamento. Trocar o mock por um provedor real não muda o pedido.", fill=TINTA, font=fonte(16))
    caminho = FIGURAS / "arquitetura.png"
    imagem.save(caminho)
    return caminho


def gerar_figuras():
    FIGURAS.mkdir(parents=True, exist_ok=True)
    return {
        "casos": figura_casos(),
        "der": figura_der(),
        "classes": figura_classes(),
        "sequencia": figura_sequencia(),
        "arquitetura": figura_arquitetura(),
    }


def esc(texto):
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Documento(BaseDocTemplate):
    def afterFlowable(self, flowable):
        nomes = {"Secao": 0, "Subsecao": 1, "Topico": 2}
        if isinstance(flowable, Paragraph) and flowable.style.name in nomes:
            self.notify("TOCEntry", (nomes[flowable.style.name], flowable.getPlainText(), self.page))


def pagina_capa(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(colors.HexColor(VERDE))
    canvas.rect(0, 0, A4[0], 28, fill=1, stroke=0)
    canvas.rect(0, A4[1] - 28, A4[0], 28, fill=1, stroke=0)
    canvas.restoreState()


def pagina_corpo(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(colors.HexColor(VERDE))
    canvas.rect(0, A4[1] - 18, A4[0], 18, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Times-Roman", 9)
    canvas.drawRightString(A4[0] - 2 * cm, A4[1] - 13, str(doc.page))
    canvas.setFillColor(colors.HexColor(TINTA))
    canvas.setFont("Times-Italic", 9)
    canvas.drawString(3 * cm, 1.1 * cm, "Priscila Pereira Lima Costa  |  RU 5327111  |  Trilha Back-end")
    canvas.restoreState()


def estilos():
    return {
        "capa_inst": ParagraphStyle("capa_inst", fontName="Times-Bold", fontSize=12, alignment=TA_CENTER, leading=16, textColor=colors.HexColor(VERDE)),
        "capa_titulo": ParagraphStyle("capa_titulo", fontName="Times-Bold", fontSize=18, alignment=TA_CENTER, leading=24, textColor=colors.HexColor(VERDE)),
        "capa_texto": ParagraphStyle("capa_texto", fontName="Times-Roman", fontSize=12, alignment=TA_CENTER, leading=18),
        "secao": ParagraphStyle("Secao", fontName="Times-Bold", fontSize=14, leading=18, textColor=colors.HexColor(VERDE), spaceBefore=12, spaceAfter=8),
        "sub": ParagraphStyle("Subsecao", fontName="Times-Bold", fontSize=12, leading=16, textColor=colors.HexColor(TINTA), spaceBefore=10, spaceAfter=6),
        "topico": ParagraphStyle("Topico", fontName="Times-Bold", fontSize=12, leading=16, textColor=colors.HexColor(TINTA), spaceBefore=8, spaceAfter=4),
        "corpo": ParagraphStyle("corpo", fontName="Times-Roman", fontSize=12, leading=18, alignment=TA_JUSTIFY, firstLineIndent=1.25 * cm),
        "corpo_sem": ParagraphStyle("corpo_sem", fontName="Times-Roman", fontSize=12, leading=18, alignment=TA_JUSTIFY),
        "codigo": ParagraphStyle("codigo", fontName="Courier", fontSize=8, leading=11, leftIndent=6, textColor=colors.HexColor("#143028")),
        "nota": ParagraphStyle("nota", fontName="Times-Italic", fontSize=11, leading=15, alignment=TA_JUSTIFY),
    }


def tabela(linhas, larguras):
    cabecalho = ParagraphStyle("cab", fontName="Times-Bold", fontSize=8, leading=10, textColor=colors.white)
    celula = ParagraphStyle("cel", fontName="Times-Roman", fontSize=8, leading=10)
    dados = []
    for indice, linha in enumerate(linhas):
        estilo = cabecalho if indice == 0 else celula
        dados.append([Paragraph(esc(str(coluna)), estilo) for coluna in linha])
    grade = Table(dados, colWidths=larguras, repeatRows=1)
    grade.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(VERDE)),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F4F7F5")),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor(VERDE)),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    return grade


def imagem(caminho, largura):
    figura = PdfImage(str(caminho))
    figura.drawWidth = largura
    figura.drawHeight = largura * (figura.imageHeight / figura.imageWidth)
    return figura


def codigo(texto, estilo):
    return Paragraph(esc(texto).replace("\n", "<br/>"), estilo)


def construir():
    figuras = gerar_figuras()
    estilo = estilos()
    historia = []

    def h1(texto):
        historia.append(Paragraph(esc(texto), estilo["secao"]))

    def h2(texto):
        historia.append(Paragraph(esc(texto), estilo["sub"]))

    def h3(texto):
        historia.append(Paragraph(esc(texto), estilo["topico"]))

    def p(texto):
        historia.append(Paragraph(esc(texto), estilo["corpo"]))
        historia.append(Spacer(1, 4))

    def nota(texto):
        historia.append(Paragraph(esc(texto), estilo["nota"]))
        historia.append(Spacer(1, 6))

    historia.append(Spacer(1, 2.2 * cm))
    historia.append(Paragraph("CENTRO UNIVERSITÁRIO INTERNACIONAL UNINTER", estilo["capa_inst"]))
    historia.append(Spacer(1, 0.4 * cm))
    historia.append(Paragraph("CURSO SUPERIOR DE TECNOLOGIA EM<br/>ANÁLISE E DESENVOLVIMENTO DE SISTEMAS", estilo["capa_inst"]))
    historia.append(Spacer(1, 1.6 * cm))
    historia.append(Paragraph("PRISCILA PEREIRA LIMA COSTA", estilo["capa_titulo"]))
    historia.append(Spacer(1, 0.8 * cm))
    historia.append(Paragraph("RAÍZES DO NORDESTE", estilo["capa_titulo"]))
    historia.append(Paragraph("API de pedidos, estoque, pagamento simulado e fidelidade", estilo["capa_texto"]))
    historia.append(Spacer(1, 1.2 * cm))
    historia.append(Paragraph("Projeto Multidisciplinar — Trilha Back-end", estilo["capa_texto"]))
    historia.append(Spacer(1, 1.4 * cm))
    for linha in [
        "RU: 5327111",
        "Polo de apoio: a informar",
        "Ano: 2026",
        "Professora da trilha: Profa. Me. Luciane Yanase Hibara Kanashiro",
        "Professores da disciplina: Prof. Esp. Giuliano Lanes de Almeida;",
        "Prof. Me. Rodrigo da Silva do Nascimento; Prof. Me. Winston Sen Lun Fung",
    ]:
        historia.append(Paragraph(esc(linha), estilo["capa_texto"]))
    historia.append(Spacer(1, 1.5 * cm))
    historia.append(Paragraph("2026", estilo["capa_inst"]))

    historia.append(NextPageTemplate("corpo"))
    historia.append(PageBreak())
    h1("Sumário")
    sumario = TableOfContents()
    sumario.levelStyles = [
        ParagraphStyle("TOC1", fontName="Times-Roman", fontSize=12, leading=16, leftIndent=0),
        ParagraphStyle("TOC2", fontName="Times-Roman", fontSize=11, leading=15, leftIndent=12),
        ParagraphStyle("TOC3", fontName="Times-Roman", fontSize=11, leading=14, leftIndent=24),
    ]
    historia.append(sumario)
    historia.append(PageBreak())

    h1("1 Introdução")
    p("A Raízes do Nordeste nasceu como uma lanchonete familiar em Recife e hoje opera como rede, com unidades de cozinha completa e unidades reduzidas, em capitais e no interior. O cliente pede pelo aplicativo, pelo site, pelo totem, no balcão ou para retirada. A matriz precisa ver venda, produto e canal sem perder o controle do estoque de cada loja. Este trabalho responde a esse cenário na trilha de Back-end: uma API executável, com persistência real, contrato documentado e um fluxo fechado de pedido, pagamento simulado e atualização de status.")
    p("O público do sistema é o cliente, o atendente, a cozinha, o gerente da unidade, a administração da rede e o gateway externo de pagamento. A tela de cada canal pode mudar. A regra de estoque, de preço e de consentimento precisa ser a mesma em todos eles.")
    h2("1.2 Problema e justificativa")
    p("O problema aparece na operação de pico. Se o pedido não reserva o estoque da unidade certa, duas lojas vendem o mesmo bolo de macaxeira. Se o pagamento falha e o sistema marca o pedido como pago, a cozinha produz sem receita. Se o ponto é calculado sem consentimento, a rede descumpre a Lei Geral de Proteção de Dados. O estudo de caso ainda deixa o preço local e a recusa do pagamento sem uma regra fechada. Sem uma decisão explícita, cada canal resolveria de um jeito.")
    p("A justificativa desta entrega é colocar essas regras no servidor, não na tela. O cardápio da unidade guarda o preço local, e o item do pedido copia esse preço, para uma alteração posterior no catálogo não reescrever a venda já feita. O estoque é reservado na criação e devolvido na recusa ou no cancelamento. A unidade é obrigatória: sem ela, o totem de Olinda poderia vender um item que só existe na cozinha de João Pessoa. O canal também é obrigatório e só aceita APP, WEB, TOTEM, BALCAO e PICKUP.")
    h2("1.3 Objetivos")
    h3("1.3.1 Objetivo geral")
    p("Entregar uma API de back-end para a Raízes do Nordeste, capaz de registrar o pedido por canal, controlar o estoque da unidade, solicitar um pagamento simulado e avançar o status da produção, com autenticação, papéis e registro das ações sensíveis.")
    h3("1.3.2 Objetivos específicos")
    p("Documentar e implementar o contrato de pedido com o campo canalPedido obrigatório e filtrável. Reservar e devolver o estoque por unidade. Separar o pagamento do núcleo do sistema, por meio de um gateway simulado que aprove, recuse ou falhe sem confirmar a venda. Restringir pontos e campanhas de fidelidade ao consentimento do cliente. Diferenciar o que cada papel pode fazer. Publicar o contrato no Swagger e repetir o fluxo em testes automatizados e na coleção Postman.")

    h1("2 Requisitos do sistema")
    p("Os requisitos abaixo descrevem o que a API faz e as restrições que o código já observa. O que ficou de fora desta entrega está marcado como proposto: notificação por push, nota fiscal, adquirente real, fila de pico e banco PostgreSQL gerenciado. A porta do gateway e a URL do banco já isolam essas trocas.")
    h2("2.1 Requisitos funcionais")
    historia.append(
        tabela(
            [
                ["ID", "Requisito", "Prioridade"],
                ["RF01", "Autenticar usuário e emitir token com perfil.", "Implementado"],
                ["RF02", "Cadastrar cliente e colaborador, com unidade obrigatória para a equipe.", "Implementado"],
                ["RF03", "Consultar cardápio da unidade, com preço local e disponibilidade.", "Implementado"],
                ["RF04", "Criar pedido com canal, itens, valores e status inicial.", "Implementado"],
                ["RF05", "Filtrar pedidos por canal e por status.", "Implementado"],
                ["RF06", "Avançar status: recebido, em preparo, pronto e entregue.", "Implementado"],
                ["RF07", "Cancelar pedido, com motivo e devolução de estoque e pontos.", "Implementado"],
                ["RF08", "Baixar estoque na reserva e bloquear venda sem saldo.", "Implementado"],
                ["RF09", "Registrar entrada, saída e ajuste de estoque por unidade.", "Implementado"],
                ["RF10", "Acumular e resgatar pontos somente com consentimento.", "Implementado"],
                ["RF11", "Aplicar campanha vigente por canal, unidade e período.", "Implementado"],
                ["RF12", "Solicitar pagamento ao gateway simulado e registrar o retorno.", "Implementado"],
                ["RF13", "Repetir a mesma chave de idempotência sem cobrar duas vezes.", "Implementado"],
                ["RF14", "Manter o pedido aguardando quando o gateway não responde.", "Implementado"],
                ["RF15", "Consolidar vendas por unidade, canal e produto.", "Implementado"],
                ["RF16", "Auditar pedido, status, pagamento, desconto, estoque e acesso a dados.", "Implementado"],
                ["RF17", "Anonimizar identificadores e preservar o pedido por obrigação legal.", "Implementado"],
                ["RF18", "Notificar o cliente por push e integrar nota fiscal.", "Proposto"],
            ],
            [1.6 * cm, 11.2 * cm, 3.2 * cm],
        )
    )
    historia.append(Spacer(1, 8))
    h2("2.2 Requisitos não funcionais")
    historia.append(
        tabela(
            [
                ["ID", "Requisito", "Como aparece na solução"],
                ["RNF01", "Senha armazenada com hash.", "bcrypt; a resposta nunca devolve a senha."],
                ["RNF02", "Autenticação e autorização.", "JWT de acesso e de renovação; papéis nas rotas."],
                ["RNF03", "Erro previsível.", "Mesmo JSON em 401, 403, 404, 409, 422 e 503."],
                ["RNF04", "Contrato publicado.", "Swagger em /docs e arquivo OpenAPI."],
                ["RNF05", "Tolerância à falha do pagamento.", "Timeout simulado não confirma o pedido."],
                ["RNF06", "Rastreio de ação sensível.", "Tabela de auditoria, sem gravar senha ou cartão."],
                ["RNF07", "Pico de movimento.", "Transação curta e estateless; escala horizontal proposta."],
                ["RNF08", "Privacidade.", "Minimização, máscara de e-mail e anonimização."],
            ],
            [1.6 * cm, 5.2 * cm, 9.2 * cm],
        )
    )
    historia.append(Spacer(1, 8))
    p("O erro de validação, de permissão e de regra de negócio usa o mesmo JSON: error, message, details, timestamp, path e requestId. A listagem pagina com page e limit. A criação de pedido responde 201.")

    h2("2.3 Privacidade e proteção de dados")
    p("O cadastro trata nome, e-mail e senha para executar o contrato de atendimento, na base do art. 7º, V, da Lei 13.709/2018. Telefone e data de nascimento só entram para fidelidade e campanha, e apenas com consentimento, na base do art. 7º, I. O termo fica gravado com a data. A revogação impede acúmulo e resgate futuros e não apaga o pedido, porque o registro da venda se apoia em obrigação legal.")
    p("A minimização aparece na resposta. O atendente não recebe o e-mail completo do cliente. A data de nascimento só volta para o titular e para a administração. A senha é hash bcrypt e não sai em nenhuma rota. O pagamento não recebe número de cartão, código de segurança nem validade. A auditoria registra quem fez a ação, qual recurso, a unidade e o IP, sem gravar senha ou cartão.")
    p("A anonimização, restrita à administração, troca o nome, o e-mail e o telefone, apaga a data de nascimento, revoga consentimentos e desativa a conta. Os pedidos permanecem com valores e itens, sem o identificador legível. O token de saída entra numa lista de revogação até expirar. O segredo do JWT fica no arquivo de ambiente, que não é versionado.")
    nota("Controles que ficam para uma operação real: criptografia de disco do banco, prazo formal de retenção assinado pelo jurídico e um encarregado nomeado. O sistema já separa o dado pessoal do fato da venda.")

    h2("2.4 Apoio de inteligência artificial")
    p("Ferramenta: Cursor, com o modelo Grok. O pedido feito à ferramenta foi escolher a linguagem mais viável para esta trilha e produzir o projeto de back-end do estudo de caso Raízes do Nordeste, incluindo API, testes, coleção Postman, diagramas e este relatório, a partir do roteiro colado na conversa.")
    p("Foram aproveitados, com revisão necessária de Priscila Pereira Lima Costa, RU 5327111, antes da entrega: a estrutura em camadas, o código da API, a carga inicial, os testes automatizados, a coleção Postman, as figuras e a redação deste PDF. A aluna precisa ser capaz de explicar o fluxo de pedido, o motivo do status 409, o papel do consentimento e como subir o Swagger. O uso está declarado para cumprir a orientação da disciplina.")

    h1("3 Implementação do sistema")
    h2("3.1 Visão geral da solução")
    p("A solução é uma API em quatro camadas. A pasta domain não importa FastAPI nem SQLAlchemy: ali estão os enums, o cálculo de desconto, a temporada e a transição de status. A pasta application abre a transação de negócio: criar pedido, cobrar, cancelar e movimentar estoque. A pasta infrastructure traduz isso para tabela e para o gateway simulado. A pasta api só traduz HTTP, token e o JSON de erro. Essa separação permite testar a regra de pontos sem subir o servidor.")
    historia.append(imagem(figuras["arquitetura"], 16 * cm))
    historia.append(Spacer(1, 8))
    p("Foi implementado o fluxo de pedido, pagamento simulado e status, com canal de origem, estoque por unidade, papéis, fidelidade simples, campanhas, auditoria e anonimização. Ficou como evolução o provedor real de pagamento, a fila do horário de pico e o PostgreSQL gerenciado. A migration inicial é python -m alembic upgrade head, no arquivo alembic/versions/0001_inicial.py. A carga cria quatro unidades, sete produtos, a equipe de Recife, dois clientes e as campanhas.")
    historia.append(
        tabela(
            [
                ["Método e rota", "Quem chama", "Função"],
                ["POST /auth/login", "Público", "Emite access token e refresh token."],
                ["POST /auth/refresh", "Público", "Gira o refresh token."],
                ["POST /auth/logout", "Autenticado", "Revoga o token informado."],
                ["GET /auth/me", "Autenticado", "Devolve o perfil sem a senha."],
                ["POST /usuarios", "Público ou admin", "Cadastro de cliente; admin cria a equipe."],
                ["GET /unidades e /cardapio", "Público", "Lojas e cardápio com disponibilidade."],
                ["POST /pedidos", "Cliente, atendente, gerente, admin", "Cria o pedido e reserva estoque."],
                ["GET /pedidos", "Autenticado", "Lista com canalPedido e status."],
                ["PATCH /pedidos/{id}/status", "Cozinha, gerente, atendente", "Avança a produção conforme o papel."],
                ["POST /pedidos/{id}/cancelar", "Conforme a regra", "Cancela e devolve saldo."],
                ["POST /pagamentos/mock", "Cliente ou equipe da unidade", "Chama o gateway simulado."],
                ["POST /estoque/movimentos", "Gerente e admin", "Entrada, saída ou ajuste."],
                ["GET/POST /fidelidade", "Cliente e gestão", "Saldo, extrato e simulação de resgate."],
                ["GET /auditoria", "Gerente e admin", "Ações sensíveis."],
                ["GET /relatorios/vendas", "Gerente e admin", "Totais por unidade, canal e produto."],
            ],
            [5.2 * cm, 4.6 * cm, 6.2 * cm],
        )
    )
    historia.append(Spacer(1, 8))

    h2("3.2 Canais de utilização")
    p("A multicanalidade é regra de domínio. Todo pedido nasce com canalPedido, e a listagem aceita esse filtro. Os valores aceitos são APP, WEB, TOTEM, BALCAO e PICKUP. Os três primeiros correspondem ao aplicativo, ao site e ao totem. Balcão e retirada usam o mesmo contrato, com o atendente operando em nome do cliente na unidade em que trabalha. A campanha de 10% da carga inicial só vale para APP, para a matriz comparar os canais sem misturar os números.")
    h3("3.2.1 Aplicativo")
    p("No aplicativo o canal é APP. O cliente autenticado consulta o cardápio da unidade e cria o próprio pedido. Na carga inicial, a campanha de pedido antecipado tira 10% de todo pedido APP vigente em 2026. Duas tapiocas de R$ 18, que no totem totalizam R$ 36, saem por R$ 32,40 nesse canal. Pontos só entram no cálculo se o cliente tiver consentido a fidelidade. Dez pontos valem um real, o resgate não passa de 50% do subtotal e precisa ser múltiplo de dez.")
    h3("3.2.2 Site")
    p("No site o canal é WEB. O contrato é o mesmo do aplicativo: unidade, itens, forma de pagamento e status inicial AGUARDANDO_PAGAMENTO. A diferença está na campanha. O desconto de 10% não acompanha o site, a menos que exista uma promoção vigente para WEB. Assim o relatório de vendas separa o pedido feito no navegador do pedido feito no aplicativo, mesmo quando o cliente e a loja são os mesmos.")
    h3("3.2.3 Totem de autoatendimento")
    p("No totem o canal é TOTEM. O pedido de demonstração leva duas tapiocas na unidade de Recife, forma PIX, e nasce em AGUARDANDO_PAGAMENTO com total de R$ 36. O totem não aplica o desconto do aplicativo. O estoque consultado é o da unidade escolhida: a canjica de João Pessoa não aparece como disponível em Olinda, e um bolo sem saldo responde 409 sem gravar a venda.")

    h2("3.3 Pagamento simulado")
    p("O sistema principal não processa cartão. Ele pede, recebe e registra. POST /pagamentos/mock recebe o pedido, a simulação de recusa ou de falha e a chave de idempotência. Sem recusa, o retorno é APROVADO e o pedido passa a RECEBIDO. Com simularRecusa, o retorno é RECUSADO, o pedido fica PAGAMENTO_RECUSADO e o estoque reservado volta. Com simularFalhaGateway, a resposta é 503, a tentativa fica registrada e o pedido continua aguardando, para uma nova chave poder repetir a cobrança. A mesma chave devolve o resultado já gravado e não chama o gateway outra vez.")
    historia.append(codigo(
        'POST /pagamentos/mock\n{"pedidoId": 1, "simularRecusa": false, "chaveIdempotencia": "pagamento-pedido-1"}\n\n200 aprovado: statusPagamento APROVADO e statusPedido RECEBIDO\n200 recusado: statusPagamento RECUSADO e statusPedido PAGAMENTO_RECUSADO\n503: error FALHA_GATEWAY e o pedido continua AGUARDANDO_PAGAMENTO',
        estilo["codigo"],
    ))
    historia.append(Spacer(1, 6))
    p("Depois da aprovação, a cozinha avança o status para EM_PREPARO e PRONTO. O atendente conclui em ENTREGUE. O cliente recebe 403 se tentar produzir o próprio pedido. O cancelamento exige motivo e devolve estoque e pontos. A sequência abaixo é esse fluxo.")
    historia.append(imagem(figuras["sequencia"], 16 * cm))
    historia.append(Spacer(1, 8))

    h2("3.4 Diagramas do sistema")
    h3("3.4.1 Diagrama de casos de uso")
    p("Os atores são o cliente, o atendente, a cozinha, o gerente ou administrador e o gateway. O cliente consulta o cardápio e abre o pedido. O atendente faz o mesmo no balcão, em nome de um cliente. A cozinha só move o status de produção. O gerente mexe no estoque, no desconto manual e no relatório da própria unidade. O administrador vê a rede. O gateway não decide o pedido: ele só responde aprovado, recusado ou sem comunicação.")
    historia.append(imagem(figuras["casos"], 16 * cm))
    historia.append(Spacer(1, 6))
    p("No caso crítico, o ator informa canal, unidade, itens e forma de pagamento. O sistema valida o canal, confirma o cardápio da unidade, recusa item fora da temporada e recusa quantidade acima do saldo. Grava o pedido em AGUARDANDO_PAGAMENTO e reserva o estoque. A aprovação leva a RECEBIDO. A recusa devolve a reserva. Produto sazonal, na carga inicial, só vende canjica e pamonha de 1 de junho a 31 de julho de 2026.")
    h3("3.4.2 Diagrama entidade-relacionamento (DER) lógico")
    p("O banco separa catálogo, cardápio local, saldo, pedido e pagamento. A unidade do tipo REDUZIDA simplesmente tem menos linhas de cardápio. O preço do item é uma fotografia da hora da venda. O pagamento guarda o retorno do mock, nunca um número de cartão. Consentimento, conta de pontos e auditoria ficam em tabelas próprias.")
    historia.append(imagem(figuras["der"], 16 * cm))
    historia.append(Spacer(1, 8))
    historia.append(
        tabela(
            [
                ["Tabela", "Papel", "Restrição que importa"],
                ["unidades", "Loja da rede", "tipo COMPLETA ou REDUZIDA"],
                ["usuarios", "Pessoa e perfil", "e-mail único; senha só em hash"],
                ["consentimentos", "LGPD", "finalidade, base legal, revogação"],
                ["produtos", "Catálogo", "temporada com data de início e fim"],
                ["cardapio_unidade", "Oferta local", "único por unidade e produto"],
                ["estoques", "Saldo local", "único por unidade e produto"],
                ["pedidos", "Venda", "canal obrigatório; status controlado"],
                ["itens_pedido", "Linhas", "preço copiado na hora da venda"],
                ["pagamentos", "Retorno externo", "chave de idempotência única"],
                ["contas_fidelidade", "Pontos", "uma conta por cliente"],
                ["auditorias", "Rastro", "ação, recurso, ator e IP"],
            ],
            [4 * cm, 4.5 * cm, 7.5 * cm],
        )
    )
    historia.append(Spacer(1, 8))
    h3("3.4.3 Diagrama de classes")
    p("O pedido é o agregado: ele conhece os itens, o canal e os descontos, e a mudança de status obedece a uma tabela de transições. Estoque, fidelidade e gateway ficam ao lado, orquestrados pelo caso de uso. O diagrama descreve as mesmas tabelas e as mesmas rotas: pedido, item, pagamento e estoque são /pedidos, /pagamentos e /estoque.")
    historia.append(imagem(figuras["classes"], 16 * cm))
    historia.append(Spacer(1, 8))
    h3("3.4.4 Tecnologias utilizadas")
    p("A linguagem é Python 3.12 com FastAPI, SQLAlchemy, Alembic e SQLite. O motivo prático é a execução: o avaliador instala as dependências e sobe a API sem JDK nem um servidor de banco. O motivo de projeto é o Swagger nativo e a facilidade de mostrar as quatro camadas. A URL do banco está em variável de ambiente; PostgreSQL entra sem reescrever o domínio. A autenticação usa JWT e bcrypt. Os testes usam pytest. A coleção de correção está no Postman. Para o horário de pico, a evolução natural é mais de uma instância da API, sem sessão no processo, com o pagamento continuando fora da transação principal.")

    h1("4 Plano de testes")
    h2("4.1 Estratégia de testes")
    p("A validação combina três meios. O pytest exercita a regra pura, sem HTTP, e o fluxo da API com o TestClient do FastAPI, em um banco separado do ambiente de demonstração. A coleção Postman repete os mesmos cenários contra a API no ar, na ordem das pastas 01 Auth, 02 Fluxo critico e 03 Erros e regras. O Swagger serve para o avaliador repetir o caminho à mão: login, autorização, pedido, pagamento e status. Os negativos importam mais do que o caminho feliz: estoque insuficiente não grava pedido, recusa devolve o saldo, falha do gateway deixa o pedido aguardando, e o cliente sem consentimento não resgata ponto.")
    h2("4.2 Evidências e meios de acesso")
    p("A suíte automática roda com python -m pytest, na pasta do projeto e com o ambiente virtual ativo. São 24 testes, de T01 a T19 na API e os testes de regra de temporada, status, desconto e consentimento. A coleção está em postman/Raizes_do_Nordeste.postman_collection.json. A documentação interativa fica em http://127.0.0.1:8000/docs. A API sobe com python -m uvicorn app.main:app --host 127.0.0.1 --port 8000.")
    p("Usuários de laboratório: admin@raizesdonordeste.com.br / Admin@123; gerente.recife@raizesdonordeste.com.br / Gerente@123; atendente e cozinha no mesmo domínio com Atendente@123 e Cozinha@123; maria.cliente@email.com e joao.cliente@email.com com Cliente@123. Maria consentiu a fidelidade e começa com 200 pontos. João não consentiu. No Swagger, Authorize pede só o accessToken.")
    nota("Repositório: https://github.com/SEU_USUARIO/raizes-do-nordeste-api. O roteiro zera o critério de entrega técnica se o avaliador não conseguir abrir o repositório. A URL acima deve ser substituída pela publicação pública, também no README.")
    nota("Identificadores da carga inicial: unidades 1 Recife, 2 Olinda, 3 João Pessoa e 4 Caruaru; produtos 1 tapioca, 2 cuscuz, 3 bolo de macaxeira, 4 suco de cajá, 5 café, 6 canjica e 7 pamonha. Olinda não oferece canjica e tem uma unidade de bolo, de propósito, para os testes 404 e 409.")
    historia.append(
        tabela(
            [
                ["ID", "Cenário", "Entrada", "Esperado", "Evidência"],
                ["T01", "Login válido", "Maria / Cliente@123", "200 e accessToken", "01 Auth / T01"],
                ["T02", "Sem token", "GET /pedidos", "401 NAO_AUTENTICADO", "01 Auth / T02"],
                ["T03", "Papel sem permissão", "Cliente em /auditoria", "403 SEM_PERMISSAO", "03 / T03"],
                ["T04", "Canal ausente", "POST /pedidos sem canal", "422 DADOS_INVALIDOS", "03 / T04"],
                ["T05", "Quantidade inválida", "quantidade 0", "422", "03 / T05"],
                ["T06", "Pedido válido", "2 tapiocas no totem", "201, total 36, canal TOTEM", "02 / T06"],
                ["T07", "Fora do cardápio", "Canjica em Olinda", "404", "03 / T07"],
                ["T08", "Sem estoque", "5 bolos em Olinda", "409, disponível 1", "03 / T08"],
                ["T09", "Pagamento aprovado", "mock sem recusa", "200, RECEBIDO, pontos em dobro", "02 / T09"],
                ["T10", "Pagamento recusado", "simularRecusa true", "200, RECUSADO, estoque volta", "03 / T10"],
                ["T11", "Filtro de canal", "canalPedido=TOTEM", "200 e só TOTEM", "02 / T11"],
                ["T12", "Gateway mudo", "simularFalhaGateway", "503 e pedido aguardando", "03 / T12"],
                ["T13", "Status da cozinha", "EM_PREPARO, PRONTO, ENTREGUE", "200; cliente recebe 403", "02 / T13"],
                ["T14", "Auditoria", "acao=CRIAR_PEDIDO", "200 e total maior que zero", "03 / T14"],
                ["T15", "Fora de temporada", "Canjica em Recife", "409 PRODUTO_FORA_DE_TEMPORADA", "03 / T15"],
                ["T16", "Campanha do app", "canal APP, 2 tapiocas", "201, desconto 3,60", "03 / T16"],
                ["T17", "Entrada de estoque", "gerente, ENTRADA", "200; cliente recebe 403", "03 / T17"],
                ["T18", "Senha errada", "senha incorreta", "401 genérico", "01 Auth / T18"],
                ["T19", "Resgate simulado", "100 pontos", "200 e desconto 10", "03 / T19"],
            ],
            [1.2 * cm, 3.2 * cm, 3.8 * cm, 4.4 * cm, 3.4 * cm],
        )
    )
    historia.append(Spacer(1, 8))
    p("O teste de estoque insuficiente não grava pedido: a transação desfaz a tentativa. O teste de recusa confere que o café volta ao saldo anterior. O teste de pontos confere o dobro para quem consentiu, por causa da campanha segmentada. João, sem consentimento, recebe 409 ao simular resgate. Esses negativos importam mais do que repetir cadastros felizes, porque são as falhas de um sábado de pico.")

    h1("5 Conclusão")
    p("O que foi entregue é o fluxo que a loja não pode errar: o pedido nasce com canal, reserva o estoque da unidade, só muda para recebido quando o gateway simulado aprova, e a cozinha anda por status autorizados. Recusa e cancelamento devolvem o saldo. Pontos só existem com consentimento. Desconto manual e mudança de status deixam rastro.")
    p("O DER, as classes e o caso de uso descrevem o mesmo agregado que as rotas persistem. Pedido, item, pagamento e estoque do diagrama são as tabelas e os endpoints /pedidos, /pagamentos e /estoque. A sequência do pagamento é o corpo de POST /pagamentos/mock. Não há um modelo no papel e outro no código.")
    p("Ficou de fora, de propósito, o adquirente real, a emissão fiscal e a fila de pico. Colocar um provedor de cartão dentro do prazo acadêmico aumentaria o risco sem ensinar a regra. A porta do gateway e o registro da falha já mostram o desenho que a rede pediu: o sistema principal não processa pagamento, só pede, recebe e registra.")
    p("Se este trabalho fosse levado a uma entrevista, o ponto a defender não é a quantidade de rotas. É a razão de cada status HTTP, a fotografia do preço, a idempotência e o fato de a LGPD estar na tabela de consentimento e não só no texto. O passo que falta para a rede real é publicar o repositório, trocar o segredo do token e apontar a URL para um PostgreSQL com backup.")

    h1("Referências")
    for referencia in [
        "BRASIL. Lei nº 13.709, de 14 de agosto de 2018. Lei Geral de Proteção de Dados Pessoais. Diário Oficial da União, Brasília, DF, 2018.",
        "FIELDING, Roy Thomas. Architectural Styles and the Design of Network-based Software Architectures. 2000. Tese (Doutorado) - University of California, Irvine.",
        "FOWLER, Martin. Patterns of Enterprise Application Architecture. Boston: Addison-Wesley, 2002.",
        "MARTIN, Robert C. Arquitetura limpa: o guia do artesão para estrutura e design de software. Rio de Janeiro: Alta Books, 2019.",
        "PRESSMAN, Roger S.; MAXIM, Bruce R. Engenharia de software: uma abordagem profissional. 9. ed. Porto Alegre: AMGH, 2021.",
        "SOMMERVILLE, Ian. Engenharia de software. 10. ed. São Paulo: Pearson Education do Brasil, 2019.",
        "FASTAPI. Documentação. Disponível em: https://fastapi.tiangolo.com. Acesso em: 13 dez. 2026.",
        "OWASP. REST Security Cheat Sheet. Disponível em: https://cheatsheetseries.owasp.org. Acesso em: 13 dez. 2026.",
    ]:
        historia.append(Paragraph(esc(referencia), estilo["corpo_sem"]))
        historia.append(Spacer(1, 4))

    documento = Documento(
        str(SAIDA),
        pagesize=A4,
        leftMargin=3 * cm,
        rightMargin=2 * cm,
        topMargin=2.2 * cm,
        bottomMargin=2 * cm,
    )
    moldura = Frame(3 * cm, 1.8 * cm, A4[0] - 5 * cm, A4[1] - 4 * cm, id="miolo")
    documento.addPageTemplates(
        [
            PageTemplate(id="capa", frames=[moldura], onPage=pagina_capa),
            PageTemplate(id="corpo", frames=[moldura], onPage=pagina_corpo),
        ]
    )
    documento.multiBuild(historia)
    print(SAIDA)


if __name__ == "__main__":
    construir()
