# TODO, OPT (Oncology Prediction Timeseries)

Previsão de mortalidade mensal por neoplasia maligna (SIM/DataSUS, SP) com 7 modelos. Submetido aos Cadernos de Saúde Pública (CSP 2707/26), repositório público com DOI no Zenodo. Estado fino tirado do PROGRESS.md em 2026-12-15. Detalhe e histórico em PROGRESS.md.

---

## STATUS ATUAL DO ROADMAP

### Concluido e deployado
- [x] **Submissão à CSP e repositório público** (24/10/2026, tag `csp-submissao-v1` no commit `c944bd3`).
- [x] **DOI no Zenodo** (24/10/2026, release `csp-submissao-v1`, DOI 10.5281/zenodo.23621140).
- [x] **Três ajustes do Victor no texto da CSP** (12/12/2026, PR #7, commit `fd9175e`).

### EM PROGRESSO (parado aqui, para retomar)
- [ ] **Revisão da CSP.** Na primeira revisão, rodar `make paper` de novo para o texto citar o commit público e pôr o DOI do Zenodo no texto e na carta de resposta (PROGRESS.md, seção EM PROGRESSO). Resultados da simulação LAB-237 (piloto de 20 réplicas e extensão para 50) ainda não lidos (PROGRESS.md, 2026-10-24).
  - **Como retomar:** `cd ~/Projetos/lab/oncology-timeseries-prediction && git log --oneline -5 && sed -n 245,300p PROGRESS.md`. Lembrete do PROGRESS.md: `make paper` não roda numa máquina nova sem antes `make extract-sim`.

### PROXIMOS PASSOS NA ORDEM
- [ ] **Confirmar as 4 figuras no Drive** (as 3 do artigo e a da Comunicação Breve), item 0 dos próximos passos do PROGRESS.md. Não foi conferido se já foi feito (a conferir).
- [ ] **Ler os resultados da simulação LAB-237**: `results/simulacao/` e o log da fila de 50 réplicas citado no PROGRESS.md (2026-10-24).
- [ ] **Comunicação Breve sobre pulmão por sexo (LAB-182)**: depois do artigo principal; regerar com `python scripts/build_sexo_cb.py` (PROGRESS.md, "Fora do manuscrito atual, sem prazo").

---

## INFRA
- Repositório público `fabianofilho/oncology-timeseries-prediction`; o repositório antigo com o histórico completo virou `-historico`, privado.
- Comandos do Makefile: `make extract-sim`, `make validate`, `make benchmark`, `make uncertainty`, `make sites`, `make domains`, `make paper`, `make sex`, `make test`.
- No macOS, rodar o benchmark com `--processo-por-modelo` quando TimesFM e XGBoost estiverem juntos (PROGRESS.md, INFRA).
- Pacote de trabalho no Google Drive: Meu Drive, Labs, Oncology Time Series.

## HISTORICO
- 2026-12-15: TODO.md criado a partir do PROGRESS.md. Os itens 1 (5 `[PENDING]` de autoria) e 3 (submissão) dos "PRÓXIMOS PASSOS NA ORDEM" do PROGRESS.md ficaram obsoletos: a autoria foi fechada em 23/10 e a submissão saiu em 24/10. O item 2 (revisões humanas antes de submeter) também ficou para trás. O texto original segue no PROGRESS.md.
- Linha 356 do PROGRESS.md ("branch, PR e merge squash na hora"): descreve o fluxo real e é tema do Lote G da auditoria; não foi alterada aqui.
