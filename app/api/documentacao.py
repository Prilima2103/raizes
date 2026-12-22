"""Página do Swagger com a identidade visual da rede."""

from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse, Response

from app.core.config import settings

FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="32" fill="#f7f3ec"/>
<circle cx="32" cy="32" r="22" fill="none" stroke="#8aa394" stroke-width="1.4"/>
<path d="M32 44c-6-6-11-11-11-17a11 11 0 0 1 22 0c0 6-5 11-11 17z" fill="none" stroke="#6d8b78" stroke-width="1.4"/>
<circle cx="32" cy="27" r="2.2" fill="#c4a394"/>
</svg>"""

ESTILO = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Source+Sans+3:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
  :root {
    --papel: #efe4d4;
    --cartao: #fffaf3;
    --tinta: #24302a;
    --tinta-suave: #5e564c;
    --verde: #2a4538;
    --sage: #3f6b56;
    --blush: #9a5c48;
    --vinho: #8a4545;
    --linha: #e0d3c2;
    --linha-forte: #d4c4ae;
  }
  html { scroll-behavior: smooth; }
  body {
    margin: 0;
    background: var(--papel);
    color: var(--tinta);
  }
  .marca {
    position: sticky;
    top: 0;
    z-index: 40;
    background: var(--verde);
    color: #f6f1e8;
    box-shadow: 0 8px 22px rgba(36, 48, 42, 0.12);
  }
  .marca-inner {
    max-width: 1080px;
    margin: 0 auto;
    padding: 18px 32px 16px;
    display: flex;
    align-items: center;
    gap: 16px;
  }
  .selo {
    width: 42px;
    height: 42px;
    border-radius: 50%;
    background: rgba(246, 241, 232, 0.08);
    border: 1px solid rgba(246, 241, 232, 0.35);
    color: #f6f1e8;
    display: grid;
    place-items: center;
    font-family: Fraunces, Georgia, serif;
    font-weight: 560;
    font-size: 14px;
    letter-spacing: 0.04em;
  }
  .sobretitulo {
    margin: 0;
    font-family: "Source Sans 3", "Segoe UI", sans-serif;
    font-size: 10px;
    font-weight: 500;
    letter-spacing: 0.24em;
    text-transform: uppercase;
    color: rgba(246, 241, 232, 0.72);
  }
  .marca h1 {
    margin: 1px 0 0;
    font-family: Fraunces, Georgia, serif;
    font-size: 28px;
    font-weight: 560;
    letter-spacing: -0.015em;
    color: #f6f1e8;
  }
  .linha {
    margin: 1px 0 0;
    font-family: "Source Sans 3", "Segoe UI", sans-serif;
    font-size: 13px;
    font-weight: 400;
    color: rgba(246, 241, 232, 0.82);
  }
  .aluna {
    margin: 6px 0 0;
    font-family: "Source Sans 3", "Segoe UI", sans-serif;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.06em;
    color: #f6f1e8;
  }
  .versao {
    margin-left: auto;
    border: 1px solid rgba(246, 241, 232, 0.35);
    background: rgba(246, 241, 232, 0.08);
    color: #f6f1e8;
    border-radius: 999px;
    padding: 4px 12px;
    font-family: "Source Sans 3", "Segoe UI", sans-serif;
    font-size: 12px;
    font-weight: 400;
    letter-spacing: 0.06em;
  }
  .swagger-ui {
    font-family: "Source Sans 3", "Segoe UI", sans-serif;
    color: var(--tinta);
    -webkit-font-smoothing: antialiased;
  }
  .swagger-ui .microlight,
  .swagger-ui textarea,
  .swagger-ui .highlight-code,
  .swagger-ui .model,
  .swagger-ui .prop-type {
    font-family: "IBM Plex Mono", ui-monospace, Consolas, monospace;
    font-size: 12.5px;
  }
  .swagger-ui .topbar { display: none; }
  .swagger-ui .wrapper { max-width: 1080px; padding: 0 32px 56px; }
  .swagger-ui .info {
    margin: 28px 0 10px;
    background: var(--cartao);
    border: 1px solid var(--linha);
    border-radius: 22px;
    padding: 6px 10px 2px;
    box-shadow: none;
  }
  .swagger-ui .info .title {
    font-family: Fraunces, Georgia, serif;
    font-weight: 560;
    color: var(--verde);
    font-size: 28px;
    letter-spacing: -0.015em;
  }
  .swagger-ui .info .title small,
  .swagger-ui .info .title small.version-stamp { background: transparent; }
  .swagger-ui .info .title small pre {
    background: var(--verde) !important;
    border: 1px solid var(--verde) !important;
    color: #f6f1e8 !important;
    font-family: "Source Sans 3", "Segoe UI", sans-serif !important;
    font-weight: 500 !important;
    border-radius: 999px !important;
    padding: 2px 8px !important;
  }
  .swagger-ui .info p,
  .swagger-ui .info li,
  .swagger-ui .info h3,
  .swagger-ui .renderedMarkdown p,
  .swagger-ui .renderedMarkdown li {
    font-family: "Source Sans 3", "Segoe UI", sans-serif;
    color: var(--tinta);
    font-weight: 400;
    font-size: 15.5px;
    line-height: 1.55;
  }
  .swagger-ui .info h3,
  .swagger-ui .renderedMarkdown h3 {
    font-family: Fraunces, Georgia, serif;
    font-weight: 500;
    font-size: 18px;
    color: var(--verde);
  }
  .swagger-ui .info a { color: var(--sage); font-weight: 500; }
  .swagger-ui .info code,
  .swagger-ui .renderedMarkdown code {
    background: #f3e6d4;
    color: #5c4030;
    border-radius: 6px;
    padding: 1px 6px;
    font-size: 0.92em;
  }
  .swagger-ui > div { position: relative; }
  .swagger-ui .scheme-container {
    position: absolute;
    top: 36px;
    right: 48px;
    width: auto;
    margin: 0;
    padding: 0;
    background: transparent;
    box-shadow: none;
    z-index: 2;
  }
  .swagger-ui .btn.authorize {
    background: var(--verde);
    border: 1px solid var(--verde);
    color: #f6f1e8;
    border-radius: 999px;
    padding: 6px 16px;
    font-family: "Source Sans 3", "Segoe UI", sans-serif;
    font-weight: 500;
    letter-spacing: 0.02em;
    box-shadow: none;
  }
  .swagger-ui .btn.authorize svg { fill: #f6f1e8; }
  .swagger-ui .btn.authorize:hover {
    background: #355646;
    border-color: #355646;
    color: #f6f1e8;
  }
  .swagger-ui .filter-container { margin: 8px 0 4px; padding: 8px 0; }
  .swagger-ui .filter .operation-filter-input {
    border: 1px solid var(--linha);
    border-radius: 999px;
    padding: 11px 18px;
    background: var(--cartao);
    font-family: "Source Sans 3", "Segoe UI", sans-serif;
    font-weight: 400;
    color: var(--tinta);
    box-shadow: none;
  }
  .swagger-ui .filter .operation-filter-input:focus {
    border-color: #c9d5cc;
    outline: none;
  }
  .swagger-ui .opblock-tag {
    font-family: Fraunces, Georgia, serif;
    font-weight: 560;
    color: var(--verde);
    border-bottom: none;
    font-size: 22px;
    letter-spacing: -0.01em;
    padding: 22px 4px 8px;
  }
  .swagger-ui .opblock-tag small {
    font-family: "Source Sans 3", "Segoe UI", sans-serif;
    font-size: 13px;
    font-weight: 400;
    color: var(--tinta-suave);
  }
  .swagger-ui .opblock-tag svg { fill: #8d7b68; }
  .swagger-ui .opblock {
    border-radius: 16px;
    box-shadow: none;
    border: 1px solid var(--linha) !important;
    background: var(--cartao) !important;
    margin: 0 0 8px;
    overflow: hidden;
  }
  .swagger-ui .opblock .opblock-summary {
    padding: 4px 14px;
    border-bottom: none;
  }
  .swagger-ui .opblock .opblock-summary-method {
    border-radius: 999px;
    min-width: 68px;
    padding: 5px 0;
    font-family: "Source Sans 3", "Segoe UI", sans-serif;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.03em;
    text-shadow: none;
    background: #2f5344 !important;
    color: #fffaf3 !important;
  }
  .swagger-ui .opblock.opblock-get { background: #f7faf8 !important; border-color: #d3e2d8 !important; }
  .swagger-ui .opblock.opblock-post { background: #f6f8f6 !important; border-color: #d5e0d6 !important; }
  .swagger-ui .opblock.opblock-patch { background: #fbf7f4 !important; border-color: #ead8ce !important; }
  .swagger-ui .opblock.opblock-put { background: #faf7f2 !important; border-color: #e6d8c6 !important; }
  .swagger-ui .opblock.opblock-delete { background: #fbf6f6 !important; border-color: #ead4d4 !important; }
  .swagger-ui .opblock.opblock-get .opblock-summary-method { background: #4f7d68 !important; color: #fffaf3 !important; }
  .swagger-ui .opblock.opblock-post .opblock-summary-method { background: #2f5344 !important; color: #fffaf3 !important; }
  .swagger-ui .opblock.opblock-patch .opblock-summary-method { background: #a86b58 !important; color: #fffaf3 !important; }
  .swagger-ui .opblock .opblock-summary-path,
  .swagger-ui .opblock .opblock-summary-path__deprecated,
  .swagger-ui .opblock .opblock-summary-path a {
    font-family: "Source Sans 3", "Segoe UI", sans-serif !important;
    font-size: 15px !important;
    font-weight: 600 !important;
    color: #24302a;
  }
  .swagger-ui .opblock .opblock-summary-description {
    font-family: "Source Sans 3", "Segoe UI", sans-serif !important;
    font-size: 14.5px !important;
    font-weight: 400 !important;
    color: #5e564c;
  }
  .swagger-ui .opblock.opblock-put .opblock-summary-method { background: #8a6a45 !important; color: #fffaf3 !important; }
  .swagger-ui .opblock.opblock-delete .opblock-summary-method { background: #8a4545 !important; color: #fffaf3 !important; }
  .swagger-ui .authorization__btn svg,
  .swagger-ui .expand-methods svg,
  .swagger-ui .expand-operation svg,
  .swagger-ui .opblock-control-arrow svg { fill: #6e6256; }
  .swagger-ui .opblock-body,
  .swagger-ui .opblock-section-header {
    background: #fbf8f4 !important;
    box-shadow: none;
  }
  .swagger-ui .opblock-section-header {
    border-bottom: 1px solid var(--linha);
  }
  .swagger-ui .opblock-section-header h4,
  .swagger-ui .opblock-title,
  .swagger-ui label,
  .swagger-ui .parameter__name,
  .swagger-ui .response-col_status,
  .swagger-ui table thead tr th {
    font-family: "Source Sans 3", "Segoe UI", sans-serif;
    color: var(--tinta);
    font-weight: 500;
  }
  .swagger-ui .btn {
    font-family: "Source Sans 3", "Segoe UI", sans-serif;
    border-radius: 999px;
    box-shadow: none;
  }
  .swagger-ui .btn.execute {
    background: #6d8b78;
    border-color: #6d8b78;
  }
  .swagger-ui .btn.cancel { border-radius: 999px; }
  section.models {
    border: 1px solid var(--linha);
    border-radius: 22px;
    background: var(--cartao);
  }
  .swagger-ui section.models {
    border: 1px solid var(--linha);
    border-radius: 22px;
    background: var(--cartao);
  }
  .swagger-ui section.models h4,
  .swagger-ui section.models .models-control {
    font-family: Fraunces, Georgia, serif;
    font-weight: 500;
    color: var(--verde);
  }
  .swagger-ui .model-box,
  .swagger-ui .responses-inner,
  .swagger-ui .model {
    font-family: "Source Sans 3", "Segoe UI", sans-serif;
  }
  @media (max-width: 720px) {
    .marca h1 { font-size: 22px; }
    .versao { display: none; }
    .marca-inner, .swagger-ui .wrapper { padding-left: 16px; padding-right: 16px; }
    .swagger-ui .scheme-container {
      position: static;
      margin: 8px 16px 0;
    }
  }
</style>
"""


def favicon() -> Response:
    return Response(content=FAVICON_SVG, media_type="image/svg+xml")


def pagina_swagger() -> HTMLResponse:
    resposta = get_swagger_ui_html(
        openapi_url="/openapi.json",
        title=f"Raízes do Nordeste · v{settings.app_version}",
        swagger_favicon_url="/favicon.svg",
        swagger_ui_parameters={
            "docExpansion": "list",
            "defaultModelsExpandDepth": 1,
            "defaultModelExpandDepth": 2,
            "filter": True,
            "persistAuthorization": True,
            "displayRequestDuration": True,
            "deepLinking": True,
            "syntaxHighlight": {"theme": "idea"},
        },
    )
    html = resposta.body.decode("utf-8")
    html = html.replace("</head>", ESTILO + "</head>", 1)
    faixa = f"""
    <header class="marca">
      <div class="marca-inner">
        <div class="selo" aria-hidden="true">RN</div>
        <div>
          <p class="sobretitulo">Tecnologia, tradição e escala</p>
          <h1>Raízes do Nordeste</h1>
          <p class="linha">Contrato da API para pedido, estoque, pagamento e fidelidade</p>
          <p class="aluna">{settings.aluno_nome.upper()} | RU: {settings.aluno_ru}</p>
        </div>
        <span class="versao">versão {settings.app_version}</span>
      </div>
    </header>
    """
    html = html.replace("<body>", "<body>" + faixa, 1)
    return HTMLResponse(html)
