# Números do Board Deck e a origem de cada um

Arquivo gerado por `src/board_deck_numeros.py`. Não editar à mão.

## case

| Chave | Número | Valor | Unidade | Origem |
|---|---|---:|---|---|
| `case.cac` | CAC médio em 2026 | 118 | R$ | documentos/enunciado_e_guias/premissas.md: "**CAC médio em 2026:** R$ 118" |
| `case.custo_servir` | Custo de servir por assinante por mês | 4,2 | R$ | documentos/enunciado_e_guias/premissas.md: "R$ 4,20 por assinante por mês" |
| `case.orcamento` | Orçamento de CRM por mês (inclui IA e descontos) | 40.000 | R$ | documentos/enunciado_e_guias/premissas.md: "R$ 40.000 por mês" |
| `case.preco_mensal` | Plano mensal | 39,9 | R$ | documentos/enunciado_e_guias/premissas.md: "R$ 39,90" |
| `case.preco_anual` | Plano anual | 299,9 | R$ | documentos/enunciado_e_guias/premissas.md: "R$ 299,90" |
| `case.liquido_loja` | Mensalidade líquida na loja | 33,92 | R$ | documentos/enunciado_e_guias/premissas.md: "R$ 33,92" |
| `case.teto_whatsapp` | Teto de WhatsApp por mês | 1.500 | mensagens | documentos/enunciado_e_guias/premissas.md: "1.500 mensagens/mês" |
| `case.pesquisa_respostas` | Respostas à pesquisa de saída, junho a setembro | 353 | pessoas | documentos/enunciado_e_guias/premissas.md: "Só 353 responderam à pesquisa de saída" |
| `case.teto_cs` | Teto de atendimentos do CS por mês | 300 | atendimentos | documentos/enunciado_e_guias/premissas.md: "300 atendimentos/mês" |

## base

| Chave | Número | Valor | Unidade | Origem |
|---|---|---:|---|---|
| `base.ativos` | Assinantes pagantes ativos em 30/09/2026 | 14.753 | pessoas | dados/brutos/assinaturas.csv (sem contas @vitaliza.com.br), src/board_deck_numeros.py |
| `base.churn_2025` | Churn mensal médio 2025 | 5,6 | % | dados/brutos/assinaturas.csv (sem contas @vitaliza.com.br), src/board_deck_numeros.py |
| `base.perdas_mes_2025` | Assinaturas perdidas por mês, média 2025 | 630 | pessoas | dados/brutos/assinaturas.csv (sem contas @vitaliza.com.br), src/board_deck_numeros.py |
| `base.churn_2026` | Churn mensal médio 2026 (jan a set) | 6,6 | % | dados/brutos/assinaturas.csv (sem contas @vitaliza.com.br), src/board_deck_numeros.py |
| `base.perdas_mes_2026` | Assinaturas perdidas por mês, média 2026 | 924 | pessoas | dados/brutos/assinaturas.csv (sem contas @vitaliza.com.br), src/board_deck_numeros.py |
| `base.pior_mes` | Pior mês de churn (2026-04) | 8,1 | % | dados/brutos/assinaturas.csv (sem contas @vitaliza.com.br), src/board_deck_numeros.py |
| `base.churn_set` | Churn de setembro de 2026 | 5 | % | dados/brutos/assinaturas.csv (sem contas @vitaliza.com.br), src/board_deck_numeros.py |
| `base.saidas_jun_set` | Assinaturas terminadas de junho a setembro | 3.389 | pessoas | dados/brutos/assinaturas.csv (sem contas @vitaliza.com.br), src/board_deck_numeros.py |
| `base.saidas_loja` | das quais pela loja | 2.271 | pessoas | dados/brutos/assinaturas.csv (sem contas @vitaliza.com.br), src/board_deck_numeros.py |
| `base.saidas_site` | das quais pelo site | 1.118 | pessoas | dados/brutos/assinaturas.csv (sem contas @vitaliza.com.br), src/board_deck_numeros.py |
| `base.pct_loja` | Pagantes ativos cobrados pela loja | 70,2 | % | dados/brutos/assinaturas.csv (sem contas @vitaliza.com.br), src/board_deck_numeros.py |
| `base.pct_anual` | Pagantes ativos no plano anual | 57,5 | % | dados/brutos/assinaturas.csv (sem contas @vitaliza.com.br), src/board_deck_numeros.py |

## modelo

| Chave | Número | Valor | Unidade | Origem |
|---|---|---:|---|---|
| `modelo.saidas_esperadas` | Saídas esperadas em 60 dias (01/10 a 29/11) | 1.618 | pessoas | saidas/scores_20260930.parquet (notebook 04) |
| `modelo.fila_prevenir_renovação_ligada_vence_até_29_11_` | Fila: prevenir (renovação ligada, vence até 29/11) | 6.928 | pessoas | saidas/scores_20260930.parquet, coluna fila (notebook 04) |
| `modelo.fila_sem_ação_no_horizonte_anual_renovação_ligada_vence_depois_` | Fila: sem ação no horizonte (anual, renovação ligada, vence depois) | 5.575 | pessoas | saidas/scores_20260930.parquet, coluna fila (notebook 04) |
| `modelo.fila_recuperar_antes_do_aniversário_anual_desligou_vence_depois_` | Fila: recuperar antes do aniversário (anual, desligou, vence depois) | 1.548 | pessoas | saidas/scores_20260930.parquet, coluna fila (notebook 04) |
| `modelo.fila_recuperar_já_desligou_vence_até_29_11_` | Fila: recuperar já (desligou, vence até 29/11) | 702 | pessoas | saidas/scores_20260930.parquet, coluna fila (notebook 04) |

## fila

| Chave | Número | Valor | Unidade | Origem |
|---|---|---:|---|---|
| `fila.grupo_b` | Grupo B (renovação ligada, vence em 60 dias) | 6.928 | pessoas | saidas/fila_retencao_20260930.parquet (notebook 05) |
| `fila.elegiveis` | Elegíveis do grupo B | 6.517 | pessoas | saidas/fila_retencao_20260930.parquet (notebook 05) |
| `fila.trilha_desafio` | Trilha: desafio | 5.865 | pessoas | saidas/fila_retencao_20260930.parquet (notebook 05) |
| `fila.trilha_sem_mensagem_controle_` | Trilha: sem mensagem (controle) | 652 | pessoas | saidas/fila_retencao_20260930.parquet (notebook 05) |
| `fila.trilha_sem_contato` | Trilha: sem contato | 388 | pessoas | saidas/fila_retencao_20260930.parquet (notebook 05) |
| `fila.trilha_pagamento` | Trilha: pagamento | 23 | pessoas | saidas/fila_retencao_20260930.parquet (notebook 05) |
| `fila.teste_fora` | Teste de alto toque: fora | 6.276 | pessoas | saidas/fila_retencao_20260930.parquet (notebook 05) |
| `fila.teste_controle` | Teste de alto toque: controle | 326 | pessoas | saidas/fila_retencao_20260930.parquet (notebook 05) |
| `fila.teste_cs` | Teste de alto toque: cs | 326 | pessoas | saidas/fila_retencao_20260930.parquet (notebook 05) |

## campanha_b

| Chave | Número | Valor | Unidade | Origem |
|---|---|---:|---|---|
| `campanha_b.controle` | Grupo B: saída no controle | 11,4 | % | dados/processados/campanha_efeito_recortes.parquet (notebook 05) |
| `campanha_b.desafio` | Grupo B: saída com desafio | 7,6 | % | dados/processados/campanha_efeito_recortes.parquet (notebook 05) |
| `campanha_b.reducao` | Grupo B: redução com desafio | 3,8 | pontos | dados/processados/campanha_efeito_recortes.parquet (notebook 05) |
| `campanha_b.ic_inf` | Grupo B: redução, IC 95% inferior | 1,8 | pontos | dados/processados/campanha_efeito_recortes.parquet (notebook 05) |
| `campanha_b.ic_sup` | Grupo B: redução, IC 95% superior | 5,9 | pontos | dados/processados/campanha_efeito_recortes.parquet (notebook 05) |

## roi

| Chave | Número | Valor | Unidade | Origem |
|---|---|---:|---|---|
| `roi.saidas_evitadas_pessimista` | saídas evitadas · pessimista | 112,6 | pessoas | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.saidas_evitadas_realista` | saídas evitadas · realista | 321,1 | pessoas | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.saidas_evitadas_otimista` | saídas evitadas · otimista | 530,3 | pessoas | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.receita_pessimista` | receita preservada R$ · pessimista | 18.380 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.receita_realista` | receita preservada R$ · realista | 53.866,3 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.receita_otimista` | receita preservada R$ · otimista | 89.462,1 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.receita_desafio_pessimista` | do desafio · pessimista | 18.380 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.receita_desafio_realista` | do desafio · realista | 39.751,6 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.receita_desafio_otimista` | do desafio · otimista | 61.232,8 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.receita_cs_pessimista` | do CS · pessimista | 0 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.receita_cs_realista` | do CS · realista | 2.682,9 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.receita_cs_otimista` | do CS · otimista | 5.365,8 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.receita_pausa_pessimista` | da pausa · pessimista | 0 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.receita_pausa_realista` | da pausa · realista | 11.431,7 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.receita_pausa_otimista` | da pausa · otimista | 22.863,5 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_envios_pessimista` | canais R$ · pessimista | 70,9 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_envios_realista` | canais R$ · realista | 70,9 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_envios_otimista` | canais R$ · otimista | 70,9 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_cs_pessimista` | CS R$ · pessimista | 5.868 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_cs_realista` | CS R$ · realista | 5.868 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_cs_otimista` | CS R$ · otimista | 5.868 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_ia_pessimista` | IA R$ · pessimista | 116,1 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_ia_realista` | IA R$ · realista | 116,1 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_ia_otimista` | IA R$ · otimista | 116,1 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_infra_pessimista` | infraestrutura R$ · pessimista | 1.000 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_infra_realista` | infraestrutura R$ · realista | 1.000 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_infra_otimista` | infraestrutura R$ · otimista | 1.000 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_total_pessimista` | custo total R$ · pessimista | 7.055,1 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_total_realista` | custo total R$ · realista | 7.055,1 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_total_otimista` | custo total R$ · otimista | 7.055,1 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.ganho_pessimista` | ganho líquido R$ · pessimista | 11.325 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.ganho_realista` | ganho líquido R$ · realista | 46.811,2 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.ganho_otimista` | ganho líquido R$ · otimista | 82.407,1 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.roi_pessimista` | ROI (vezes) · pessimista | 1,6 | vezes | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.roi_realista` | ROI (vezes) · realista | 6,6 | vezes | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.roi_otimista` | ROI (vezes) · otimista | 11,7 | vezes | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.payback_pessimista` | payback (meses) · pessimista | 2 | meses | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.payback_realista` | payback (meses) · realista | 1 | meses | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.payback_otimista` | payback (meses) · otimista | 1 | meses | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_mes_pessimista` | custo por mês R$ · pessimista | 3.527,5 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_mes_realista` | custo por mês R$ · realista | 3.527,5 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.custo_mes_otimista` | custo por mês R$ · otimista | 3.527,5 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |
| `roi.so_desafio` | Ganho realista só com o efeito medido | 32.697 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 51 |
| `roi.break_even` | Redução mínima do desafio para o plano se pagar | 5,9 | % | notebooks/05_campanha_e_roi.ipynb, saída da célula 51 |
| `roi.ltv_em_risco` | LTV em risco no grupo B elegível | 373.913 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 49 |

## threshold

| Chave | Número | Valor | Unidade | Origem |
|---|---|---:|---|---|
| `threshold.top10_corte` | Probabilidade de corte no top 10% | 21,8 | % | notebooks/05_campanha_e_roi.ipynb, saída da célula 29 |
| `threshold.top10_precisao` | Precisão no top 10% (controle de 31/07) | 27,5 | % | notebooks/05_campanha_e_roi.ipynb, saída da célula 29 |
| `threshold.top10_recall` | Recall no top 10% (controle de 31/07) | 21,6 | % | notebooks/05_campanha_e_roi.ipynb, saída da célula 29 |
| `threshold.top10_pessoas` | Contatados no top 10% em 30/09 | 652 | pessoas | notebooks/05_campanha_e_roi.ipynb, saída da célula 29 |
| `threshold.top20_corte` | Probabilidade de corte no top 20% | 17,6 | % | notebooks/05_campanha_e_roi.ipynb, saída da célula 29 |
| `threshold.top20_precisao` | Precisão no top 20% (controle de 31/07) | 23,2 | % | notebooks/05_campanha_e_roi.ipynb, saída da célula 29 |
| `threshold.top20_recall` | Recall no top 20% (controle de 31/07) | 36,3 | % | notebooks/05_campanha_e_roi.ipynb, saída da célula 29 |
| `threshold.top20_pessoas` | Contatados no top 20% em 30/09 | 1.303 | pessoas | notebooks/05_campanha_e_roi.ipynb, saída da célula 29 |
| `threshold.top30_corte` | Probabilidade de corte no top 30% | 14,8 | % | notebooks/05_campanha_e_roi.ipynb, saída da célula 29 |
| `threshold.top30_precisao` | Precisão no top 30% (controle de 31/07) | 21,3 | % | notebooks/05_campanha_e_roi.ipynb, saída da célula 29 |
| `threshold.top30_recall` | Recall no top 30% (controle de 31/07) | 50 | % | notebooks/05_campanha_e_roi.ipynb, saída da célula 29 |
| `threshold.top30_pessoas` | Contatados no top 30% em 30/09 | 1.955 | pessoas | notebooks/05_campanha_e_roi.ipynb, saída da célula 29 |

## apostas

| Chave | Número | Valor | Unidade | Origem |
|---|---|---:|---|---|
| `apostas.a_alcance` | Caminho A: alcance em 60 dias | 2.455 | pessoas | notebooks/05_campanha_e_roi.ipynb, saída da célula 43 |
| `apostas.a_receita_5` | Caminho A: receita preservada com reversão a mais de 5% | 22.863 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 43 |
| `apostas.a_receita_10` | Caminho A: receita preservada com reversão a mais de 10% | 45.727 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 43 |
| `apostas.a_receita_15` | Caminho A: receita preservada com reversão a mais de 15% | 68.590 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 43 |
| `apostas.b_alcance` | Caminho B: alcance | 6.517 | pessoas | notebooks/05_campanha_e_roi.ipynb, saída da célula 43 |
| `apostas.b_receita` | Caminho B: receita preservada com o efeito medido | 44.168 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 43 |
| `apostas.a_alcance_site` | Caminho A: alcance com tela própria (site) | 584 | pessoas | notebooks/05_campanha_e_roi.ipynb, saída da célula 43 |
| `apostas.ganho_desafio_todos` | Ganho com desafio para todos os elegíveis (6 meses) | 44.103 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 25 |
| `apostas.ganho_cupom_top10` | Ganho com cupom no top 10% e desafio no resto (6 meses) | 24.194 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 25 |

## sensibilidade

| Chave | Número | Valor | Unidade | Origem |
|---|---|---:|---|---|
| `sensibilidade.desafio_ic_inferior` | Ganho com o efeito do desafio no limite inferior do IC | 25.440 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 51 |
| `sensibilidade.desafio_metade` | Ganho com metade do efeito do desafio | 26.935 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 51 |
| `sensibilidade.metade_fila` | Ganho executando metade da fila | 22.906 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 51 |
| `sensibilidade.saida_11` | Ganho com saída do grupo B em 11% | 38.977 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 51 |
| `sensibilidade.saida_16` | Ganho com saída do grupo B em 16% | 53.485 | R$ | notebooks/05_campanha_e_roi.ipynb, saída da célula 51 |

## genai

| Chave | Número | Valor | Unidade | Origem |
|---|---|---:|---|---|
| `genai.ab_padrao` | Teste A/B de texto: braço padrão | 2.606 | pessoas | relatorios/fase6_genai_comunicacao.md (notebook 06) |
| `genai.ab_adaptado` | Teste A/B de texto: braço adaptado | 2.607 | pessoas | relatorios/fase6_genai_comunicacao.md (notebook 06) |
| `genai.pausa_elegiveis` | Pausa: elegíveis na simulação de 30/09 | 195 | pessoas | relatorios/fase6_genai_comunicacao.md (notebook 06) |
| `genai.tokens_finais` | Tokens das rodadas finais (desafio e pausa) | 4.029 | tokens | relatorios/fase6_genai_comunicacao.md (notebook 06) |

## Segmentos (30/09/2026)

Origem: `dados/processados/segmentos_20260930.parquet`, `segmentos_20260731.parquet` (churn real) e `saidas/scores_20260930.parquet`.

| segmento | pagantes | pct_base | pct_anual | pct_loja | tempo_casa_mediano_meses | idade_mediana | canal_aquisicao_principal | canal_aquisicao_pct | motivacao_principal | treinos_mes_mediana | dias_desde_ult_treino_mediana | pct_ar_livre | pct_relogio | churn_real_60d_pct | prob_media_60d_pct | saidas_esperadas_60d | margem_mensal_em_risco |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Regulares do relógio | 3756 | 25.5 | 49 | 71 | 10.1 | 47 | organico | 32 | saude_clinica | 10.3 | 2 | 52 | 78 | 7.6 | 8.4 | 317 | 9470 |
| Regulares do app · ar livre | 3540 | 24.0 | 52 | 71 | 10.0 | 47 | organico | 32 | desempenho | 10.7 | 1 | 80 | 0 | 8.0 | 8.8 | 310 | 9253 |
| Regulares do app · indoor | 2756 | 18.7 | 49 | 70 | 9.8 | 47 | organico | 31 | bem_estar | 9.7 | 2 | 15 | 0 | 6.5 | 7.7 | 213 | 6348 |
| Afastando-se | 2246 | 15.2 | 87 | 69 | 9.0 | 47 | organico | 32 | desempenho | 1.0 | 23 | 66 | 33 | 20.6 | 20.9 | 470 | 9743 |
| Recém-chegados em ritmo de subida | 1718 | 11.6 | 44 | 70 | 0.9 | 46 | organico | 29 | peso_estetica | 4.0 | 1 | 53 | 28 | 9.7 | 11.1 | 190 | 5785 |
| Sem treino na janela | 737 | 5.0 | 100 | 70 | 15.7 | 47 | organico | 30 | desempenho | 0.0 | 92 | - | - | 19.0 | 16.0 | 118 | 2134 |

## Treinos em setembro por pagante: variantes de contagem

A correção do professor cita 2.517 pagantes com 1 a 4 treinos; a Fase 1 registra 2.532. A tabela mostra a origem da diferença: 2.517 corrige o fuso sem remover duplicatas; 2.532 também remove as cópias do mesmo treino gravadas pelo app e pelo relógio, e é o valor adotado pelo grupo.

| Variante | 0 | 1 a 4 | 5 ou mais |
|---|---:|---:|---:|
| bruto, sem ajuste de fuso | 1.696 | 2.519 | 10.538 |
| bruto, com o fuso do Garmin corrigido | 1.698 | 2.517 | 10.538 |
| limpo (fuso + duplicatas), usado pelo grupo | 1.698 | 2.532 | 10.523 |

## Três clientes reais

Origem: `saidas/fila_retencao_20260930.parquet` (linha 1 é a primeira linha do arquivo).

| linha_da_fila | score_60d_pct | segmento | corte | acao | regra_de_escolha |
|---|---|---|---|---|---|
| 5.457 | 47,9 | Regulares do app · ar livre | dentro | desafio por push e e-mail, mais contato do CS (teste) | maior risco no braço com CS |
| 2.441 | 10,4 | Regulares do app · indoor | fora (abaixo do corte) | desafio por push e e-mail | risco mediano entre quem recebe só o desafio |
| 2.185 | 53 | Afastando-se | fora (segmento excluído) | nenhuma mensagem | maior risco entre os que ficam sem contato |
