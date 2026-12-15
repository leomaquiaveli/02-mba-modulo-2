# Vitaliza · Churn de assinantes · Grupo 04

MBA em IA e Dados para Negócios (Inteli), Módulo 2: Inteligência de Mercado e Modelagem Preditiva para Crescimento.

A Vitaliza é um app de assinatura para quem treina. O churn mensal subiu de 5,6% (2025) para 6,6% (jan–set/2026).
O grupo responde três perguntas: **quem sai, por quê e em quem vale a pena agir**, dentro de um orçamento de CRM de R$ 40 mil/mês.

**Para ler o resultado:** [Board Deck](relatorios/board_deck/deck.html) ([PowerPoint](relatorios/board_deck/deck.pptx)) e [relatório técnico final](relatorios/RELATORIO_TECNICO_FINAL.md).

- **Base:** 14.753 pagantes em 30/09/2026 (data de corte).
- **Horizonte de previsão:** 60 dias, até 29/11/2026.
- **Entrega final:** Board Deck e relatório técnico, 18/12/2026.

## Onde está cada coisa

| Pasta ou arquivo | O que tem |
|---|---|
| [`notebooks/`](notebooks/) | A análise completa, em ordem (ver abaixo). Cada número dos relatórios sai daqui. |
| [`src/`](src/) | Funções usadas pelos notebooks (`retratos_churn.py`) e scripts de auditoria da base. |
| [`relatorios/`](relatorios/) | Um resumo por fase (`faseN_*.md`) e as figuras (`figuras/`). |
| [`decisoes.md`](decisoes.md) | Toda decisão de limpeza e de método: motivo, critério e linhas afetadas. |
| [`saidas/`](saidas/) | Resultados agregados. Arquivos com uma linha por usuário ficam fora do Git. |
| [`artefatos_negocios/`](artefatos_negocios/) | Entregas oficiais da trilha de negócios (A1 entregue; A2 em construção). |
| [`artefatos_tecnologia/`](artefatos_tecnologia/) | Relatório técnico final (A2, em construção). |
| [`documentos/enunciado_e_guias/`](documentos/enunciado_e_guias/) | Enunciado, dicionário de dados, premissas de negócio e guia do Board Deck. |
| [`membros/`](membros/) | Rascunhos de cada integrante, fora das entregas. |
| [`AGENTS.md`](AGENTS.md) | Regras do projeto para pessoas e agentes de código (dados, corte, comandos). |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Como contribuir: branches, commits e pull request. |

## A análise, fase por fase

| Fase | Notebook | Resumo | Status |
|---|---|---|---|
| 1 · Preparação dos dados | [`01_preparacao_uso_e_base`](notebooks/01_preparacao_uso_e_base.ipynb) | [fase 1](relatorios/fase1_preparacao_resumo.md) | pronta |
| 2 · Exploração dos assinantes | [`02_exploracao_assinantes`](notebooks/02_exploracao_assinantes.ipynb) | [fase 2](relatorios/fase2_exploracao_resumo.md) | pronta |
| 3 · Segmentação (K-Means) | [`03_segmentacao_kmeans`](notebooks/03_segmentacao_kmeans.ipynb) | [fase 3](relatorios/fase3_segmentos_resumo.md) | pronta |
| 4 · Modelo de churn (60 dias) | [`04_modelo_churn`](notebooks/04_modelo_churn.ipynb) | [fase 4](relatorios/fase4_modelo_resumo.md) | pronta |
| 5 · Campanha, threshold e ROI | [`05_campanha_e_roi`](notebooks/05_campanha_e_roi.ipynb) | [fase 5](relatorios/fase5_roi_resumo.md) | pronta (issue #3) |
| 6 · IA generativa (briefing e mensagens) | [`06_genai_briefing_retencao`](notebooks/06_genai_briefing_retencao.ipynb) | [fase 6](relatorios/fase6_genai_comunicacao.md) | pronta (issue #4) |
| 7 · Board Deck e relatório técnico | `src/board_deck_*.py` | [relatório final](relatorios/RELATORIO_TECNICO_FINAL.md) | em revisão do grupo (issue #5) |

O que cada fase concluiu, em uma linha:

1. **Preparação:** `uso_mensal.csv` só conta treinos do app; o uso passou a vir de `atividades.parquet` com todas as origens, sem duplicatas (relógio + app) e com o fuso do Garmin corrigido.
2. **Exploração:** 51,5% dos pagantes treinam menos da metade do que declararam no cadastro.
3. **Segmentação:** 5 grupos de comportamento + "sem treino na janela", estáveis entre execuções. O churn só entra depois, para ler o risco de cada grupo.
4. **Modelo de churn:** duas regras do negócio explicam 42% das saídas (renovação desligada com vencimento na janela; anual longe da renovação). Uma regressão logística ordena o risco de quem ainda pode ser prevenido (AUC 0,68 na validação de 31/07). Previsão: 1.618 saídas até 29/11.
5. **Campanha e ROI:** no grupo B, o desafio baixou a saída de 11,4% (controle) para 7,6% e o cupom, para 6,4%, mas somado ao desafio não se paga. Plano: desafio para o grupo B elegível (com 10% sem mensagem para medir) e testes de CS e de pausa. ROI de nov–dez: R$ 53,9 mil preservados com R$ 7,1 mil de custo no cenário realista; só com o efeito medido, ganho de R$ 32,7 mil. Quem está sem treino na janela desligou mais a renovação ao receber mensagem, e fica fora.

## Como rodar

1. **Base bruta:** coloque os arquivos do data room em `dados/brutos/`. A pasta `dados/` fica fora do Git: o repositório é público e os dados do case não podem ser publicados.
2. **Ambiente:** crie o ambiente Python 3.13 e instale `requirements.txt`. Os comandos para Windows, macOS e Linux estão em [`AGENTS.md`](AGENTS.md#comandos).
3. **Kernel:** registre o kernel `vitaliza` uma vez (comando no `AGENTS.md`).
4. **Notebooks:** rode na ordem 01 → 06. Depois, `src/board_deck_numeros.py`, `board_deck_slides.py`, `board_deck_render.py` e `board_deck_relatorio.py`, nessa ordem, refazem o deck e o relatório. Cada um grava em `dados/processados/` o que o próximo lê. O 04 também usa `saidas/kmeans_fase3.joblib`, gerado pelo 03.

## Regras que valem para todo o trabalho

- Nenhuma análise usa informação posterior a 30/09/2026.
- Nenhum número entra num relatório ou no deck sem o notebook que o gera.
- Toda decisão de limpeza ou de método vai para `decisoes.md`.
- Dados brutos, arquivos por usuário, chaves e `.env` nunca entram no Git.
- Cada pull request passa pela revisão de outro integrante antes de entrar na `develop`.
