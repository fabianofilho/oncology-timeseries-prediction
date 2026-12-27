"""O pacote da Cancer Epidemiology tem o mesmo conteudo do da CSP, no formato da revista."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

pytest.importorskip("docx")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_cancer_epidemiology as ce  # noqa: E402
import build_csp_submission as csp  # noqa: E402

V = json.loads((ROOT / "paper" / "verified_numbers.json").read_text(encoding="utf-8"))
AUTORIA = csp.carrega_autoria()


def _corpo(doc, fim: str) -> list[str]:
    ps = [p for p in doc.paragraphs]
    i = next(k for k, p in enumerate(ps) if p.text == "Introduction")
    j = next(k for k, p in enumerate(ps) if p.text == fim)
    return [p.text for p in ps[i:j] if p.text != "Conclusions"]


def test_corpo_igual_ao_da_csp_menos_a_forma_da_citacao():
    novo, _ = ce.build_manuscrito(V, AUTORIA, None)
    antigo, _ = csp.build_texto(V)
    a = [re.sub(r" \[([\d,]+)\]", r"\1", t) for t in _corpo(novo, "Author contributions")]
    assert a == _corpo(antigo, "References")


def test_limites_da_revista():
    _, medidas = ce.build_manuscrito(V, AUTORIA, None)
    assert ce.verifica(V, medidas) == []


def test_tabelas_e_legendas_entram_no_manuscrito():
    doc, _ = ce.build_manuscrito(V, AUTORIA, None)
    ref = csp.build_tabelas(V)
    celulas = lambda d: [[c.text for c in r.cells] for t in d.tables for r in t.rows]  # noqa: E731
    assert celulas(doc) == celulas(ref)
    assert sum(p.text.startswith(("Table 1. Forecast", "Table 2. The 21")) for p in doc.paragraphs) == 2
    assert sum(p.text.startswith(("Figure 1.", "Figure 2.", "Figure 3.")) for p in doc.paragraphs) == 3


def test_email_so_vem_do_arquivo_privado():
    doc, _ = ce.build_manuscrito(V, AUTORIA, None)
    assert not re.search(r"\S+@\S+", "\n".join(p.text for p in doc.paragraphs))
    doc, _ = ce.build_manuscrito(V, AUTORIA, {"autores": [{"email": "a@b.org"}]})
    assert "a@b.org" in "\n".join(p.text for p in doc.paragraphs)


def test_estilo_de_citacao_volta_ao_da_csp():
    ce.build_manuscrito(V, AUTORIA, None)
    assert csp.ESTILO_CITACAO == "sobrescrito"
