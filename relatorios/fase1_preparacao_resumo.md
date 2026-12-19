# Fase 1 · Preparação: resumo

Código: `notebooks/01_preparacao_uso_e_base.ipynb`. Decisões: `decisoes.md`, seção "Fase 1". Tabelas: `dados/processados/` (fora do Git).

## O que a fase resolve

A correção do A1 (itens 2.1 e 3.1) apontou que a segmentação usou `uso_mensal.csv`, que ignora os treinos de relógio. Esta fase reconta o uso com todas as origens, limpa o que distorcia as contagens e entrega a base pagante pronta para a exploração (Fase 2) e o K-Means (Fase 3).

## Resultados

| Verificação | Resultado |
|---|---|
| Base pagante em 30/09/2026 | **14.753**, 57,5% anual; App Store 36,6%, Google Play 33,6%, cartão 20,3%, Pix 9,5% (bate com o enunciado) |
| `uso_mensal` conta só o app? | **Sim.** Coincide com a origem `app` em 91,5% dos usuário-mês |
| Treinos dos pagantes em set/2026 | `uso_mensal` 97.928 · só app 99.257 · todas as origens 140.421 (bruto) e **139.393 (limpo)** |
| Garmin grava em UTC? | **Sim.** Depois de −3h, a curva horária coincide com a do app; os 34 treinos "de 01/10" eram de 30/09 |
| Treinos duplicados app × relógio | **9.426** cópias do app removidas |
| Cobranças duplicadas | **1.941** registros repetidos removidos |

## O que muda na segmentação do A1

| Treinos em set/2026 | `uso_mensal` (A1) | Todas as origens (limpo) |
|---|---:|---:|
| 0 | 2.313 | 1.698 |
| 1 a 4 ("Oscilantes") | **5.391** | **2.532** |
| 5 ou mais | 7.049 | 10.523 |

Dos 5.391 Oscilantes do A1, **3.474 (64%)** treinaram 5 vezes ou mais; dos 2.313 Inertes, 615 treinaram. A conclusão da correção se confirma com o código do grupo.

## Pronto para a Fase 2

`pagantes_20260930.parquet`: 14.753 linhas, com plano, canal, tempo de casa, cadastro e 13 variáveis de uso em jul–set (treinos, dias ativos, minutos, meses ativos, regularidade, tendência, % ao ar livre, % com relógio, % com companhia, dias desde o último treino, sessões no app). 737 pagantes não treinaram na janela. As variáveis de uso são assimétricas (minutos 1,7; dias desde o último treino 2,7) e vão precisar de transformação antes do K-Means.

## Em aberto

- ~1.270 pares de treinos de tipos diferentes no mesmo minuto e na mesma origem: mantidos.
- `uso_mensal.atividades_ar_livre` não bate com os tipos ao ar livre do app; não é usada.
- O reajuste de 01/03/2026 valeu para todos os mensais de uma vez: só 16 cobranças de R$ 34,90 depois dessa data. Entra na Fase 2 como hipótese da subida do churn.
