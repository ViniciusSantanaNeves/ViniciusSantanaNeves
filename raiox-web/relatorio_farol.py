# -*- coding: utf-8 -*-
"""
Relatório Raio-X do Anúncio em formato FAROL (33hosts).

Modelo objetivo: uma planilha única de itens com 3 sinais de qualidade
(muito bom, razoável, muito ruim) e colunas lado a lado "Como o seu está"
e "O ideal". Fotografia ganha uma análise separada mais profunda.

Esquema do dicionário esperado:
{
  "imovel": str,
  "tese": str (2 a 4 linhas, sem encher linguiça),
  "contexto": [{"campo", "valor"}],           # 4 a 6 linhas
  "tabela": [{"item", "farol": "verde|amarelo|vermelho",
              "como_esta", "ideal"}],
  "fotos": {
     "resumo": str,
     "capa": {"farol", "como_esta", "ideal",
              "foto_atual": int, "foto_ideal": int},   # 0 = sem imagem
     "pontos": [{"item", "farol", "como_esta", "ideal"}],
     # análise foto a foto: qualidade (exposição, ângulo, composição) e legenda
     "analise": [{"foto": int, "farol", "legenda_atual": str ("" = sem legenda),
                  "tecnica": str, "legenda_ideal": str ("" = manter),
                  "ajuste": str ("" = nenhum)}],
  },
  "sugestoes": {                                # opcional
     "resumo": str,
     # lista 1: o que faz diferença, por categoria (base: comodidades.FAZ_DIFERENCA)
     "grupos": [{"titulo", "itens": [{"item", "prioridade": "tem|recomendado"}]}],
     # lista 2: itens pessoais e complementos (base: comodidades.AGREGAR)
     "agregar": [{"item", "prioridade": "tem|agregar|opcional"}],
  },

Regras de conteúdo do modelo farol:
  * "Como o seu está" cita o texto literal do anúncio; "O ideal" traz o texto
    substituto pronto. Sem análise e sem receita de método.
  * A planilha só tem configuração do anúncio. Itens físicos da casa vão
    para as listas de comodidades.
  * Enxoval não é item de compra. Foto com cama posta é ilustrativa e está
    correta; só se cobra, na linha Descrição, o aviso de enxoval não incluso
    com aluguel pela parceira, quando ele estiver ausente.
  "avaliacoes": {                               # opcional: só quando o anúncio tem avaliações
     "nota_geral": str, "total": str,
     "categorias": [{"categoria", "nota"}],     # de coletar_avaliacoes.js
     "resumo": str,
     "fortes": [{"ponto", "trecho"}],           # trecho = o que hóspedes escreveram
     "criticos": [{"ponto", "farol", "trecho", "ideal"}],
  },
  "desempenho": {
     "leitura": str,                            # 2 a 3 frases sobre como o imóvel deve estar indo
     "destaques": [{"titulo", "texto"}],        # 3 observações novas, não repetir o que o relatório já disse
  },
  "oferta": str,                                # parágrafo do CTA, adaptado ao proprietário
  "auto_auditoria": bool,                       # opcional: True para imóvel operado pela 33hosts
}

Fechamento: sem plano de ação (o relatório já diz o que fazer linha a linha).
O fim traz o Índice Raio-X (calculado dos faróis), a leitura de desempenho
com informação nova e o CTA da 33hosts.

Descrição: cada seção do editor (Resumo, O espaço, Acesso do hóspede,
Interação com o hóspede, Outras observações, Vizinhança, Como se locomover,
extraídas por secoes_descricao.py) é uma linha própria da tabela. Seção em
branco tem farol vermelho e o texto pronto na coluna O ideal.
Avaliações: trechos citados sem nomes de hóspedes ou anfitriões.
"""
import html
import json
import os
import re
import subprocess
import unicodedata
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
FONTS = (APP_DIR / "static" / "fonts").as_posix()
CHROME = os.environ.get("CHROME_PATH", "chromium")

FAROL = {
    "verde": ("#5B8A6B", "Muito bom"),
    "amarelo": ("#C99A3C", "Razoável"),
    "vermelho": ("#B4534B", "Muito ruim"),
    # fora da nota
    "nao_verificado": ("#A3A198", "Não verificado"),
    "decisao": ("#6F6D65", "Decisão da operação"),
}
NA_NOTA = ("verde", "amarelo", "vermelho")
PESO = {"verde": 1.0, "amarelo": 0.5, "vermelho": 0.0}

# Termo descontinuado pela marca: nunca pode aparecer no material
TERMOS_PROIBIDOS = ("anfitriões profissionais", "anfitrioes profissionais")

# ----------------------------------------------------------------------------
# Título: critérios fixos (a mesma entrada dá sempre o mesmo resultado)
# ----------------------------------------------------------------------------
CLICHES = ("airbnb", "bela", "belo", "linda", "lindo", "espaçosa", "espaçoso", "confortável",
           "aconchegante", "charmosa", "charmoso", "pertinho", "paraíso", "imperdível", "maravilhosa",
           "maravilhoso", "incrível", "luxo", "luxuosa", "pé na areia")
LIMITE_TITULO = 50


def _sem_acento(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def avaliar_titulo(titulo: str, bairros: list, diferenciais: list) -> list:
    """Devolve a lista de critérios que o título não cumpre (vazia = manter)."""
    falhas = []
    t = _sem_acento(titulo)
    if len(titulo) > LIMITE_TITULO:
        falhas.append(f"Tem {len(titulo)} caracteres; passa de {LIMITE_TITULO}.")
    if diferenciais and not any(t.startswith(_sem_acento(x)) for x in diferenciais):
        falhas.append("Não começa pelo diferencial mais forte da casa.")
    if bairros and not any(_sem_acento(b) in t for b in bairros):
        falhas.append("Não cita o bairro ou a praia.")
    usados = [c for c in CLICHES if re.search(r"\b" + re.escape(_sem_acento(c)) + r"\b", t)]
    if usados:
        falhas.append("Usa termo genérico ou não comprovável: " + ", ".join(usados) + ".")
    if re.search("[\u2013\u2014]", titulo) or re.search("[\U0001F300-\U0001FAFF\u2600-\u27BF]", titulo):
        falhas.append("Usa travessão ou emoji.")
    return falhas


def _linha_titulo(t: dict, decisoes: list) -> dict:
    atual = t["atual"]
    dec = next((x for x in decisoes if x.get("linha") == "Título"), None)
    if dec:
        return {"item": "Título", "farol": "decisao", "como_esta": f'"{atual}"',
                "ideal": f"Decisão da operação: {dec['decisao']}"}
    falhas = avaliar_titulo(atual, t.get("bairros", []), t.get("diferenciais", []))
    if not falhas:
        return {"item": "Título", "farol": "verde", "como_esta": f'"{atual}"',
                "ideal": "Manter exatamente como está."}
    sug = t.get("sugestao", "")
    if not sug:
        raise ValueError("Título falha em critérios e não há sugestão: " + " ".join(falhas))
    falhas_sug = avaliar_titulo(sug, t.get("bairros", []), t.get("diferenciais", []))
    if falhas_sug:
        raise ValueError(f"A sugestão de título também falha: {falhas_sug}")
    return {"item": "Título", "farol": "amarelo",
            "como_esta": f'"{atual}"\nO que falta: ' + " ".join(falhas),
            "ideal": f'"{sug}"'}


# ----------------------------------------------------------------------------
# Decisões da casa (preenchidas antes de rodar)
# ----------------------------------------------------------------------------
def carregar_decisoes(id_anuncio: str) -> list:
    """Lê raiox-web/decisoes/<id>.json, se existir. Formato:
    [{"item": "Reserva Imediata", "decisao": "Desligada por escolha",
      "linha": "Reserva Imediata", "comodidade": null}]
    linha: item da planilha afetado; comodidade: item da lista-mestre afetado."""
    p = APP_DIR / "decisoes" / f"{id_anuncio}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def _aplicar_decisoes(tabela: list, decisoes: list) -> list:
    por_linha = {x["linha"]: x for x in decisoes if x.get("linha")}
    out = []
    for r in tabela:
        if r["item"] in por_linha and r["farol"] != "decisao":
            r = dict(r, farol="decisao", ideal=f"Decisão da operação: {por_linha[r['item']]['decisao']}")
        out.append(r)
    return out


# ----------------------------------------------------------------------------
# Trava de contradições e regras fixas (roda antes de gerar o PDF)
# ----------------------------------------------------------------------------
def validar(d: dict) -> list:
    import comodidades as cm
    problemas = []
    texto = json.dumps(d, ensure_ascii=False).lower()
    for t in TERMOS_PROIBIDOS:
        if t in texto:
            problemas.append(f"Termo descontinuado no conteúdo: {t}")

    incluidas = (d.get("comodidades_anuncio") or {}).get("incluidas", [])
    sug = d.get("sugestoes") or {}
    todos = [i for g in sug.get("grupos", []) for i in g["itens"]] + sug.get("agregar", [])
    tem_grade = {i["item"] for i in todos if i["prioridade"] == "tem"}

    for i in todos:
        if i["prioridade"] in ("recomendado", "agregar", "opcional") and any(p in i["item"].lower() for p in cm.PROIBIDOS):
            problemas.append(f"Enxoval recomendado (proibido): {i['item']}")
        if i["prioridade"] == "recomendado" and incluidas and cm.declarado(i["item"], incluidas):
            problemas.append(f"Comodidade recomendada mas já declarada no anúncio: {i['item']}")

    for r in d["tabela"]:
        m = re.search(r"Acrescentar à lista:\s*(.+?)\.?$", r.get("ideal", ""))
        if m:
            for nome in [x.strip(" .") for x in m.group(1).split("·")]:
                if any(nome.lower() == x.lower() for x in incluidas):
                    problemas.append(f"Pede para acrescentar item já declarado: {nome}")
                for mestre, sin in cm.SINONIMOS.items():
                    if any(nome.lower() == s.lower() for s in sin) and mestre in tem_grade:
                        problemas.append(f"Pede para acrescentar {nome}, mas Comodidades mostra {mestre} como Já tem")
                if any(p in nome.lower() for p in cm.PROIBIDOS):
                    problemas.append(f"Enxoval sugerido na planilha (proibido): {nome}")
        if r["item"] == "Política de cancelamento" and "flexível" in r.get("ideal", "").lower() \
                and "opção" not in r.get("ideal", "").lower():
            problemas.append("Cancelamento: não sugerir política flexível como ideal (é decisão de negócio)")
    return problemas


def _foto(fotos_dir: str, n: int) -> str:
    return f"{fotos_dir}/foto-{n:02d}.jpg"


def _celula_farol(farol: str) -> str:
    cor, rotulo = FAROL[farol]
    dot = (f'<span class="dot vazio" style="border-color:{cor}"></span>' if farol == "nao_verificado"
           else f'<span class="dot" style="background:{cor}"></span>')
    return f'<td class="farol">{dot}<span class="flabel" style="color:{cor}">{rotulo}</span></td>'


def _txt(t: str) -> str:
    return html.escape(t).replace("\n", "<br>")


def _linhas(linhas: list) -> str:
    out = ""
    for r in linhas:
        cls = ' class="fora"' if r["farol"] not in NA_NOTA else ""
        out += (f'<tr{cls}><td class="item">{html.escape(r["item"])}</td>'
                f'{_celula_farol(r["farol"])}'
                f'<td>{_txt(r["como_esta"])}</td>'
                f'<td class="ideal">{_txt(r["ideal"])}</td></tr>')
    return out


def _nota_farol(nota: str) -> str:
    try:
        v = float(nota.replace(",", "."))
    except ValueError:
        return "amarelo"
    return "verde" if v >= 4.9 else ("amarelo" if v >= 4.7 else "vermelho")


def _secao_avaliacoes(av: dict) -> str:
    if not av:
        return ""
    tiles = "".join(
        f'<div><b style="color:{FAROL[_nota_farol(c["nota"])][0]}">{html.escape(c["nota"])}</b>'
        f'<span>{html.escape(c["categoria"])}</span></div>' for c in av.get("categorias", []))
    fortes = "".join(
        f'<tr><td class="item">{html.escape(f["ponto"])}</td><td>&ldquo;{_txt(f["trecho"])}&rdquo;</td></tr>'
        for f in av.get("fortes", []))
    criticos = "".join(
        f'<tr><td class="item">{html.escape(c["ponto"])}</td>{_celula_farol(c["farol"])}'
        f'<td>&ldquo;{_txt(c["trecho"])}&rdquo;</td><td class="ideal">{_txt(c["ideal"])}</td></tr>'
        for c in av.get("criticos", []))
    t_fortes = (f'<div class="bloco-galeria"><h3>Pontos fortes</h3><table class="planilha">'
                f'<thead><tr><th class="c-item">Ponto</th><th>O que os hóspedes escreveram</th></tr></thead>'
                f'<tbody>{fortes}</tbody></table></div>') if fortes else ""
    t_crit = (f'<h3>Pontos críticos</h3><table class="planilha"><thead><tr><th class="c-item">Ponto</th>'
              f'<th class="c-farol">Farol</th><th>Como o seu está: o que os hóspedes escreveram</th>'
              f'<th class="h-ideal">O ideal</th></tr></thead><tbody>{criticos}</tbody></table>') if criticos else ""
    return f"""
<div class="sec">
  <div class="eyebrow">Avaliações</div>
  <h2>O que os hóspedes dizem.</h2>
  <p class="tese">Nota geral {html.escape(av.get('nota_geral', ''))} em {html.escape(av.get('total', ''))} avaliações.
  {html.escape(av.get('resumo', ''))}</p>
  <div class="placar notas">{tiles}</div>
  {t_fortes}
  {t_crit}
</div>"""


def _conta(linhas: list) -> dict:
    c = {k: 0 for k in FAROL}
    for r in linhas:
        c[r["farol"]] += 1
    return c


def render_html(d: dict, data_rotulo: str, fotos_dir: str, fotos_disponiveis: int) -> str:
    decisoes = d.get("decisoes") or []
    tabela_dados = list(d["tabela"])
    if d.get("titulo"):
        tabela_dados = [_linha_titulo(d["titulo"], decisoes)] + [r for r in tabela_dados if r["item"] != "Título"]
    tabela_dados = _aplicar_decisoes(tabela_dados, decisoes)
    d = dict(d, tabela=tabela_dados)
    problemas = validar(d)
    if problemas:
        raise ValueError("Raio-X bloqueado pela checagem:\n- " + "\n- ".join(problemas))

    fotos = d["fotos"]
    placar = _conta(d["tabela"])
    fora_da_nota = [r for r in d["tabela"] if r["farol"] not in NA_NOTA]
    pontos_fotos = [fotos["capa"] | {"item": "Foto de capa"}] + fotos["pontos"]

    ctx = "".join(f"<tr><th>{html.escape(c['campo'])}</th><td>{html.escape(c['valor'])}</td></tr>"
                  for c in d["contexto"])

    cab = ('<thead><tr><th class="c-item">Item</th><th class="c-farol">Farol</th>'
           '<th>Como o seu está</th><th class="h-ideal">O ideal</th></tr></thead>')
    tabela = f'<table class="planilha">{cab}<tbody>{_linhas(d["tabela"])}</tbody></table>'
    tabela_fotos = f'<table class="planilha">{cab}<tbody>{_linhas(pontos_fotos)}</tbody></table>'

    duo = ""
    fa, fi = int(fotos["capa"].get("foto_atual") or 0), int(fotos["capa"].get("foto_ideal") or 0)
    if 1 <= fa <= fotos_disponiveis and 1 <= fi <= fotos_disponiveis:
        ca, _ = FAROL[fotos["capa"]["farol"]]
        duo = f"""
        <div class="duo">
          <figure style="border-top:3px solid {ca}"><img src="{_foto(fotos_dir, fa)}">
            <figcaption><strong>Como o seu está:</strong> capa atual</figcaption></figure>
          <figure style="border-top:3px solid {FAROL['verde'][0]}"><img src="{_foto(fotos_dir, fi)}">
            <figcaption><strong>O ideal:</strong> candidata a capa já existente na galeria</figcaption></figure>
        </div>"""

    linhas_fotos = ""
    for a in fotos.get("analise", []):
        if not 1 <= a["foto"] <= fotos_disponiveis:
            continue
        atual = (f'&ldquo;{html.escape(a["legenda_atual"])}&rdquo;' if a["legenda_atual"]
                 else '<em>Sem legenda</em>')
        ajuste = a.get("ajuste", "")
        if not a["legenda_ideal"] and ajuste.startswith("Retirar da galeria"):
            ideal = html.escape(ajuste)
        else:
            ideal = (f'&ldquo;{html.escape(a["legenda_ideal"])}&rdquo;' if a["legenda_ideal"]
                     else 'Manter legenda.')
            if ajuste:
                ideal += f'<span class="ff-nota">{html.escape(ajuste)}</span>'
        linhas_fotos += (
            f'<tr><td class="ff-img"><img src="{_foto(fotos_dir, a["foto"])}">'
            f'<span class="ff-num">Foto {a["foto"]} da galeria</span></td>'
            f'{_celula_farol(a["farol"])}'
            f'<td>{atual}<span class="ff-nota">{html.escape(a["tecnica"])}</span></td>'
            f'<td class="ideal">{ideal}</td></tr>')
    tabela_foto_a_foto = (
        '<table class="planilha ff"><thead><tr><th class="ff-c-img">Foto</th><th class="c-farol">Farol</th>'
        '<th>Como o seu está: legenda e foto</th><th class="h-ideal">O ideal</th></tr></thead>'
        f'<tbody>{linhas_fotos}</tbody></table>') if linhas_fotos else ""

    PRIO = {"tem": ("var(--success)", "Já tem"), "recomendado": ("var(--danger)", "Recomendado"),
            "agregar": ("var(--warning)", "Agregar"), "opcional": ("var(--n500)", "Opcional"),
            "decisao": ("#6F6D65", "Decisão da operação")}

    def _lista(itens):
        out = ""
        for s in itens:
            cor, rot = PRIO.get(s.get("prioridade", "agregar"), PRIO["agregar"])
            out += (f'<div class="com"><span class="com-nome">{html.escape(s["item"])}</span>'
                    f'<span class="pill" style="color:{cor};border-color:{cor}">{rot}</span></div>')
        return f'<div class="com-grid">{out}</div>'

    sug_html = ""
    sug = d.get("sugestoes")
    if sug and sug.get("grupos"):
        grupos_html = "".join(
            f'<div class="bloco-galeria"><h3>{html.escape(g["titulo"])}</h3>{_lista(g["itens"])}</div>'
            for g in sug["grupos"])
        segunda = ""
        if sug.get("agregar"):
            segunda = f"""
  <div class="bloco-galeria">
    <div class="eyebrow" style="margin-top:6mm">Diferenciais</div>
    <h3 style="margin-top:0">Para agregar</h3>
    {_lista(sug['agregar'])}
  </div>"""
        sug_html = f"""
<div class="sec">
  <div class="eyebrow">Comodidades</div>
  <h2>O que faz diferença na reserva.</h2>
  <p>{html.escape(sug.get('resumo', ''))}</p>
  {grupos_html}
  {segunda}
</div>"""

    # Índice Raio-X: só com o que foi verificado (Não verificado e Decisão ficam fora)
    def _pct(valores):
        return round(100 * sum(valores) / len(valores)) if valores else 0

    area_anuncio = _pct([PESO[r["farol"]] for r in d["tabela"] if r["farol"] in NA_NOTA])
    area_fotos = _pct([PESO[r["farol"]] for r in pontos_fotos + fotos.get("analise", []) if r["farol"] in NA_NOTA])
    itens_com = [i for g in (d.get("sugestoes") or {}).get("grupos", []) for i in g["itens"]
                 if i["prioridade"] in ("tem", "recomendado")]
    area_com = _pct([1.0 if i["prioridade"] == "tem" else 0.0 for i in itens_com])
    fora_html = ""
    if fora_da_nota:
        itens = " · ".join(f'{html.escape(r["item"])} ({html.escape(FAROL[r["farol"]][1].lower())})'
                           for r in fora_da_nota)
        fora_html = f'<p class="micro fora-nota"><strong>Fora da nota:</strong> {itens}.</p>'
    areas = [("Anúncio", area_anuncio), ("Fotos", area_fotos)] + ([("Comodidades", area_com)] if itens_com else [])
    indice = round(sum(v for _, v in areas) / len(areas))

    def _cor(v):
        return FAROL["verde" if v >= 80 else ("amarelo" if v >= 55 else "vermelho")][0]

    barras = "".join(
        f'<div class="barra"><div class="barra-rot"><span>{n}</span><b style="color:{_cor(v)}">{v}</b></div>'
        f'<div class="barra-trilho"><div class="barra-cheia" style="width:{v}%;background:{_cor(v)}"></div></div></div>'
        for n, v in areas)
    desempenho = d.get("desempenho") or {}
    destaques = "".join(
        f'<div class="destaque"><div class="destaque-num">{i:02d}</div>'
        f'<div class="destaque-tit">{html.escape(x["titulo"])}</div>'
        f'<p>{html.escape(x["texto"])}</p></div>'
        for i, x in enumerate(desempenho.get("destaques", []), 1))

    if d.get("auto_auditoria"):
        cta_html = f"""
  <div class="oferta">
    <div class="eyebrow">Raio-X do Anúncio <span class="slash">/</span> auto-auditoria 33hosts</div>
    <h2>O mesmo padrão que entregamos aos parceiros, <span class="gold">aplicado à nossa casa</span>.</h2>
    <p>{html.escape(d['oferta'])}</p>
    <div class="cta-grid">
      <div><b>Aplicação pela operação</b><span>Cada mudança apontada aqui entra na rotina da casa.</span></div>
      <div><b>Primeiras estadias</b><span>Acompanhamento próximo até as primeiras avaliações.</span></div>
      <div><b>Novo Raio-X em 90 dias</b><span>Medimos a evolução do índice e do desempenho.</span></div>
    </div>
    <div class="foot"><span>33hosts.com.br</span><span>33hosts <span class="slash">/</span> Raio-X do Anúncio</span></div>
  </div>"""
    else:
        cta_html = f"""
  <div class="oferta">
    <div class="eyebrow">Raio-X do Anúncio <span class="slash">/</span> metodologia 33hosts</div>
    <h2>Este relatório é o começo. <span class="gold">O resultado</span> vem com a 33hosts.</h2>
    <p>{html.escape(d['oferta'])}</p>
    <div class="cta-grid">
      <div><b>Leitura guiada</b><span>20 minutos com nosso especialista para percorrer este Raio-X com você.</span></div>
      <div><b>Implementação</b><span>Aplicamos no seu anúncio cada mudança apontada aqui.</span></div>
      <div><b>Novo Raio-X em 90 dias</b><span>Medimos a evolução do índice e do desempenho.</span></div>
    </div>
    <p class="cta-linha"><strong>Responda o e-mail deste relatório</strong> com o melhor dia e horário para conversarmos.</p>
    <div class="foot"><span>33hosts.com.br</span><span>33hosts <span class="slash">/</span> Raio-X do Anúncio</span></div>
  </div>"""

    n_fora = placar["nao_verificado"] + placar["decisao"]
    placar_fora = (f'<p class="micro" style="text-align:center;margin-top:-2mm">Fora da nota: '
                   f'{placar["nao_verificado"]} não verificados e {placar["decisao"]} decisões da operação.</p>'
                   if n_fora else "")
    decisoes_html = ""
    if decisoes:
        li = "".join(f'<li><b>{html.escape(x["item"])}</b>: {html.escape(x["decisao"])}</li>' for x in decisoes)
        decisoes_html = (f'<div class="legenda decisoes"><p class="micro" style="margin-bottom:1.5mm">'
                         f'<strong>Decisões da casa</strong> (definidas pela operação, não entram na nota)</p>'
                         f'<ul>{li}</ul></div>')

    def card(cor_css, n, rotulo):
        return f'<div><b style="color:{cor_css}">{n}</b><span>{rotulo}</span></div>'

    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>
@font-face {{ font-family:"Linear Grotesk"; src:url("{FONTS}/LinearGrotesk-Light.ttf"); font-weight:300; }}
@font-face {{ font-family:"Linear Grotesk"; src:url("{FONTS}/LinearGrotesk-Regular.ttf"); font-weight:400; }}
@font-face {{ font-family:"Linear Grotesk"; src:url("{FONTS}/LinearGrotesk-Medium.ttf"); font-weight:500; }}
@font-face {{ font-family:"Linear Grotesk"; src:url("{FONTS}/LinearGrotesk-SemiBold.ttf"); font-weight:600; }}
@font-face {{ font-family:"Linear Grotesk"; src:url("{FONTS}/LinearGrotesk-Bold.ttf"); font-weight:700; }}
@font-face {{ font-family:"Linear Grotesk"; src:url("{FONTS}/LinearGrotesk-Black.ttf"); font-weight:900; }}

@page {{ size:A4; margin:16mm 15mm; }}
@page :first {{ margin:0; }}
*{{box-sizing:border-box}}
:root {{
  --gold:#D7C075; --gold-600:#C6AC5B; --gold-100:#F7F1DE;
  --ink:#1C1C1C; --ink-700:#333333;
  --n50:#FAFAF8; --n100:#F3F2EE; --n200:#E7E5DE; --n300:#D4D2C8; --n500:#78766C; --n600:#57564E;
  --success:#5B8A6B; --warning:#C99A3C; --danger:#B4534B;
  --radius-md:8px; --radius-card:14px; --radius-xl:20px;
}}
body{{margin:0;font-family:"Linear Grotesk",Arial,sans-serif;color:var(--ink);line-height:1.45;font-size:10pt;font-weight:300}}
strong{{font-weight:600;color:var(--ink)}}
.cover{{width:210mm;height:297.5mm;background:linear-gradient(180deg,#2C2C2C 0%,#1C1C1C 100%);color:#fff;
  margin:0;padding:22mm 20mm;display:flex;flex-direction:column;page-break-after:always}}
.cover .eyebrow{{color:var(--gold);font-size:8.5pt;letter-spacing:.18em;font-weight:500;text-transform:uppercase}}
.cover .stack{{margin:auto 0;padding-top:20mm}}
.cover .stack .l{{display:block;font-weight:900;font-size:52pt;line-height:1.0;letter-spacing:-0.02em}}
.cover .stack .gold{{color:var(--gold)}}
.cover .sub{{font-weight:300;font-size:12.5pt;color:#D4D2C8;margin-top:10mm;max-width:150mm}}
.cover .sub b{{font-weight:500;color:#fff}}
.cover .foot{{margin-top:auto;border-top:1px solid var(--ink-700);padding-top:5mm;display:flex;justify-content:space-between;
  font-size:8pt;letter-spacing:.18em;text-transform:uppercase;color:var(--n500)}}
.slash{{color:var(--gold);font-weight:600}}
.sec{{page-break-before:always}}
.eyebrow{{font-size:8pt;letter-spacing:.18em;text-transform:uppercase;color:var(--gold-600);font-weight:600;margin-bottom:2mm}}
h2{{font-weight:900;font-size:19pt;letter-spacing:-0.02em;line-height:1.05;margin:0 0 5mm;color:var(--ink)}}
h3{{font-weight:700;font-size:11pt;letter-spacing:-0.01em;margin:6mm 0 2mm;color:var(--ink);page-break-after:avoid}}
p{{margin:0 0 3mm;orphans:3;widows:3}}
.micro{{font-size:8pt;color:var(--n500);letter-spacing:.02em;margin:0 0 2mm}}
.tese{{border-left:4px solid var(--gold);padding:2mm 0 2mm 5mm;margin:4mm 0;font-weight:400;font-size:10.5pt}}
.placar{{display:flex;gap:4mm;margin:5mm 0}}
.placar div{{flex:1;background:#fff;border:1px solid var(--n200);border-radius:var(--radius-xl);padding:4mm 2mm;text-align:center;
  box-shadow:0 1px 3px rgba(28,28,28,.06)}}
.placar b{{display:block;font-weight:900;font-size:17pt;letter-spacing:-0.02em}}
.placar span{{font-size:7.2pt;letter-spacing:.14em;text-transform:uppercase;color:var(--n500);font-weight:500}}
.placar.notas{{gap:2.5mm}}
.placar.notas div{{padding:3mm 1mm}}
.placar.notas b{{font-size:14pt}}
.placar.notas span{{font-size:6.4pt;letter-spacing:.06em}}
.legenda{{background:var(--n50);border:1px solid var(--n200);border-radius:var(--radius-card);
  padding:3.5mm 5mm;margin:4mm 0;page-break-inside:avoid}}
.leg-grid{{display:flex;gap:8mm;font-size:9pt;color:var(--n600)}}
.dot{{display:inline-block;width:3mm;height:3mm;border-radius:999px;vertical-align:-0.3mm}}
.dot.vazio{{background:transparent;border:1.4px solid}}
tr.fora td{{color:var(--n600)}}
tr.fora td.ideal{{background:var(--n50)}}
.ff-num{{display:block;font-size:6.8pt;color:var(--n600);margin-top:0.8mm;font-weight:500}}
.decisoes ul,.fora-nota ul{{margin:0;padding-left:5mm;font-size:8.6pt;color:var(--n600)}}
.fora-nota{{margin-top:4mm;page-break-inside:avoid}}
.leg-grid .dot{{margin-right:1.6mm}}
table{{border-collapse:separate;border-spacing:0;width:100%;margin:3mm 0;font-size:8.7pt;
  border:1px solid var(--n200);border-radius:var(--radius-card);overflow:hidden}}
th,td{{border:0;border-bottom:1px solid var(--n200);border-right:1px solid var(--n200);
  padding:2mm 2.6mm;text-align:left;vertical-align:top;font-weight:300}}
tr td:last-child,tr th:last-child{{border-right:0}}
tr:last-child td{{border-bottom:0}}
th{{background:var(--n100);font-weight:600;font-size:8.3pt}}
.ctx th{{width:26%}}
.planilha{{font-size:8.3pt;line-height:1.32}}
.planilha th,.planilha td{{padding:1.5mm 2.4mm}}
.planilha thead{{display:table-header-group}}
.planilha tr{{page-break-inside:avoid}}
.planilha .c-item{{width:19%}}
.planilha .c-farol{{width:12%}}
.planilha .h-ideal{{background:var(--gold-100)}}
.planilha td.item{{font-weight:600}}
.planilha td.ideal{{background:#FBF8EC}}
.planilha td.farol{{text-align:center}}
.planilha .dot{{display:block;margin:0.4mm auto 0.8mm;width:3mm;height:3mm}}
.flabel{{font-size:6.6pt;font-weight:600;letter-spacing:.04em;text-transform:uppercase;white-space:nowrap}}
.com-grid{{display:grid;grid-template-columns:1fr 1fr;gap:0 6mm;margin:3mm 0;
  border:1px solid var(--n200);border-radius:var(--radius-card);padding:1mm 4mm;page-break-inside:avoid}}
.com{{display:flex;justify-content:space-between;align-items:center;gap:3mm;padding:1.3mm 0;
  border-bottom:1px solid var(--n100);font-size:8.4pt;font-weight:500}}
.pill{{display:inline-block;font-size:7pt;font-weight:600;letter-spacing:.06em;text-transform:uppercase;
  border:1.5px solid;border-radius:999px;padding:0.8mm 3mm;white-space:nowrap}}
.duo{{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin:3mm 0;page-break-inside:avoid}}
.duo figure{{margin:0;background:#fff;border:1px solid var(--n200);border-radius:var(--radius-md);overflow:hidden}}
.duo img{{width:100%;height:48mm;object-fit:cover;display:block}}
.duo figcaption{{font-size:8pt;color:var(--n600);padding:2mm 3mm}}
.bloco-galeria{{page-break-inside:avoid}}
.ff .ff-c-img{{width:24%}}
.ff td.ff-img{{padding:1.2mm}}
.ff td.ff-img img{{width:100%;height:18mm;object-fit:cover;display:block;border-radius:4px}}
.ff th,.ff td{{padding-top:1.2mm;padding-bottom:1.2mm}}
.ff-nota{{display:block;margin-top:1.2mm;font-size:7.6pt;color:var(--n600)}}
.galeria{{display:grid;grid-template-columns:repeat(4,1fr);gap:2.5mm;margin:2mm 0;page-break-inside:avoid}}
.tile{{border-radius:var(--radius-md);overflow:hidden;border:1px solid var(--n200);border-top:3px solid var(--n300);background:#fff}}
.tile img{{width:100%;height:20mm;object-fit:cover;display:block}}
.tile-cap{{font-size:6.8pt;color:var(--n600);padding:1.4mm 2mm;line-height:1.25;font-weight:400}}
.indice{{display:flex;gap:7mm;align-items:center;border:1px solid var(--n200);border-radius:var(--radius-xl);
  padding:5mm 7mm;margin:2mm 0 4mm;page-break-inside:avoid}}
.indice-num{{flex:0 0 38mm;text-align:center;border-right:1px solid var(--n200);padding-right:6mm}}
.indice-num b{{display:block;font-weight:900;font-size:44pt;letter-spacing:-0.03em;line-height:1}}
.indice-rot,.indice-de{{display:block;font-size:7.4pt;letter-spacing:.16em;text-transform:uppercase;color:var(--n500);font-weight:600}}
.indice-rot{{margin-bottom:2mm}}
.indice-barras{{flex:1}}
.barra{{margin:0 0 3mm}}
.barra-rot{{display:flex;justify-content:space-between;font-size:9pt;font-weight:500;margin-bottom:1mm}}
.barra-trilho{{height:2.4mm;background:var(--n100);border-radius:999px;overflow:hidden}}
.barra-cheia{{height:100%;border-radius:999px}}
.destaques{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:3.5mm;margin:3mm 0 0;page-break-inside:avoid}}
.destaque{{border:1px solid var(--n200);border-top:3px solid var(--gold);border-radius:var(--radius-card);padding:3.5mm 4mm}}
.destaque-num{{font-weight:900;color:var(--gold-600);font-size:10pt}}
.destaque-tit{{font-weight:800;font-size:10pt;margin:1mm 0 1.5mm;letter-spacing:-0.01em}}
.destaque p{{font-size:8.4pt;color:var(--n600);margin:0}}
.cta-grid{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:3mm;margin:5mm 0 4mm}}
.cta-grid div{{border:1px solid var(--ink-700);border-radius:var(--radius-card);padding:3.5mm 4mm}}
.cta-grid b{{display:block;color:var(--gold);font-weight:700;font-size:9.5pt;margin-bottom:1mm}}
.cta-grid span{{font-size:8.2pt;color:#D4D2C8;font-weight:300}}
.cta-linha{{margin:0}}
.trilha{{margin:4mm 0 0;position:relative}}
.etapa{{display:flex;gap:4mm;margin:0 0 3mm;page-break-inside:avoid}}
.etapa-num{{flex:0 0 9mm;height:9mm;border-radius:999px;background:var(--ink);color:var(--gold);
  font-weight:900;font-size:12pt;display:flex;align-items:center;justify-content:center}}
.etapa-corpo{{flex:1;background:#fff;border:1px solid var(--n200);border-radius:var(--radius-card);
  padding:3mm 4.5mm;box-shadow:0 1px 3px rgba(28,28,28,.05)}}
.etapa-periodo{{font-size:7.4pt;letter-spacing:.16em;text-transform:uppercase;color:var(--gold-600);font-weight:600}}
.etapa-obj{{font-weight:800;font-size:11.5pt;letter-spacing:-0.01em;margin:0.6mm 0 1.6mm}}
.etapa-meta{{display:inline-block;background:var(--gold-100);border-radius:999px;padding:0.8mm 3.5mm;
  font-size:8.4pt;font-weight:500;margin-bottom:1.8mm}}
.etapa-meta span{{font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:7pt;margin-right:2mm;color:var(--gold-600)}}
ul.checklist{{list-style:none;padding:0;margin:0}}
ul.checklist li{{font-size:8.8pt;font-weight:300;margin:0 0 1.2mm;display:flex;gap:2.4mm;align-items:flex-start}}
ul.checklist .box{{flex:0 0 2.8mm;height:2.8mm;border:1.2px solid var(--n500);border-radius:1px;margin-top:0.7mm}}
.oferta{{background:linear-gradient(180deg,#2C2C2C 0%,#1C1C1C 100%);color:#F3F2EE;margin:5mm 0 0;
  padding:10mm 12mm;border-radius:var(--radius-xl);page-break-inside:avoid}}
.oferta .eyebrow{{color:var(--gold)}}
.oferta h2{{color:#fff}}
.oferta h2 .gold{{color:var(--gold)}}
.oferta p{{color:#D4D2C8;font-weight:300}}
.oferta strong{{color:#fff;font-weight:600}}
.oferta .foot{{border-top:1px solid var(--ink-700);margin-top:7mm;padding-top:4mm;display:flex;justify-content:space-between;
  font-size:7.6pt;letter-spacing:.16em;text-transform:uppercase;color:var(--n500)}}
</style></head><body>

<div class="cover">
  <div class="eyebrow">33hosts <span class="slash">/</span> Short Stay Solutions</div>
  <div class="stack">
    <span class="l">RAIO-X</span>
    <span class="l">DO <span class="gold">ANÚNCIO</span></span>
    <div class="sub"><b>{html.escape(d['imovel'])}</b><br>Diagnóstico objetivo em formato de farol:
    cada item do anúncio comparado lado a lado, como está hoje e o ideal.</div>
  </div>
  <div class="foot"><span>33hosts.com.br</span><span>Raio-X <span class="slash">/</span> {html.escape(data_rotulo)}</span></div>
</div>
<!--MIOLO-->
<div>
  <div class="eyebrow">O essencial</div>
  <h2>O diagnóstico em uma página.</h2>
  <p class="tese">{html.escape(d['tese'])}</p>
  <div class="placar">
    {card('var(--success)', placar['verde'], 'Muito bom')}
    {card('var(--warning)', placar['amarelo'], 'Razoável')}
    {card('var(--danger)', placar['vermelho'], 'Muito ruim')}
  </div>
  {placar_fora}
  <div class="legenda">
    <p class="micro" style="margin-bottom:1.5mm"><strong>Como ler: um farol de três cores</strong></p>
    <div class="leg-grid">
      <span><span class="dot" style="background:var(--success)"></span><strong>Muito bom:</strong>&nbsp;manter</span>
      <span><span class="dot" style="background:var(--warning)"></span><strong>Razoável:</strong>&nbsp;dá para melhorar</span>
      <span><span class="dot" style="background:var(--danger)"></span><strong>Muito ruim:</strong>&nbsp;corrigir primeiro</span>
    </div>
    <div class="leg-grid" style="margin-top:1.5mm">
      <span><span class="dot vazio" style="border-color:#A3A198"></span><strong>Não verificado:</strong>&nbsp;não aparece para o hóspede; conferir no painel</span>
      <span><span class="dot" style="background:#6F6D65"></span><strong>Decisão da operação:</strong>&nbsp;escolha da casa</span>
    </div>
    <p class="micro" style="margin:2mm 0 0">Os dois sinais em cinza ficam fora da nota. As fotos têm análise própria, mais adiante.</p>
  </div>
  {decisoes_html}
  <div class="eyebrow" style="margin-top:5mm">Contexto</div>
  <table class="ctx">{ctx}</table>
</div>

<div class="sec">
  <div class="eyebrow">A planilha do anúncio</div>
  <h2>Item a item: como o seu está e o ideal.</h2>
  {tabela}
</div>
{_secao_avaliacoes(d.get('avaliacoes'))}

<div class="sec">
  <div class="eyebrow">Fotografia <span class="slash">/</span> análise à parte</div>
  <h2>As fotos decidem o clique.</h2>
  <p>{html.escape(fotos['resumo'])}</p>
  {duo}
  {tabela_fotos}
  <h3>Foto a foto</h3>
  <p class="micro">Qualidade da imagem (luz, ângulo e enquadramento) e legenda de cada foto da amostra.
  Na coluna O ideal, a legenda pronta para colar no anúncio.</p>
  {tabela_foto_a_foto}
</div>
{sug_html}
<div class="sec">
  <div class="eyebrow">Desempenho</div>
  <h2>Onde o anúncio está hoje.</h2>
  <div class="indice">
    <div class="indice-num">
      <span class="indice-rot">Índice Raio-X</span>
      <b style="color:{_cor(indice)}">{indice}</b>
      <span class="indice-de">de 100</span>
    </div>
    <div class="indice-barras">{barras}</div>
  </div>
  <p class="tese">{html.escape(desempenho.get('leitura', ''))}</p>
  <div class="destaques">{destaques}</div>
  {fora_html}

  {cta_html}
</div>

</body></html>"""


def gerar_pdf(html_completo: str, pasta_trabalho: Path, pdf_final: Path) -> Path:
    """Imprime capa (margem zero, full-bleed) e miolo separados e junta no PDF final."""
    i = html_completo.index("<!--MIOLO-->")
    head = html_completo[:i]
    resto = html_completo[i:]

    j = head.index('<div class="cover">')
    estilo, capa = head[:j], head[j:]

    doc_capa = (estilo + "<style>@page{margin:0 !important}.cover{width:210mm;height:297mm;margin:0}</style>"
                + capa + "</body></html>")
    doc_miolo = (estilo + "<style>@page :first{margin:16mm 15mm}</style>" + resto)

    p_capa = pasta_trabalho / "_capa.html"
    p_miolo = pasta_trabalho / "_miolo.html"
    p_capa.write_text(doc_capa, encoding="utf-8")
    p_miolo.write_text(doc_miolo, encoding="utf-8")

    pdf_capa = pasta_trabalho / "_capa.pdf"
    pdf_miolo = pasta_trabalho / "_miolo.pdf"
    for origem, destino in [(p_capa, pdf_capa), (p_miolo, pdf_miolo)]:
        subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu",
                        "--no-pdf-header-footer", f"--print-to-pdf={destino}",
                        f"file://{origem}"], check=True, capture_output=True, timeout=180)

    from pypdf import PdfWriter
    w = PdfWriter()
    w.append(str(pdf_capa), pages=(0, 1))
    w.append(str(pdf_miolo))
    with open(pdf_final, "wb") as f:
        w.write(f)
    return pdf_final
