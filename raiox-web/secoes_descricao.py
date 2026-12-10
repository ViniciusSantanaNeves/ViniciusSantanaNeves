# -*- coding: utf-8 -*-
"""
Separa a descrição de um anúncio do Airbnb nas seções do editor, a partir do
HTML público da página (/rooms/<id>).

A descrição completa vem num único bloco htmlText, com cada seção aberta por
um título em negrito (<b>O espaço</b>). O trecho antes do primeiro título é o
resumo. Seções não preenchidas pelo anfitrião voltam como texto vazio, para
o relatório propor o texto.

Uso: python3 secoes_descricao.py <arquivo.html>
"""
import html as htmllib
import json
import re
import sys

SECOES = [
    "Resumo",
    "O espaço",
    "Acesso do hóspede",
    "Interação com o hóspede",
    "Outras observações",
    "Vizinhança",
    "Como se locomover",
]


def _limpar(t: str) -> str:
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = htmllib.unescape(t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def _blocos_html(raw: str) -> list:
    out = []
    padroes = (r'"longDescriptionHtml":\{[^{}]*?"localizedStringWithTranslationPreference":"((?:[^"\\]|\\.)*)"',
               r'"htmlText":"((?:[^"\\]|\\.)*)"')
    for m in (m for p in padroes for m in re.finditer(p, raw)):
        try:
            out.append(json.loads('"' + m.group(1) + '"'))
        except ValueError:
            continue
    return out


def secoes_descricao(raw: str) -> dict:
    """Devolve {seção: texto} com todas as chaves de SECOES (vazias se ausentes)."""
    resultado = {s: "" for s in SECOES}
    blocos = _blocos_html(raw)
    com_secao = [b for b in blocos if any(f"<b>{s}</b>" in b for s in SECOES[1:])]
    principal = max(com_secao, key=len) if com_secao else None
    if principal is None:
        principal = max(blocos, key=len, default="")
        resultado["Resumo"] = _limpar(principal)
    else:
        partes = re.split(r"<b>(.*?)</b>", principal)
        resultado["Resumo"] = _limpar(partes[0])
        for titulo, corpo in zip(partes[1::2], partes[2::2]):
            titulo = _limpar(titulo)
            if titulo in resultado:
                resultado[titulo] = _limpar(corpo)

    # Vizinhança e Como se locomover ficam fora do bloco principal, na seção de localização
    for titulo, chave in (("Vizinhança", "Vizinhança"), ("Como se locomover", "Como se locomover")):
        if not resultado[chave]:
            m = re.search(r'"title":"' + re.escape(titulo) + r'"[^{}]{0,400}?"htmlText":"((?:[^"\\]|\\.)*)"', raw)
            if m:
                resultado[chave] = _limpar(json.loads('"' + m.group(1) + '"'))
    return resultado


if __name__ == "__main__":
    raw = open(sys.argv[1], encoding="utf-8", errors="ignore").read()
    for k, v in secoes_descricao(raw).items():
        print(f"== {k} ==\n{v or '(vazio)'}\n")
