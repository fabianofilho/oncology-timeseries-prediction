#!/usr/bin/env python3
"""Falsos positivos do criterio v2 e do v3 quando os 7 modelos sao iguais (LAB-135).

Erro de cada modelo = parte comum do mes + parte do modelo no mes (as duas AR(1)) + ruido. O
mes de teste e o mesmo em janelas vizinhas, entao ha dependencia por sobreposicao mesmo com
autocorrelacao zero. Todo par confirmado e falso positivo.
"""
from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy import stats

from onco_timeseries.criterion import ALPHA, CONFIRMADO, MIN_HORIZONS, vereditos_v3
from onco_timeseries.uncertainty import ewc_teste, sortear_janelas

N_WIN, N_HOR, N_MOD, NIVEL = 55, 6, 7, 5000.0
PARES = np.array(list(combinations(range(N_MOD), 2)))
MES = np.arange(N_WIN)[:, None] + np.arange(N_HOR)


def ar1(rng, phi: float, n_series: int) -> np.ndarray:
    n = N_WIN + N_HOR - 1
    z = rng.standard_normal((n_series, n))
    x = z.copy()
    for t in range(1, n):
        x[:, t] = phi * x[:, t - 1] + np.sqrt(1 - phi**2) * z[:, t]
    return x


def dm_significativos(d: np.ndarray) -> np.ndarray:
    """Horizontes com DM-Harvey abaixo de ALPHA, por par. `d`: (janela, horizonte, par)."""
    n, conta = N_WIN, np.zeros(d.shape[2], dtype=int)
    for h in range(1, N_HOR + 1):
        c = d[:, h - 1] - d[:, h - 1].mean(axis=0)
        var = (c**2).sum(axis=0) / n + sum(2 * (c[k:] * c[:-k]).sum(axis=0) / n for k in range(1, h))
        with np.errstate(invalid="ignore"):
            t = d[:, h - 1].mean(axis=0) / np.sqrt(var / n) * np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
            conta += np.where(var > 0, 2 * stats.t.sf(np.abs(t), n - 1) < ALPHA, False)
    return conta


def pesos(idx: np.ndarray) -> np.ndarray:
    """Quantas vezes cada janela entra em cada replica, dividido por n."""
    w = np.zeros((len(idx), N_WIN))
    np.add.at(w, (np.arange(len(idx))[:, None], idx), 1.0 / N_WIN)
    return w


def cenario(phi: float, reps: int, b: int, seed: int) -> dict:
    rng = np.random.default_rng([seed, int(phi * 100)])
    ww = pesos(sortear_janelas(N_WIN, b, seed))
    nus = {f"v3_nu_{n}": n for n in (4, 6, 8)}
    nomes = ("v2", *nus)
    algum, total = dict.fromkeys(nomes, 0), dict.fromkeys(nomes, 0)
    for _ in range(reps):
        erro = 100 * (ar1(rng, phi, 1)[:, MES] + ar1(rng, phi, N_MOD)[:, MES]
                      + 0.5 * rng.standard_normal((N_MOD, N_WIN, N_HOR)))
        ae = np.abs(erro)
        sm = 200 * ae / (2 * NIVEL + erro)
        d = {k: (m[PARES[:, 0]] - m[PARES[:, 1]]).transpose(1, 2, 0) for k, m in (("s", sm), ("m", ae))}
        jan = {k: v.mean(axis=1) for k, v in d.items()}
        for nome in nomes:
            if nome == "v2":
                sinal = [np.where((q := np.percentile(x, [2.5, 97.5], axis=0))[0] > 0, 1,
                                  np.where(q[1] < 0, -1, 0)) for x in (ww @ jan["s"], ww @ jan["m"])]
                conf = (sinal[0] != 0) & (sinal[0] == sinal[1]) & (dm_significativos(d["m"]) >= MIN_HORIZONS)
            else:
                s, m = ewc_teste(jan["s"], nus[nome]), ewc_teste(jan["m"], nus[nome])
                ver, _ = vereditos_v3(s["media"], m["media"], s["p"], m["p"])
                conf = np.array([v == CONFIRMADO for v in ver])
            algum[nome] += bool(conf.any())
            total[nome] += int(conf.sum())
    return {"autocorrelacao": phi, "replicas": reps,
            **{n: {"ao_menos_um": algum[n] / reps, "por_par": total[n] / reps / len(PARES)} for n in nomes}}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--reps", type=int, default=2000)
    ap.add_argument("--n-boot", type=int, default=10_000)
    ap.add_argument("--seed", type=int, default=20260818)
    ap.add_argument("--output", default="results/criterio_v3_simulacao.json")
    a = ap.parse_args()
    partes, fis = 2, (0.0, 0.5, 0.8)
    with ProcessPoolExecutor(len(fis) * partes) as ex:
        fut = [(f, ex.submit(cenario, f, a.reps // partes, a.n_boot, a.seed + k)) for f in fis for k in range(partes)]
        res = [(f, x.result()) for f, x in fut]
    saida = []
    for f in fis:
        r = [x for g, x in res if g == f]
        saida.append({"autocorrelacao": f, "replicas": sum(x["replicas"] for x in r), **{
            n: {k: float(np.mean([x[n][k] for x in r])) for k in r[0][n]} for n in r[0] if isinstance(r[0][n], dict)}})
    Path(a.output).write_text(json.dumps({"janelas": N_WIN, "horizontes": N_HOR, "modelos": N_MOD, "B": a.n_boot,
                                          "seed": a.seed, "cenarios": saida}, indent=2) + "\n", encoding="utf-8")
    for s in saida:
        print(s)


if __name__ == "__main__":
    main()
