# Revista: Cancer Epidemiology (Elsevier, ISSN 1877-7821)

- Tipo de artigo: original research
- Segunda opção: RESS
- Correspondente: Fabiano Novaes Barcellos Filho
- Gerador: `scripts/build_cancer_epidemiology.py`, saída em `build/cancer_epidemiology/` (fora do git)

**Como foi conferido:** em 31/12/2026, com o guia de autores lido por inteiro (20 páginas, salvo em PDF pelo
Fabiano; o PDF não entra no repositório, por ser material da editora). Em 26/12/2026 só havia trechos
devolvidos por um buscador. As contagens da coluna "Situação" vêm de `python3 scripts/build_cancer_epidemiology.py`,
rodado em 31/12/2026: resumo 274, texto 2.988, destaques com no máximo 79 caracteres.

| Exigência | Valor no guia | Situação |
|---|---|---|
| Palavras no texto | Original Research: até 3.000. Na contagem da página de título, o "manuscrito total" exclui referências, tabelas e figuras. Acima de 3.000, explicar na carta de apresentação | 2.988, da Introduction às Conclusions. Risco abaixo |
| Abstract | estruturado, até 300 palavras ("250-300 palavras ou menos"). O guia não dá os títulos das seções | 274 |
| Palavras-chave | de 1 a 5, em inglês, sem expressão com "and" ou "of" | 5 |
| Highlights | obrigatórios, de 3 a 5 itens, arquivo editável à parte com "highlights" no nome. O guia diz 85 caracteres na seção dos destaques e 80 na da contagem de palavras; vale o menor | 5 itens, o maior com 79 caracteres |
| Tabelas e figuras | até 6 e 6 | 2 e 3 |
| Página de título | título, autores, afiliações com endereço e país, e-mail do correspondente (publicado no artigo) e contagem de palavras do resumo, do texto e dos destaques | feita, com o e-mail do correspondente ainda pendente |
| Seções | Abstract, Keywords, Introduction, Materials and Methods, Results, Conclusions, Artwork e Tables com legenda | feitas |
| Revisão por pares | "single anonymized"; pela definição usual, os revisores ficam anônimos para os autores (o guia não detalha) | não precisa separar a página de título nem o link do repositório |
| Referências | números entre colchetes, na ordem de aparição; revistas abreviadas pela LTWA; DOI quando houver; sem limite de referências para Original Research | 33 citações numéricas entre colchetes; formato: ver abaixo |
| Contribuição dos autores | obrigatória, com os papéis do CRediT, preenchida pelo correspondente | texto livre, sem os papéis do CRediT |
| Conflito de interesses | declaração; sem conflito, a opção "I have nothing to declare" no sistema | feita |
| Financiamento | frase-padrão: "This work was supported by ..."; sem verba, a frase do guia | feita |
| Dados | opção B: encorajado depositar em repositório e dar o link na submissão; se não der, declarar o motivo | link do repositório no texto |
| Uso de IA | declaração obrigatória em seção nova, antes das referências, com o título do guia e o texto-modelo | feita, com título diferente do modelo |
| Figuras | cada imagem em arquivo separado (Figure_1, Figure_2), citada no texto, com legenda de título curto e descrição | 3 arquivos PNG gerados |
| Política de tabaco | a revista não aceita trabalho apoiado, direta ou indiretamente, pela indústria do tabaco | não se aplica |
| Custo | o guia só remete à página de acesso aberto e não traz o valor da taxa | não verificado, ver abaixo |

## O que o guia pede e o pacote ainda não cumpre

1. **Contribuições em texto livre.** O guia exige os papéis do CRediT. O pacote traz uma frase por autor, sem os nomes dos papéis (Conceptualization, Methodology, Software, Formal analysis, Writing original draft, Supervision e os demais). Reescrever com os papéis, com a confirmação de cada autor.
2. **Título da declaração de IA.** O modelo do guia é "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process". O pacote usa "Declaration of generative AI use". O guia também oferece um texto-modelo ("During the preparation of this work the author(s) used [tool] to [reason] ... take(s) full responsibility") e diz que a declaração não cobre revisão de gramática, ortografia e referências.
3. **Formato das referências.** O exemplo do guia é em estilo Elsevier, com iniciais antes do sobrenome e o ano depois do título da revista, por exemplo `J. van der Geer, T. Handgraaf, R.A. Lupton, The art of writing a scientific article, J. Sci. Commun. 163 (2020) 51-59`. O pacote usa o formato Vancouver. O guia manda seguir o exemplo quando não há modelo de gerenciador de referências (há modelo CSL, por exemplo no Mendeley). Só o formato muda, não a numeração.
4. **E-mail do correspondente.** Continua como pendência no pacote e é publicado com o artigo.

## Risco na contagem de palavras

O guia pede na página de título a contagem do resumo e a do "manuscrito total (excluindo referências, tabelas e figuras)", e põe o resumo em item separado. Pelo que li, o limite de 3.000 vale para o texto da Introduction à Conclusions, e o pacote tem 2.988. Se a revista contar também o resumo (274), a declaração de IA, as contribuições e as demais declarações, o total passa de 3.000. O guia permite passar do limite desde que a carta de apresentação explique o motivo. Decisão de quem submete: deixar a carta com uma frase de justificativa como salvaguarda, ou cortar o texto. Nenhum corte foi feito.

## Ainda não verificado

- Títulos exatos das seções do abstract estruturado: o guia não os dá (o pacote usa Background, Methods, Results, Conclusions).
- Valor da taxa de acesso aberto e cobertura pelo acordo da CAPES: o guia não traz. Conferir em https://www.elsevier.com/open-access/agreements/capes, e o Fabiano decide (exige e-mail institucional do autor correspondente).
- Se a contagem de 3.000 palavras inclui o resumo e as declarações (ver risco acima).

## Fontes

1. https://www.sciencedirect.com/journal/cancer-epidemiology/publish/guide-for-authors
2. https://www.elsevier.com/journals/cancer-epidemiology/1877-7821/guide-for-authors
