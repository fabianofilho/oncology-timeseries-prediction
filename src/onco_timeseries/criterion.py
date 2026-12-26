"""Criterio pre-declarado de diferenca confirmada entre dois modelos.

Versao 1 (LAB-118, fixada antes de qualquer numero): IC95% bootstrap da diferenca de
sMAPE exclui zero E Diebold-Mariano com correcao de Harvey, sobre erro absoluto,
abaixo de 0,05 em 3 ou mais dos 6 horizontes.

Versao 2 (LAB-135, registrada na issue em 2026-09-28 antes de ser aplicada): soma a
exigencia de que o IC95% da diferenca de MAE tambem exclua zero, com o mesmo sinal.
O motivo e a dengue: com 52% dos meses abaixo de 1.000 casos, o denominador do sMAPE
e dominado pelos vales e a metrica declara empate onde o MAE ve a maior diferenca da
tabela. Quando as duas metricas discordam, o par e "discordante", que e resultado a
reportar e nunca vitoria nem empate.

Versao 3 (registrada em 2026-12-26, antes de rodar nos dados reais, mas depois de conhecidos
os resultados da v2): teste t para series dependentes (EWC) sobre a diferenca por janela, p do
par igual ao maior entre sMAPE e MAE, e correcao de Holm sobre todos os pares da analise. O
Diebold-Mariano sai da regra e fica so como descricao.

As versoes 1 e 2 continuam calculadas ao lado, para reproduzir os numeros ja publicados.

Ver tests/test_criterion.py.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

ALPHA = 0.05
MIN_HORIZONS = 3

CONFIRMADO = "confirmado"
DISCORDANTE = "discordante"
NAO_CONFIRMADO = "nao_confirmado"


@dataclass(frozen=True)
class Intervalo:
    """Diferenca pontual e IC95% bootstrap de uma metrica, modelo A menos modelo B."""

    diff: float
    low: float
    high: float

    @property
    def exclui_zero(self) -> bool:
        return self.low > 0 or self.high < 0

    @property
    def sinal(self) -> int:
        """Sinal do IC quando ele exclui zero; 0 quando contem zero."""
        if self.high < 0:
            return -1
        if self.low > 0:
            return 1
        return 0


def veredito_v1(smape: Intervalo, n_dm_sig: int) -> bool:
    """Regra da LAB-118: IC do sMAPE exclui zero e DM em >= 3 horizontes."""
    return smape.exclui_zero and n_dm_sig >= MIN_HORIZONS


def veredito_v2(smape: Intervalo, mae: Intervalo, n_dm_sig: int) -> str:
    """Regra da LAB-135, na redacao registrada na issue.

    confirmado: IC de sMAPE e de MAE excluem zero, com o mesmo sinal, e DM passa.
    discordante: so um dos dois IC exclui zero, ou os dois excluem com sinais opostos.
    nao_confirmado: nenhum IC exclui zero, ou os dois excluem no mesmo sentido sem DM.
    """
    a, c = smape.exclui_zero, mae.exclui_zero
    if a != c or (a and c and smape.sinal != mae.sinal):
        return DISCORDANTE
    if a and c and n_dm_sig >= MIN_HORIZONS:
        return CONFIRMADO
    return NAO_CONFIRMADO


def holm(p) -> np.ndarray:
    """p ajustado de Holm, na ordem de entrada."""
    p = np.asarray(p, dtype=float)
    ordem = np.argsort(p, kind="stable")
    passo = p[ordem] * np.arange(len(p), 0, -1)
    ajustado = np.empty_like(p)
    ajustado[ordem] = np.minimum(np.maximum.accumulate(passo), 1.0)
    return ajustado


def vereditos_v3(dif_smape, dif_mae, p_smape, p_mae) -> tuple[list[str], np.ndarray]:
    """Regra v3 sobre a familia inteira de pares; devolve vereditos e p ajustado do par.

    confirmado: Holm do maior p entre as duas metricas abaixo de ALPHA, com mesmo sinal.
    discordante: so uma metrica passaria sozinha no Holm, ou as duas com sinais opostos.
    nao_confirmado: o resto.
    """
    ps, pm = np.asarray(p_smape, dtype=float), np.asarray(p_mae, dtype=float)
    mesmo = np.sign(dif_smape) == np.sign(dif_mae)
    p_par = holm(np.maximum(ps, pm))
    passa_s, passa_m = holm(ps) < ALPHA, holm(pm) < ALPHA
    saida = []
    for i in range(len(ps)):
        if p_par[i] < ALPHA and mesmo[i]:
            saida.append(CONFIRMADO)
        elif passa_s[i] != passa_m[i] or (passa_s[i] and passa_m[i] and not mesmo[i]):
            saida.append(DISCORDANTE)
        else:
            saida.append(NAO_CONFIRMADO)
    return saida, p_par
