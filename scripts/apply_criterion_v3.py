#!/usr/bin/env python3
"""Aplica o criterio v3 (2026-12-26) direto sobre um CSV de previsoes.

Teste EWC na diferenca por janela, p do par igual ao maior entre sMAPE e MAE, Holm sobre
todos os pares. Compara com o veredito v2 ja gravado, quando informado. A regra mora
em src/onco_timeseries/criterion.py.
"""
from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from onco_timeseries.criterion import ALPHA, CONFIRMADO, vereditos_v3
from onco_timeseries.uncertainty import ewc_teste


def aplicar(df: pd.DataFrame, models: list[str], nu: int) -> list[dict]:
    """Um dicionario por par, na ordem de `models`."""
    n_win, n_hor = int(df.window.max()), int(df.horizon.max())
    sm, ae = {}, {}
    for m in models:
        g = df[df.model == m].sort_values(["window", "horizon"])
        if len(g) != n_win * n_hor:
            raise ValueError(f"Modelo {m} tem {len(g)} previsoes; esperado {n_win}x{n_hor}")
        y, f = (g[c].to_numpy().reshape(n_win, n_hor) for c in ("y_true", "y_pred"))
        ae[m] = np.abs(f - y)
        sm[m] = 200.0 * ae[m] / (np.abs(y) + np.abs(f))
    pares = list(combinations(models, 2))
    s, m_ = (ewc_teste(np.column_stack([(mat[x] - mat[y]).mean(axis=1) for x, y in pares]), nu) for mat in (sm, ae))
    ver, aj = vereditos_v3(s["media"], m_["media"], s["p"], m_["p"])
    return [{
        "par": f"{x}_menos_{y}", "diferenca": round(float(s["media"][i]), 3),
        "ic95": f"[{s['low'][i]:.3f}, {s['high'][i]:.3f}]", "p_smape": float(s["p"][i]),
        "diferenca_mae": round(float(m_["media"][i]), 3),
        "ic95_mae": f"[{m_['low'][i]:.3f}, {m_['high'][i]:.3f}]",
        "p_mae": float(m_["p"][i]), "p_holm": float(aj[i]), "veredito": ver[i],
    } for i, (x, y) in enumerate(pares)]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--predictions-csv", required=True)
    ap.add_argument("--verdict-v2", required=True, help="JSON do v2: da a ordem dos pares e a comparacao")
    ap.add_argument("--report-output", required=True)
    ap.add_argument("--nu", type=int, default=6)
    ap.add_argument("--nu-sensibilidade", type=int, nargs="+", default=[4, 8])
    a = ap.parse_args()
    v2 = json.loads(Path(a.verdict_v2).read_text(encoding="utf-8"))["pares"]
    models = list(dict.fromkeys(m for p in v2 for m in p["par"].split("_menos_")))
    df = pd.read_csv(a.predictions_csv)
    princ, sens = aplicar(df, models, a.nu), {n: aplicar(df, models, n) for n in a.nu_sensibilidade}
    antigo = {p["par"]: p for p in v2}
    if set(antigo) != {p["par"] for p in princ}:
        raise ValueError("pares do v2 e do v3 nao coincidem")
    for i, p in enumerate(princ):
        if abs(p["diferenca"] - antigo[p["par"]]["diferenca"]) > 0.0011:
            raise ValueError(f"diferenca pontual mudou em {p['par']}: previsoes diferentes das do v2")
        p["veredito_v2"] = antigo[p["par"]]["veredito"]
        p["sensibilidade"] = {f"nu_{n}": s[i]["veredito"] for n, s in sens.items()}
    conta = {"v2": sum(p["veredito_v2"] == CONFIRMADO for p in princ),
             "v3": sum(p["veredito"] == CONFIRMADO for p in princ),
             **{f"v3_nu_{n}": sum(p["veredito"] == CONFIRMADO for p in s) for n, s in sens.items()}}
    Path(a.report_output).write_text(json.dumps({
        "criterio": {"versao": 3, "alpha": ALPHA, "teste": "EWC", "nu": a.nu, "correcao": "Holm",
                     "decisao": "registrada em 2026-12-26, antes de rodar, depois dos resultados da v2"},
        "n_janelas": int(df.window.max()), "n_pares": len(princ), "confirmados": conta,
        "pares": princ}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{Path(a.report_output).name}: {conta} de {len(princ)}")
    for p in princ:
        if p["veredito"] != p["veredito_v2"]:
            print(f"  {p['par']}: {p['veredito_v2']} -> {p['veredito']} (p Holm {p['p_holm']:.4f}, IC {p['ic95']})")


if __name__ == "__main__":
    main()
