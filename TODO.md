# TODO, OPT (Oncology Prediction Timeseries)

Previsão de mortalidade mensal por neoplasia maligna (SIM/DataSUS, SP) com 7 modelos. Processo nos Cadernos de Saúde Pública (CSP 2707/26) encerrado sem aceite em 19/11/2026; em escolha de nova revista. Repositório público com DOI no Zenodo. Atualizado em 2026-12-22. Detalhe e histórico em PROGRESS.md.

---

## STATUS ATUAL DO ROADMAP

### Concluido e deployado
- [x] **Submissão à CSP e repositório público** (24/10/2026, tag `csp-submissao-v1` no commit `c944bd3`).
- [x] **DOI no Zenodo** (24/10/2026, release `csp-submissao-v1`, DOI 10.5281/zenodo.23621140).
- [x] **Três ajustes do Victor no texto da CSP** (12/12/2026, PR #7, commit `fd9175e`).
- [x] **Registro do Zenodo corrigido** (21/12/2026): título do trabalho, três autores com ORCID e licença MIT, mesmo DOI. Nome do Fabiano alinhado no `.zenodo.json` e no `paper/autoria.json` (PR #9, commit `5fc5b1f`).
- [x] **Leitura da simulação LAB-237** (22/12/2026): 14 níveis completos, sem falha de modelo. Resultado e limites no comentário de 22/12 da issue.

### EM PROGRESSO (parado aqui, para retomar)
- [x] **Revisão de coautor aplicada ao texto** (26/12/2026).
- [x] **Regras da nova revista em `paper/revista.md`** (26/12/2026). Conferidas só por trechos do guia; a lista do que falta conferir está no arquivo.
  - **Como retomar:** na raiz do repositório, `git log --oneline -5 && sed -n 248,295p PROGRESS.md`. Lembrete do PROGRESS.md: `make paper` não roda numa máquina nova sem antes `make extract-sim`.

### PROXIMOS PASSOS NA ORDEM
- [ ] **Rever a análise estatística antes de submeter de novo.** Declarar o critério antes de rodar, como nas análises anteriores. Os pontos a rever ficam no painel privado dos papers.
- [x] **Pacote no formato da Cancer Epidemiology** (26/12/2026): `scripts/build_cancer_epidemiology.py`, com o mesmo corpo de texto do pacote anterior.
- [ ] **Antes de submeter:** abrir o guia no navegador e fechar a lista "Não verificado no guia" de `paper/revista.md`, ter a aprovação de todos os autores a esta versão, tirar o [PENDING] da carta e rodar `make paper` para citar o commit público final.
- [ ] **Confirmar as 4 figuras no Drive** (as 3 do artigo e a da Comunicação Breve), item 0 dos próximos passos do PROGRESS.md. Não foi conferido se já foi feito (a conferir).
- [ ] **Decidir o artigo da simulação (LAB-237)**: rever o critério de comparação, repetir o protocolo em cardiovascular e dengue e combinar com os coautores antes de escrever.
- [ ] **Comunicação Breve sobre pulmão por sexo (LAB-182)**: depois do artigo principal; regerar com `python scripts/build_sexo_cb.py` (PROGRESS.md, "Fora do manuscrito atual, sem prazo").

---

## INFRA
- Repositório público `fabianofilho/oncology-timeseries-prediction`; o repositório antigo com o histórico completo virou `-historico`, privado.
- Comandos do Makefile: `make extract-sim`, `make validate`, `make benchmark`, `make uncertainty`, `make sites`, `make domains`, `make paper`, `make sex`, `make test`.
- No macOS, rodar o benchmark com `--processo-por-modelo` quando TimesFM e XGBoost estiverem juntos (PROGRESS.md, INFRA).
- Pacote de trabalho no Google Drive: Meu Drive, Labs, Oncology Time Series.

## HISTORICO
- 2026-12-22: o item "Revisão da CSP" (rodar `make paper` e pôr o DOI na carta de resposta) saiu de EM PROGRESSO porque o processo foi encerrado em 19/11/2026. O que ainda vale dele passou para "Adaptar o pacote à nova revista".
- 2026-12-15: TODO.md criado a partir do PROGRESS.md. Os itens 1 (5 `[PENDING]` de autoria) e 3 (submissão) dos "PRÓXIMOS PASSOS NA ORDEM" do PROGRESS.md ficaram obsoletos: a autoria foi fechada em 23/10 e a submissão saiu em 24/10. O item 2 (revisões humanas antes de submeter) também ficou para trás. O texto original segue no PROGRESS.md.
- Linha 356 do PROGRESS.md ("branch, PR e merge squash na hora"): descreve o fluxo real e é tema do Lote G da auditoria; não foi alterada aqui.
