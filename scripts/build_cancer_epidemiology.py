#!/usr/bin/env python3
"""Monta o pacote de submissao para a Cancer Epidemiology (Elsevier, ISSN 1877-7821).

O corpo, as tabelas, as legendas e o suplemento sao os mesmos de build_csp_submission.py;
aqui muda so o formato. As regras e o que ainda nao foi conferido no guia estao em
paper/revista.md. Nenhum resultado e digitado: tudo vem de paper/verified_numbers.json.

Uso:
    python scripts/build_cancer_epidemiology.py [--out build/cancer_epidemiology]
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import shutil
from pathlib import Path

from docx.oxml.ns import qn
from docx.shared import Pt

import build_csp_submission as base

LIMITE_PALAVRAS = 3000
LIMITE_RESUMO = 300
LIMITE_ILUSTRACOES = {"tables": 6, "figures": 6}
LIMITE_CHAVES = 5
# O guia diz 85 caracteres numa secao e 80 em outra; vale o menor.
LIMITE_HIGHLIGHT = 80
PALAVRAS_CHAVE = ["Neoplasms", "Mortality", "Forecasting", "Information systems", "Brazil"]


def resumo_estruturado(v: dict) -> list[tuple[str, str]]:
    co, ba, rev = v["coorte"], v["benchmark_agregado"], v["criterio_revisado"]
    sa, g = ba["ci_smape"]["sarima"], base.grupos_revisados(v)
    pct = v["extrapolacao"]["_observacoes_acima_do_max_treino"]["pct"]
    n_par = ba["criterio"]["pares_total"]
    return [
        ("Background",
         "Forecasts of cancer mortality inform health service planning, yet forecasting studies rarely "
         "test whether a fitted model outperforms a trivial comparator or whether a difference between "
         "models exceeds its uncertainty. We propose a protocol for such comparisons, with cancer "
         "mortality in São Paulo State, Brazil, as the test case."),
        ("Methods",
         f"We extracted all deaths from malignant neoplasms among state residents from the Mortality "
         f"Information System, {co['anos'][0]}-{co['anos'][1]} ({base.n(co['obitos_por_cancer'])} deaths, "
         f"{co['pontos_serie_completa']} months). Because the pandemic is a structural break, model fitting "
         f"was restricted to the {co['pontos_serie_treino']} months of 2010-2019. Seven forecasting methods, "
         f"two of them trivial, were compared over {ba['n_janelas']} rolling-origin windows with a horizon of "
         f"{ba['horizonte']} months. Differences in symmetric mean absolute percentage error (sMAPE) and mean "
         f"absolute error were tested with a method that accounts for overlapping windows and multiple "
         f"comparisons. It replaced, after the initial results were known, a rule that ignored both."),
        ("Results",
         f"A seasonal autoregressive integrated moving average model had the lowest sMAPE "
         f"({sa['point']:.2f}%, 95% confidence interval {base.ci_str(sa)}). Of {n_par} pairwise comparisons, "
         f"{len(g['confirmados'])} were confirmed, all between the group of models that captures the structure "
         f"of the series and the group that does not. That number ranged from "
         f"{rev['confirmados']['agregado']['v3_nu_4']} to {rev['confirmados']['agregado']['v3_nu_8']} with the "
         f"degrees of freedom of the test. Boosted trees were not shown to beat the trivial comparator, as they "
         f"cannot extrapolate beyond the historical maximum, which {pct}% of test observations exceeded. No "
         f"model was confirmed to outperform the seasonal naive baseline at any of four tumour sites."),
        ("Conclusions",
         "No single model can be declared best. Comparisons of cancer mortality forecasts should include a "
         "trivial baseline and a test that accounts for overlapping windows and multiple comparisons."),
    ]


def highlights(v: dict) -> list[str]:
    g, crit = base.grupos_revisados(v), v["benchmark_agregado"]["criterio"]
    fora = {base.modelos_do_par(x)[0] for x in g["fora"]}
    if fora != {"timesfm", "prophet"}:
        raise ValueError("so o SARIMA deixou de ser confirmado contra o ingenuo: reescrever o highlight")
    sim = base.faixa_sim(v, "v2").replace(" to ", "-").replace("%-", "-")
    return [
        "Seven models of monthly cancer deaths were compared in São Paulo State, Brazil.",
        f"Only {len(g['confirmados'])} of {crit['pares_total']} pairwise differences in forecast error were confirmed.",
        "Only the seasonal ARIMA was confirmed to beat repeating the previous year.",
        "Boosted trees never forecast above the maximum value seen in training.",
        f"A rule that ignored window overlap erred in {sim} of simulations.",
    ]


def n_palavras(doc, inicio: str, fim: str) -> int:
    """Palavras entre dois titulos de secao, sem contar os titulos intermediarios."""
    total, dentro = 0, False
    titulos = {"Introduction", "Methods", "Results", "Discussion", "Conclusions"}
    for p in doc.paragraphs:
        if p.text == inicio:
            dentro = True
        elif p.text == fim:
            break
        if dentro and p.text not in titulos:
            total += len(p.text.split())
    return total


def par(doc, rotulo: str, texto: str):
    p = doc.add_paragraph()
    p.add_run(rotulo).bold = True
    p.add_run(texto)
    return p


def anexa(destino, origem) -> None:
    """Copia o corpo de outro .docx gerado aqui (sem imagens) para o fim do destino."""
    final = destino.element.body.find(qn("w:sectPr"))
    for el in origem.element.body:
        if el.tag != qn("w:sectPr"):
            final.addprevious(copy.deepcopy(el))


def junta_rotulos(doc) -> None:
    """"Table 1" e a legenda sao dois paragrafos no arquivo de tabelas da CSP; aqui viram um."""
    ps = doc.paragraphs
    for p, seguinte in zip(ps, ps[1:]):
        if re.fullmatch(r"Table \d+", p.text):
            p.runs[0].text += ". "
            p.runs[0].font.size = Pt(9)
            for r in list(seguinte.runs):
                p._p.append(r._r)
            seguinte._p.getparent().remove(seguinte._p)


def quebra(doc) -> None:
    doc.add_page_break()


def declaracoes(doc, a: dict) -> None:
    contrib = " ".join(f"{base.nome_completo(x)}: {x['contribuicao'].strip()}" for x in a["autores"])
    for titulo, texto in (
        ("Author contributions", contrib),
        ("Funding", f"{a['financiamento'].strip()} {a['agradecimentos'].strip()}"),
        ("Declaration of competing interest", a["conflitos"]),
        ("Data availability", a["disponibilidade_dados"]),
        ("Declaration of generative AI use", a["uso_ia"]),
    ):
        base.h(doc, titulo, size=12)
        base.body(doc, texto.strip())


def build_manuscrito(v: dict, a: dict, privado: dict | None):
    base.CITADAS.clear()
    anterior, base.ESTILO_CITACAO = base.ESTILO_CITACAO, "colchetes"
    try:
        doc = base.base_doc()
        base.add_line_numbers(doc.sections[0])
        base.add_page_numbers(doc.sections[0])

        r = doc.add_paragraph().add_run(base.TITULO)
        r.bold = True
        r.font.size = Pt(14)
        base.bloco_autores(doc, a)
        i = next(k for k, x in enumerate(a["autores"]) if x.get("correspondente"))
        email = ((privado or {}).get("autores") or [{}] * (i + 1))[i].get("email", "").strip()
        par(doc, "Corresponding author: ",
            f"{base.nome_completo(a['autores'][i])}, {email or base.pend('e-mail in autoria_privado.json')}")
        par(doc, "ORCID: ", "; ".join(f"{base.nome_completo(x)}, {x['orcid']}" for x in a["autores"]))
        contagem = par(doc, "Word counts: ", "")
        quebra(doc)

        base.h(doc, "Abstract")
        resumo = resumo_estruturado(v)
        for rotulo, texto in resumo:
            base.body(doc, texto, lead=f"{rotulo}: ")
        par(doc, "Keywords: ", "; ".join(PALAVRAS_CHAVE))
        quebra(doc)

        base.escreve_corpo(doc, v, conclusoes=True)
        declaracoes(doc, a)
        base.h(doc, "References")
        for k, chave in enumerate(base.CITADAS, start=1):
            doc.add_paragraph(f"[{k}] {base.REFERENCES[chave]}")
    finally:
        base.ESTILO_CITACAO = anterior

    medidas = {
        "abstract": sum(len(f"{r}: {t}".split()) for r, t in resumo),
        "manuscript": n_palavras(doc, "Introduction", "Author contributions"),
        "highlights": sum(len(x.split()) for x in highlights(v)),
    }
    contagem.add_run(f"abstract, {medidas['abstract']}; manuscript, {medidas['manuscript']:,} (excluding "
                     f"references, tables and figures); highlights, {medidas['highlights']}.")
    quebra(doc)
    anexa(doc, base.build_tabelas(v))
    junta_rotulos(doc)
    quebra(doc)
    anexa(doc, base.build_legendas(v))
    return doc, medidas


def build_highlights(v: dict):
    doc = base.base_doc()
    base.h(doc, "Highlights")
    for x in highlights(v):
        doc.add_paragraph(x, style="List Bullet")
    return doc


def build_carta(v: dict, a: dict):
    ba, g = v["benchmark_agregado"], base.grupos_revisados(v)
    doc = base.base_doc(entrelinhas=1.15)
    for texto in (
        "Dear Editors,",
        f"Please consider our manuscript, \"{base.TITULO}\", as an original research article in Cancer "
        f"Epidemiology.",
        f"Forecasts of cancer mortality are often compared without a trivial baseline and without a test of "
        f"whether the difference between models exceeds its uncertainty. Using all "
        f"{base.n(v['coorte']['obitos_por_cancer'])} cancer deaths registered among residents of São Paulo State "
        f"from {v['coorte']['anos'][0]} to {v['coorte']['anos'][1]}, we compared seven forecasting methods under "
        f"one protocol. Of {ba['criterio']['pares_total']} pairwise comparisons, {len(g['confirmados'])} were "
        f"confirmed, and only the seasonal autoregressive model was confirmed to outperform repeating the previous "
        f"year.",
        "We revised the criterion for a confirmed difference after the initial results were known, because the "
        "first one ignored the overlap between test windows and the number of comparisons. The manuscript reports "
        "both criteria and the simulations that motivated the change. Code and aggregated data are public.",
        base.pend("confirm that all authors approved this version and that it is not under consideration elsewhere"),
        "Sincerely,",
        f"{base.nome_completo(next(x for x in a['autores'] if x.get('correspondente')))}, on behalf of all authors",
    ):
        doc.add_paragraph(texto).paragraph_format.space_after = Pt(8)
    return doc


def verifica(v: dict, medidas: dict) -> list[str]:
    erros = []
    if medidas["manuscript"] > LIMITE_PALAVRAS:
        erros.append(f"manuscrito com {medidas['manuscript']} palavras")
    if medidas["abstract"] > LIMITE_RESUMO:
        erros.append(f"resumo com {medidas['abstract']} palavras")
    if len(PALAVRAS_CHAVE) > LIMITE_CHAVES:
        erros.append("palavras-chave demais")
    hs = highlights(v)
    if not 3 <= len(hs) <= 5:
        erros.append(f"{len(hs)} highlights")
    erros += [f"highlight com {len(x)} caracteres: {x}" for x in hs if len(x) > LIMITE_HIGHLIGHT]
    for tipo, prefixo in (("tables", "Table"), ("figures", "Figure")):
        if sum(k.startswith(prefixo) for k in base.ILUSTRACOES) > LIMITE_ILUSTRACOES[tipo]:
            erros.append(f"{tipo} demais")
    return erros


def main() -> None:
    ap = argparse.ArgumentParser(description="Pacote de submissao para a Cancer Epidemiology")
    ap.add_argument("--out", default="build/cancer_epidemiology")
    out = base.ROOT / ap.parse_args().out
    out.mkdir(parents=True, exist_ok=True)

    v = json.loads((base.PAPER / "verified_numbers.json").read_text(encoding="utf-8"))
    a = base.carrega_autoria()
    privado = (json.loads(base.AUTORIA_PRIVADO.read_text(encoding="utf-8"))
               if base.AUTORIA_PRIVADO.exists() else None)
    doc, medidas = build_manuscrito(v, a, privado)
    doc.save(str(out / "manuscript.docx"))
    build_highlights(v).save(str(out / "highlights.docx"))
    build_carta(v, a).save(str(out / "cover_letter.docx"))
    base.build_suplementar(v).save(str(out / "supplementary_material.docx"))
    for nome, origem in base.FIG_SRC.items():
        shutil.copy(base.FIGURES / origem, out / f"{nome.replace(' ', '_')}.png")

    print(f"Pacote em {out}\n{medidas}")
    erros = verifica(v, medidas)
    if erros:
        raise SystemExit("Fora do limite: " + "; ".join(erros))


if __name__ == "__main__":
    main()
