# Modelo de churn em 60 dias · XGBoost · foco nos Entusiastas Oscilantes

Gerado por `src/base_modelo_churn.py` e `src/modelo_churn.py`. Escores em `saidas/score_churn_oscilantes_20260930.csv`.

## Como o modelo foi montado

- **Pergunta:** qual a chance de um pagante ativo terminar a assinatura nos 60 dias seguintes (`data_fim` em (t, t+60]).
- **Retratos mensais** (pagantes ativos no fim do mês, sem as 60 cortesias). A contagem bate com o enunciado: 14.237 ativos em 31/03 e 14.753 em 30/09.
- **Separação no tempo:** treino com 31/01 a 30/04 (56.195 linhas); ajuste com 31/05 (parada antecipada e limiar); **teste com 31/07 (14.032 linhas, rótulo até 29/09)**. O modelo final é retreinado com 31/01 a 31/07 e aplicado em 30/09, com horizonte até 29/11/2026.
- **Persona:** Entusiasta Oscilante = 1 a 4 treinos no mês do retrato (`uso_mensal`), como no A1. Em 30/09 são 5.391 (bate com o A1).
- **Variáveis (só dados até a data do retrato):** contrato (plano, canal, tempo de casa, dias até a renovação, renovação desligada), pagamentos (recusas, carência), uso de 3 meses e tendência, treinos dos últimos 30 dias (recência, relógio, companhia), suporte, rede social e cadastro.
- **Duas versões:** *com aviso* (usa `renov_desligada`) e *sem aviso* (sem ela, para enxergar o risco antes de a pessoa desligar a renovação na loja).
- **Limiar de corte:** o que maximiza o F1 no retrato de ajuste (31/05), nunca no teste: 0,38 (com aviso) e 0,28 (sem aviso).

## Métricas no teste (retrato 31/07, saídas reais até 29/09)

| Recorte | n | Churn real | AUC | PR-AUC | Precisão | Recall | F1 | Precisão top 10% | Recall top 10% | Lift top 10% |
|---|---|---|---|---|---|---|---|---|---|---|
| Base inteira · com aviso | 14.032 | 10,5% | 0,932 | 0,753 | 77,7% | 59,8% | 0,676 | 66,8% | 63,9% | 6,4x |
| **Oscilantes · com aviso** | 5.220 | 9,8% | 0,920 | 0,709 | 68,1% | 57,8% | 0,625 | 58,8% | 60,3% | 6,0x |
| Oscilantes com renovação em 60d · com aviso | 2.804 | 18,2% | 0,836 | 0,709 | 68,1% | 57,8% | 0,625 | 91,5% | 50,5% | 5,0x |
| Base inteira · sem aviso | 14.032 | 10,5% | 0,917 | 0,636 | 43,4% | 72,8% | 0,544 | 60,5% | 57,9% | 5,8x |
| **Oscilantes · sem aviso** | 5.220 | 9,8% | 0,894 | 0,548 | 34,7% | 71,5% | 0,467 | 51,1% | 52,5% | 5,2x |
| Oscilantes com renovação em 60d · sem aviso | 2.804 | 18,2% | 0,783 | 0,548 | 34,7% | 71,5% | 0,467 | 66,5% | 36,7% | 3,7x |

Referência: a regra simples "renovação desligada = vai sair" nos Oscilantes tem precisão de 29,9%, recall de 47,0% e F1 de 0,366.

## Matriz de confusão · Oscilantes (teste 31/07)

**Com aviso** (limiar 0,38)

| | Previsto: sai | Previsto: fica |
|---|---|---|
| **Saiu de fato** | 294 (acerto) | 215 (escapou) |
| **Ficou de fato** | 138 (alarme falso) | 4.573 (acerto) |

**Sem aviso** (limiar 0,28)

| | Previsto: sai | Previsto: fica |
|---|---|---|
| **Saiu de fato** | 364 (acerto) | 145 (escapou) |
| **Ficou de fato** | 685 (alarme falso) | 4.026 (acerto) |

## 10% de maior risco · decis dos Oscilantes (teste 31/07, versão com aviso)

| Decil | n | Prob. média prevista | Churn real | Saídas reais |
|---|---|---|---|---|
| 1 | 522 | 69,3% | 58,8% | 307 |
| 2 | 522 | 26,4% | 15,1% | 79 |
| 3 | 522 | 18,9% | 10,9% | 57 |
| 4 | 522 | 13,8% | 8,2% | 43 |
| 5 | 522 | 9,2% | 3,3% | 17 |
| 6 | 522 | 1,8% | 1,1% | 6 |
| 7 | 522 | 0,1% | 0,0% | 0 |
| 8 | 522 | 0,1% | 0,0% | 0 |
| 9 | 522 | 0,1% | 0,0% | 0 |
| 10 | 522 | 0,0% | 0,0% | 0 |

O decil 1 concentra 307 das 509 saídas reais (60,3%). Do decil 7 ao 10 não houve nenhuma saída.

## O que mais pesa no risco dos Oscilantes (SHAP, teste 31/07)

| Variável | Com aviso (|SHAP| médio) | Direção |
|---|---|---|
| `renova_em_60d` | 1,951 | aumenta o risco quando o valor sobe |
| `dias_ate_renovacao` | 0,905 | reduz o risco quando o valor sobe |
| `renov_desligada` | 0,624 | aumenta o risco quando o valor sobe |
| `plano_anual` | 0,216 | reduz o risco quando o valor sobe |
| `dias_desde_ult_treino` | 0,191 | aumenta o risco quando o valor sobe |
| `tempo_casa_dias` | 0,169 | reduz o risco quando o valor sobe |
| `posts_30d` | 0,126 | aumenta o risco quando o valor sobe |
| `n_desligou_hist` | 0,089 | aumenta o risco quando o valor sobe |
| `sessoes_app_m1` | 0,086 | aumenta o risco quando o valor sobe |
| `canal_cobranca_web_cartao` | 0,073 | aumenta o risco quando o valor sobe |

## Escore em 30/09/2026 · 5.391 Oscilantes (horizonte até 29/11/2026)

| Faixa | Assinantes | Prob. média | Saídas esperadas | Receita líquida/mês | Receita/mês esperada a perder |
|---|---|---|---|---|---|
| baixo (<10%) | 3.374 | 1,8% | 62 | R$ 83.186 | R$ 2.011 |
| medio (10-30%) | 1.586 | 17,1% | 271 | R$ 55.474 | R$ 9.495 |
| alto (>=30%) | 431 | 71,7% | 309 | R$ 13.302 | R$ 9.014 |

Total: 5.391 assinantes, R$ 151.962/mês de receita líquida (bate com os R$ 152,0 mil do A1), probabilidade média de 11,9% e cerca de 642 saídas esperadas.

## Cuidados de leitura

- **O contrato explica boa parte do AUC.** Quem é anual e não renova nos próximos 60 dias quase não tem como sair na janela, e o modelo aprende isso. Olhando só quem renova em 60 dias, o AUC dos Oscilantes cai para 0,836 (com aviso) e 0,783 (sem aviso): é o poder de separar "quem vai sair" entre quem *pode* sair.
- **As probabilidades estão um pouco altas.** O churn caiu ao longo de 2026 (14,5% em 31/03 e 10,5% em 31/07, na janela de 60 dias). No teste, o decil 1 previu 69% e realizou 59%. Leia as faixas como ordem de prioridade; o número de saídas esperadas (~642) tende a ser um teto.
- **Renovação desligada:** em 30/09 o modelo conta 823 Oscilantes com renovação desligada, contra 819 no A1. A diferença de 4 vem da regra de data e fuso dos eventos.
- **Fora desta versão:** textos (onboarding, posts, tickets), mapas de calor e o efeito da campanha de agosto. `relogio_conectado` e `versao_app` de usuarios.csv ficaram de fora porque são retrato de 01/10 (vazamento de tempo); o uso de relógio vem da origem dos treinos.
- `uso_mensal` e `atividades.parquet` não batem na contagem de treinos de setembro (por exemplo, 7.049 contra 10.538 pessoas com 5 ou mais treinos). A persona segue `uso_mensal`, como no A1. A divergência ainda não foi investigada.
