"""Relatório da entrega em Word, no mesmo sumário do PDF."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from gerar_entrega import gerar_figuras

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "5327111_Projeto_Back_End.docx"
VERDE = RGBColor(0x2A, 0x45, 0x38)
TINTA = RGBColor(0x24, 0x30, 0x2A)


def fonte(run, tamanho=12, negrito=False, cor=TINTA, italico=False):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(tamanho)
    run.bold = negrito
    run.italic = italico
    run.font.color.rgb = cor


def paragrafo(doc, texto, tamanho=12, negrito=False, cor=TINTA, alinhamento=WD_ALIGN_PARAGRAPH.JUSTIFY, espaco_antes=0, espaco_depois=8, recuo=True, italico=False):
    item = doc.add_paragraph()
    item.alignment = alinhamento
    item.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    item.paragraph_format.space_before = Pt(espaco_antes)
    item.paragraph_format.space_after = Pt(espaco_depois)
    if recuo and alinhamento == WD_ALIGN_PARAGRAPH.JUSTIFY:
        item.paragraph_format.first_line_indent = Cm(1.25)
    fonte(item.add_run(texto), tamanho, negrito, cor, italico)
    return item


def titulo(doc, texto, nivel):
    item = doc.add_heading(texto, level=nivel)
    item.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    item.paragraph_format.space_before = Pt(16 if nivel == 1 else 12)
    item.paragraph_format.space_after = Pt(6)
    for run in item.runs:
        fonte(run, 14 if nivel == 1 else 12, True, VERDE if nivel == 1 else TINTA)
    return item


def sombra(celula, cor):
    tc = celula._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), cor)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def tabela(doc, linhas):
    grade = doc.add_table(rows=len(linhas), cols=len(linhas[0]))
    grade.style = "Table Grid"
    for i, linha in enumerate(linhas):
        for j, texto in enumerate(linha):
            celula = grade.rows[i].cells[j]
            celula.text = ""
            p = celula.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(str(texto))
            fonte(run, 10, i == 0, RGBColor(255, 255, 255) if i == 0 else TINTA)
            if i == 0:
                sombra(celula, "2A4538")
            elif i % 2 == 0:
                sombra(celula, "F4F7F5")
    doc.add_paragraph()
    return grade


def figura(doc, caminho, legenda):
    doc.add_picture(str(caminho), width=Cm(15.5))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragrafo(doc, legenda, 10, italico=True, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, recuo=False, espaco_depois=12)


def codigo(doc, texto):
    item = doc.add_paragraph()
    item.paragraph_format.left_indent = Cm(0.5)
    item.paragraph_format.space_after = Pt(10)
    run = item.add_run(texto)
    run.font.name = "Courier New"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x14, 0x30, 0x28)


def construir():
    figuras = gerar_figuras()
    doc = Document()
    secao = doc.sections[0]
    secao.page_width = Cm(21)
    secao.page_height = Cm(29.7)
    secao.left_margin = Cm(3)
    secao.right_margin = Cm(2)
    secao.top_margin = Cm(3)
    secao.bottom_margin = Cm(2)
    doc.core_properties.author = "Priscila Pereira Lima Costa"
    doc.core_properties.title = "Raízes do Nordeste — Projeto de Back-end"
    doc.core_properties.subject = "RU 5327111"

    for _ in range(3):
        doc.add_paragraph()
    paragrafo(doc, "CENTRO UNIVERSITÁRIO INTERNACIONAL UNINTER", 12, True, VERDE, WD_ALIGN_PARAGRAPH.CENTER, recuo=False)
    paragrafo(doc, "CURSO SUPERIOR DE TECNOLOGIA EM ANÁLISE E DESENVOLVIMENTO DE SISTEMAS", 12, True, VERDE, WD_ALIGN_PARAGRAPH.CENTER, recuo=False, espaco_depois=18)
    paragrafo(doc, "PRISCILA PEREIRA LIMA COSTA", 16, True, VERDE, WD_ALIGN_PARAGRAPH.CENTER, recuo=False, espaco_antes=24)
    paragrafo(doc, "RAÍZES DO NORDESTE", 16, True, VERDE, WD_ALIGN_PARAGRAPH.CENTER, recuo=False, espaco_antes=12)
    paragrafo(doc, "API de pedidos, estoque, pagamento simulado e fidelidade", 12, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, recuo=False)
    paragrafo(doc, "Projeto Multidisciplinar — Trilha Back-end", 12, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, recuo=False, espaco_antes=12, espaco_depois=16)
    for linha in [
        "RU: 5327111",
        "Polo de apoio: a informar",
        "Ano: 2026",
        "Professora da trilha: Profa. Me. Luciane Yanase Hibara Kanashiro",
        "Professores da disciplina: Prof. Esp. Giuliano Lanes de Almeida;",
        "Prof. Me. Rodrigo da Silva do Nascimento; Prof. Me. Winston Sen Lun Fung",
    ]:
        paragrafo(doc, linha, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, recuo=False, espaco_depois=2)
    paragrafo(doc, "2026", 12, True, VERDE, WD_ALIGN_PARAGRAPH.CENTER, recuo=False, espaco_antes=18)
    doc.add_page_break()

    titulo(doc, "Sumário", 1)
    for item in [
        "1 Introdução",
        "1.2 Problema e justificativa",
        "1.3 Objetivos",
        "1.3.1 Objetivo geral",
        "1.3.2 Objetivos específicos",
        "2 Requisitos do sistema",
        "2.1 Requisitos funcionais",
        "2.2 Requisitos não funcionais",
        "2.3 Privacidade e proteção de dados",
        "2.4 Apoio de inteligência artificial",
        "3 Implementação do sistema",
        "3.1 Visão geral da solução",
        "3.2 Canais de utilização",
        "3.2.1 Aplicativo",
        "3.2.2 Site",
        "3.2.3 Totem de autoatendimento",
        "3.3 Pagamento simulado",
        "3.4 Diagramas do sistema",
        "3.4.1 Diagrama de casos de uso",
        "3.4.2 Diagrama entidade-relacionamento (DER) lógico",
        "3.4.3 Diagrama de classes",
        "3.4.4 Tecnologias utilizadas",
        "4 Plano de testes",
        "4.1 Estratégia de testes",
        "4.2 Evidências e meios de acesso",
        "5 Conclusão",
        "Referências",
    ]:
        paragrafo(doc, item, alinhamento=WD_ALIGN_PARAGRAPH.LEFT, recuo=False, espaco_depois=2)
    doc.add_page_break()

    titulo(doc, "1 Introdução", 1)
    paragrafo(doc, "A Raízes do Nordeste nasceu como uma lanchonete familiar em Recife e hoje opera como rede, com unidades de cozinha completa e unidades reduzidas, em capitais e no interior. O cliente pede pelo aplicativo, pelo site, pelo totem, no balcão ou para retirada. A matriz precisa ver venda, produto e canal sem perder o controle do estoque de cada loja. Este trabalho responde a esse cenário na trilha de Back-end: uma API executável, com persistência real, contrato documentado e um fluxo fechado de pedido, pagamento simulado e atualização de status.")
    paragrafo(doc, "O público do sistema é o cliente, o atendente, a cozinha, o gerente da unidade, a administração da rede e o gateway externo de pagamento. A tela de cada canal pode mudar. A regra de estoque, de preço e de consentimento precisa ser a mesma em todos eles.")
    titulo(doc, "1.2 Problema e justificativa", 2)
    paragrafo(doc, "O problema aparece na operação de pico. Se o pedido não reserva o estoque da unidade certa, duas lojas vendem o mesmo bolo de macaxeira. Se o pagamento falha e o sistema marca o pedido como pago, a cozinha produz sem receita. Se o ponto é calculado sem consentimento, a rede descumpre a Lei Geral de Proteção de Dados. O estudo de caso ainda deixa o preço local e a recusa do pagamento sem uma regra fechada. Sem uma decisão explícita, cada canal resolveria de um jeito.")
    paragrafo(doc, "A justificativa desta entrega é colocar essas regras no servidor, não na tela. O cardápio da unidade guarda o preço local, e o item do pedido copia esse preço, para uma alteração posterior no catálogo não reescrever a venda já feita. O estoque é reservado na criação e devolvido na recusa ou no cancelamento. A unidade é obrigatória: sem ela, o totem de Olinda poderia vender um item que só existe na cozinha de João Pessoa. O canal também é obrigatório e só aceita APP, WEB, TOTEM, BALCAO e PICKUP.")
    titulo(doc, "1.3 Objetivos", 2)
    titulo(doc, "1.3.1 Objetivo geral", 3)
    paragrafo(doc, "Entregar uma API de back-end para a Raízes do Nordeste, capaz de registrar o pedido por canal, controlar o estoque da unidade, solicitar um pagamento simulado e avançar o status da produção, com autenticação, papéis e registro das ações sensíveis.")
    titulo(doc, "1.3.2 Objetivos específicos", 3)
    paragrafo(doc, "Documentar e implementar o contrato de pedido com o campo canalPedido obrigatório e filtrável. Reservar e devolver o estoque por unidade. Separar o pagamento do núcleo do sistema, por meio de um gateway simulado que aprove, recuse ou falhe sem confirmar a venda. Restringir pontos e campanhas de fidelidade ao consentimento do cliente. Diferenciar o que cada papel pode fazer. Publicar o contrato no Swagger e repetir o fluxo em testes automatizados e na coleção Postman.")

    titulo(doc, "2 Requisitos do sistema", 1)
    paragrafo(doc, "Os requisitos abaixo descrevem o que a API faz e as restrições que o código já observa. O que ficou de fora desta entrega está marcado como proposto: notificação por push, nota fiscal, adquirente real, fila de pico e banco PostgreSQL gerenciado. A porta do gateway e a URL do banco já isolam essas trocas.")
    titulo(doc, "2.1 Requisitos funcionais", 2)
    tabela(doc, [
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
    ])
    titulo(doc, "2.2 Requisitos não funcionais", 2)
    tabela(doc, [
        ["ID", "Requisito", "Como aparece na solução"],
        ["RNF01", "Senha armazenada com hash.", "bcrypt; a resposta nunca devolve a senha."],
        ["RNF02", "Autenticação e autorização.", "JWT de acesso e de renovação; papéis nas rotas."],
        ["RNF03", "Erro previsível.", "Mesmo JSON em 401, 403, 404, 409, 422 e 503."],
        ["RNF04", "Contrato publicado.", "Swagger em /docs e arquivo OpenAPI."],
        ["RNF05", "Tolerância à falha do pagamento.", "Timeout simulado não confirma o pedido."],
        ["RNF06", "Rastreio de ação sensível.", "Tabela de auditoria, sem gravar senha ou cartão."],
        ["RNF07", "Pico de movimento.", "Transação curta e sem sessão; escala horizontal proposta."],
        ["RNF08", "Privacidade.", "Minimização, máscara de e-mail e anonimização."],
    ])
    paragrafo(doc, "O erro de validação, de permissão e de regra de negócio usa o mesmo JSON: error, message, details, timestamp, path e requestId. A listagem pagina com page e limit. A criação de pedido responde 201.")
    titulo(doc, "2.3 Privacidade e proteção de dados", 2)
    paragrafo(doc, "O cadastro trata nome, e-mail e senha para executar o contrato de atendimento, na base do art. 7º, V, da Lei 13.709/2018. Telefone e data de nascimento só entram para fidelidade e campanha, e apenas com consentimento, na base do art. 7º, I. O termo fica gravado com a data. A revogação impede acúmulo e resgate futuros e não apaga o pedido, porque o registro da venda se apoia em obrigação legal.")
    paragrafo(doc, "A minimização aparece na resposta. O atendente não recebe o e-mail completo do cliente. A data de nascimento só volta para o titular e para a administração. A senha é hash bcrypt e não sai em nenhuma rota. O pagamento não recebe número de cartão, código de segurança nem validade. A auditoria registra quem fez a ação, qual recurso, a unidade e o IP, sem gravar senha ou cartão.")
    paragrafo(doc, "A anonimização, restrita à administração, troca o nome, o e-mail e o telefone, apaga a data de nascimento, revoga consentimentos e desativa a conta. Os pedidos permanecem com valores e itens, sem o identificador legível. O token de saída entra numa lista de revogação até expirar. O segredo do JWT fica no arquivo de ambiente, que não é versionado.")
    paragrafo(doc, "Controles que ficam para uma operação real: criptografia de disco do banco, prazo formal de retenção assinado pelo jurídico e um encarregado nomeado. O sistema já separa o dado pessoal do fato da venda.", italico=True)
    titulo(doc, "2.4 Apoio de inteligência artificial", 2)
    paragrafo(doc, "Ferramenta: Cursor, com o modelo Grok. O pedido feito à ferramenta foi escolher a linguagem mais viável para esta trilha e produzir o projeto de back-end do estudo de caso Raízes do Nordeste, incluindo API, testes, coleção Postman, diagramas e este relatório, a partir do roteiro colado na conversa.")
    paragrafo(doc, "Foram aproveitados, com revisão necessária de Priscila Pereira Lima Costa, RU 5327111, antes da entrega: a estrutura em camadas, o código da API, a carga inicial, os testes automatizados, a coleção Postman, as figuras e a redação deste relatório. A aluna precisa ser capaz de explicar o fluxo de pedido, o motivo do status 409, o papel do consentimento e como subir o Swagger. O uso está declarado para cumprir a orientação da disciplina.")

    titulo(doc, "3 Implementação do sistema", 1)
    titulo(doc, "3.1 Visão geral da solução", 2)
    paragrafo(doc, "A solução é uma API em quatro camadas. A pasta domain não importa FastAPI nem SQLAlchemy: ali estão os enums, o cálculo de desconto, a temporada e a transição de status. A pasta application abre a transação de negócio: criar pedido, cobrar, cancelar e movimentar estoque. A pasta infrastructure traduz isso para tabela e para o gateway simulado. A pasta api só traduz HTTP, token e o JSON de erro. Essa separação permite testar a regra de pontos sem subir o servidor.")
    figura(doc, figuras["arquitetura"], "Figura 1 — Camadas da API")
    paragrafo(doc, "Foi implementado o fluxo de pedido, pagamento simulado e status, com canal de origem, estoque por unidade, papéis, fidelidade simples, campanhas, auditoria e anonimização. Ficou como evolução o provedor real de pagamento, a fila do horário de pico e o PostgreSQL gerenciado. A migration inicial é python -m alembic upgrade head, no arquivo alembic/versions/0001_inicial.py. A carga cria quatro unidades, sete produtos, a equipe de Recife, dois clientes e as campanhas.")
    tabela(doc, [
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
    ])
    titulo(doc, "3.2 Canais de utilização", 2)
    paragrafo(doc, "A multicanalidade é regra de domínio. Todo pedido nasce com canalPedido, e a listagem aceita esse filtro. Os valores aceitos são APP, WEB, TOTEM, BALCAO e PICKUP. Os três primeiros correspondem ao aplicativo, ao site e ao totem. Balcão e retirada usam o mesmo contrato, com o atendente operando em nome do cliente na unidade em que trabalha. A campanha de 10% da carga inicial só vale para APP, para a matriz comparar os canais sem misturar os números.")
    titulo(doc, "3.2.1 Aplicativo", 3)
    paragrafo(doc, "No aplicativo o canal é APP. O cliente autenticado consulta o cardápio da unidade e cria o próprio pedido. Na carga inicial, a campanha de pedido antecipado tira 10% de todo pedido APP vigente em 2026. Duas tapiocas de R$ 18, que no totem totalizam R$ 36, saem por R$ 32,40 nesse canal. Pontos só entram no cálculo se o cliente tiver consentido a fidelidade. Dez pontos valem um real, o resgate não passa de 50% do subtotal e precisa ser múltiplo de dez.")
    titulo(doc, "3.2.2 Site", 3)
    paragrafo(doc, "No site o canal é WEB. O contrato é o mesmo do aplicativo: unidade, itens, forma de pagamento e status inicial AGUARDANDO_PAGAMENTO. A diferença está na campanha. O desconto de 10% não acompanha o site, a menos que exista uma promoção vigente para WEB. Assim o relatório de vendas separa o pedido feito no navegador do pedido feito no aplicativo, mesmo quando o cliente e a loja são os mesmos.")
    titulo(doc, "3.2.3 Totem de autoatendimento", 3)
    paragrafo(doc, "No totem o canal é TOTEM. O pedido de demonstração leva duas tapiocas na unidade de Recife, forma PIX, e nasce em AGUARDANDO_PAGAMENTO com total de R$ 36. O totem não aplica o desconto do aplicativo. O estoque consultado é o da unidade escolhida: a canjica de João Pessoa não aparece como disponível em Olinda, e um bolo sem saldo responde 409 sem gravar a venda.")
    titulo(doc, "3.3 Pagamento simulado", 2)
    paragrafo(doc, "O sistema principal não processa cartão. Ele pede, recebe e registra. POST /pagamentos/mock recebe o pedido, a simulação de recusa ou de falha e a chave de idempotência. Sem recusa, o retorno é APROVADO e o pedido passa a RECEBIDO. Com simularRecusa, o retorno é RECUSADO, o pedido fica PAGAMENTO_RECUSADO e o estoque reservado volta. Com simularFalhaGateway, a resposta é 503, a tentativa fica registrada e o pedido continua aguardando, para uma nova chave poder repetir a cobrança. A mesma chave devolve o resultado já gravado e não chama o gateway outra vez.")
    codigo(doc, 'POST /pagamentos/mock\n{"pedidoId": 1, "simularRecusa": false, "chaveIdempotencia": "pagamento-pedido-1"}\n\n200 aprovado: statusPagamento APROVADO e statusPedido RECEBIDO\n200 recusado: statusPagamento RECUSADO e statusPedido PAGAMENTO_RECUSADO\n503: error FALHA_GATEWAY e o pedido continua AGUARDANDO_PAGAMENTO')
    paragrafo(doc, "Depois da aprovação, a cozinha avança o status para EM_PREPARO e PRONTO. O atendente conclui em ENTREGUE. O cliente recebe 403 se tentar produzir o próprio pedido. O cancelamento exige motivo e devolve estoque e pontos. A sequência abaixo é esse fluxo.")
    figura(doc, figuras["sequencia"], "Figura 2 — Sequência do pagamento simulado")
    titulo(doc, "3.4 Diagramas do sistema", 2)
    titulo(doc, "3.4.1 Diagrama de casos de uso", 3)
    paragrafo(doc, "Os atores são o cliente, o atendente, a cozinha, o gerente ou administrador e o gateway. O cliente consulta o cardápio e abre o pedido. O atendente faz o mesmo no balcão, em nome de um cliente. A cozinha só move o status de produção. O gerente mexe no estoque, no desconto manual e no relatório da própria unidade. O administrador vê a rede. O gateway não decide o pedido: ele só responde aprovado, recusado ou sem comunicação.")
    figura(doc, figuras["casos"], "Figura 3 — Casos de uso")
    paragrafo(doc, "No caso crítico, o ator informa canal, unidade, itens e forma de pagamento. O sistema valida o canal, confirma o cardápio da unidade, recusa item fora da temporada e recusa quantidade acima do saldo. Grava o pedido em AGUARDANDO_PAGAMENTO e reserva o estoque. A aprovação leva a RECEBIDO. A recusa devolve a reserva. Produto sazonal, na carga inicial, só vende canjica e pamonha de 1 de junho a 31 de julho de 2026.")
    titulo(doc, "3.4.2 Diagrama entidade-relacionamento (DER) lógico", 3)
    paragrafo(doc, "O banco separa catálogo, cardápio local, saldo, pedido e pagamento. A unidade do tipo REDUZIDA simplesmente tem menos linhas de cardápio. O preço do item é uma fotografia da hora da venda. O pagamento guarda o retorno do mock, nunca um número de cartão. Consentimento, conta de pontos e auditoria ficam em tabelas próprias.")
    figura(doc, figuras["der"], "Figura 4 — DER lógico")
    tabela(doc, [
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
    ])
    titulo(doc, "3.4.3 Diagrama de classes", 3)
    paragrafo(doc, "O pedido é o agregado: ele conhece os itens, o canal e os descontos, e a mudança de status obedece a uma tabela de transições. Estoque, fidelidade e gateway ficam ao lado, orquestrados pelo caso de uso. O diagrama descreve as mesmas tabelas e as mesmas rotas: pedido, item, pagamento e estoque são /pedidos, /pagamentos e /estoque.")
    figura(doc, figuras["classes"], "Figura 5 — Classes de domínio")
    titulo(doc, "3.4.4 Tecnologias utilizadas", 3)
    paragrafo(doc, "A linguagem é Python 3.12 com FastAPI, SQLAlchemy, Alembic e SQLite. O motivo prático é a execução: o avaliador instala as dependências e sobe a API sem JDK nem um servidor de banco. O motivo de projeto é o Swagger nativo e a facilidade de mostrar as quatro camadas. A URL do banco está em variável de ambiente; PostgreSQL entra sem reescrever o domínio. A autenticação usa JWT e bcrypt. Os testes usam pytest. A coleção de correção está no Postman. Para o horário de pico, a evolução natural é mais de uma instância da API, sem sessão no processo, com o pagamento continuando fora da transação principal.")

    titulo(doc, "4 Plano de testes", 1)
    titulo(doc, "4.1 Estratégia de testes", 2)
    paragrafo(doc, "A validação combina três meios. O pytest exercita a regra pura, sem HTTP, e o fluxo da API com o TestClient do FastAPI, em um banco separado do ambiente de demonstração. A coleção Postman repete os mesmos cenários contra a API no ar, na ordem das pastas 01 Auth, 02 Fluxo critico e 03 Erros e regras. O Swagger serve para o avaliador repetir o caminho à mão: login, autorização, pedido, pagamento e status. Os negativos importam mais do que o caminho feliz: estoque insuficiente não grava pedido, recusa devolve o saldo, falha do gateway deixa o pedido aguardando, e o cliente sem consentimento não resgata ponto.")
    titulo(doc, "4.2 Evidências e meios de acesso", 2)
    paragrafo(doc, "A suíte automática roda com python -m pytest, na pasta do projeto e com o ambiente virtual ativo. São 24 testes, de T01 a T19 na API e os testes de regra de temporada, status, desconto e consentimento. A coleção está em postman/Raizes_do_Nordeste.postman_collection.json. A documentação interativa fica em http://127.0.0.1:8000/docs. A API sobe com python -m uvicorn app.main:app --host 127.0.0.1 --port 8000.")
    paragrafo(doc, "Usuários de laboratório: admin@raizesdonordeste.com.br / Admin@123; gerente.recife@raizesdonordeste.com.br / Gerente@123; atendente e cozinha no mesmo domínio com Atendente@123 e Cozinha@123; maria.cliente@email.com e joao.cliente@email.com com Cliente@123. Maria consentiu a fidelidade e começa com 200 pontos. João não consentiu. No Swagger, Authorize pede só o accessToken.")
    paragrafo(doc, "Repositório: https://github.com/SEU_USUARIO/raizes-do-nordeste-api. O roteiro zera o critério de entrega técnica se o avaliador não conseguir abrir o repositório. A URL acima deve ser substituída pela publicação pública, também no README.", italico=True)
    paragrafo(doc, "Identificadores da carga inicial: unidades 1 Recife, 2 Olinda, 3 João Pessoa e 4 Caruaru; produtos 1 tapioca, 2 cuscuz, 3 bolo de macaxeira, 4 suco de cajá, 5 café, 6 canjica e 7 pamonha. Olinda não oferece canjica e tem uma unidade de bolo, de propósito, para os testes 404 e 409.", italico=True)
    tabela(doc, [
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
    ])
    paragrafo(doc, "O teste de estoque insuficiente não grava pedido: a transação desfaz a tentativa. O teste de recusa confere que o café volta ao saldo anterior. O teste de pontos confere o dobro para quem consentiu, por causa da campanha segmentada. João, sem consentimento, recebe 409 ao simular resgate. Esses negativos importam mais do que repetir cadastros felizes, porque são as falhas de um sábado de pico.")

    titulo(doc, "5 Conclusão", 1)
    paragrafo(doc, "O que foi entregue é o fluxo que a loja não pode errar: o pedido nasce com canal, reserva o estoque da unidade, só muda para recebido quando o gateway simulado aprova, e a cozinha anda por status autorizados. Recusa e cancelamento devolvem o saldo. Pontos só existem com consentimento. Desconto manual e mudança de status deixam rastro.")
    paragrafo(doc, "O DER, as classes e o caso de uso descrevem o mesmo agregado que as rotas persistem. Pedido, item, pagamento e estoque do diagrama são as tabelas e os endpoints /pedidos, /pagamentos e /estoque. A sequência do pagamento é o corpo de POST /pagamentos/mock. Não há um modelo no papel e outro no código.")
    paragrafo(doc, "Ficou de fora, de propósito, o adquirente real, a emissão fiscal e a fila de pico. Colocar um provedor de cartão dentro do prazo acadêmico aumentaria o risco sem ensinar a regra. A porta do gateway e o registro da falha já mostram o desenho que a rede pediu: o sistema principal não processa pagamento, só pede, recebe e registra.")
    paragrafo(doc, "O ponto a defender não é a quantidade de rotas. É a razão de cada status HTTP, a fotografia do preço, a idempotência e o fato de a LGPD estar na tabela de consentimento e não só no texto. O passo que falta para a rede real é publicar o repositório, trocar o segredo do token e apontar a URL para um PostgreSQL com backup.")

    titulo(doc, "Referências", 1)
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
        paragrafo(doc, referencia, recuo=False)

    doc.save(SAIDA)
    print(SAIDA)


if __name__ == "__main__":
    construir()
