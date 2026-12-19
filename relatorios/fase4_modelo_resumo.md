# Fase 4 · Modelo de churn: resumo

- **Arquivos:**
  - Código: `notebooks/04_modelo_churn.ipynb` e `src/retratos_churn.py`.
  - Gráficos: `relatorios/figuras/fase4_*.png`.
  - Decisões: `decisoes.md`, seção "Fase 4".
  - Previsão: `saidas/scores_20260930.parquet`, com uma linha por pagante, a probabilidade, o decil, a fila de ação e o segmento.
- **Pergunta do case:** qual a probabilidade de cada um dos 14.753 pagantes de 30/09 sair até 29/11? O modelo é avaliado com separação no tempo e não usa nada depois do corte.

## 1. Como foi feito

| Uso | Retratos | Rótulo: saiu em 60 dias? |
|---|---|---|
| Treino | 31/03, 30/04, 31/05 | saídas até 30/07, no máximo |
| Validação (dados nunca vistos) | 31/07 | saídas de 01/08 a 29/09 |
| Previsão | 30/09 | 01/10 a 29/11 (desconhecido) |

- **Como cada retrato é montado:** usa só dados até a sua data. São as variáveis de uso da Fase 3 (e o segmento), mais o contrato (plano, canal, tempo de casa, dias até a renovação do anual, cupom), os eventos de 90 dias (carência, religou) e o cadastro (motivação, nível, cumprimento).
- **Conferência:** o churn mensal reconstruído bate com o enunciado (abril 8,1%, setembro 5,0%). O retrato de 30/09 tem os mesmos 14.753 pagantes e os mesmos segmentos da Fase 3.
- **Mudança no plano:** os treinos só existem a partir de 01/01/2026, então o primeiro retrato possível é 31/03, não 31/01.

## 2. A descoberta que organiza tudo: três situações

| Situação (no retrato) | % das linhas | % das saídas | Churn em 60 dias |
|---|---:|---:|---:|
| **A** · já desligou a renovação e vence na janela | 5 | 42 | **98%** |
| **B** · renovação ligada e vence na janela | 45 | 58 | **16%** |
| **C** · anual que só renova depois da janela | 50 | 0,4 | **0,1%** |

- **O que as regras explicam:** duas regras do negócio, conhecidas antes do corte, explicam quase metade das saídas e eliminam metade da base. O anual só sai na renovação, e quem desliga a renovação já decidiu.
- **Por que o modelo único engana:** treinado na base inteira, ele chega a AUC 0,93, mas o acerto vem dessas regras. Para o Board, isso seria "prever" quem já avisou.
- **Solução em duas partes:** os grupos A e C recebem a taxa observada; o modelo trabalha **só no grupo B**, onde ainda dá para prevenir.

## 3. O modelo do grupo B

- **Escolha:** regressão logística. Num teste interno sem tocar na validação, o XGBoost empatou na AUC e perdeu em PR-AUC e captura.
- **Validação em 31/07:**

| | Grupo B | Base inteira (regra + modelo) |
|---|---:|---:|
| AUC | 0,68 | 0,93 |
| Captura das saídas contatando os 10% de maior risco | 26% | 64% |
| Captura das saídas contatando os 20% de maior risco | 41% | 78% |

- **Leitura honesta:**
  - O modelo **prioriza**, não "adivinha": contatar os 20% de maior risco do grupo B alcança o dobro das saídas que o acaso alcançaria.
  - O poder é moderado. A decisão de quem ainda não desligou a renovação é difícil de antecipar com estes dados.
  - A AUC ficou estável entre o teste interno (0,67) e a validação (0,68).
- **Nível superestimado:** o modelo previu 16% de churn em 31/07, e o real foi 11%. Há duas causas:
  - o churn caiu ao longo de 2026, depois do pico de abril (reajuste do mensal);
  - **a campanha de 10/08**: no grupo B, o controle saiu 13,0%, e os contatados saíram 7,9% (cupom), 9,9% (desafio) e 10,9% (conteúdo). O teste fica para a Fase 5.
- **Correção do nível:** o modelo final retira os contatados e ajusta o nível ao churn "sem ação" mais recente, que é o grupo B de 31/07 sem contato (13,7%).

### O que pesa no risco (grupo B)

- **Reduz o risco:**
  - **plano anual** (razão de chances 0,64);
  - **tempo de casa** (0,71 por desvio-padrão);
  - o segmento **Regulares do relógio** (0,81 contra Afastando-se);
  - pagar pela **loja** (0,84).
- **Aumenta o risco:**
  - **dias desde o último treino** (1,38), a variável que mais pesa na validação;
  - **carência por cobrança recusada** (1,53);
  - **dias até a renovação do anual** (1,42: mais tempo para decidir dentro da janela);
  - **irregularidade** (1,25);
  - motivação **desempenho** (1,95) e **peso/estética** (1,73), contra bem-estar.
- **A motivação é sinal novo:** quem declarou uma meta concreta (prova, perder peso) sai mais do que quem busca bem-estar. Isso se liga à tese "declarado × real" da Fase 2 e à extração com IA do objetivo 5.

## 4. A previsão para 30/09 → 29/11

**Total: 1.618 saídas esperadas (11,0% da base, ~5,5% ao mês, perto dos 5,0% de setembro).**

| Fila de ação | Pagantes | Prob. média | Saídas esperadas | % loja |
|---|---:|---:|---:|---:|
| **Prevenir:** renovação ligada, vence até 29/11 | 6.928 | 13,3% | 924 | 70 |
| **Recuperar já:** desligou, vence até 29/11 | 702 | 98,0% | 688 | 68 |
| Recuperar antes do aniversário: anual, desligou, vence depois | 1.548 | 0,1% | 1 | 69 |
| Sem ação no horizonte: anual, renovação ligada, vence depois | 5.575 | 0,1% | 5 | 71 |

- **Prevenir:** 88% são mensais.
  - No decil 1 a probabilidade média é 32%; no decil 10, 3,5%.
  - Para a campanha, o ganho está em concentrar o contato nos primeiros decis.
- **Recuperar já:** 76% são anuais que desligaram a renovação, e 68% pagam pela loja.
  - A única janela de ação é antes da expiração, porque a oferta na hora do cancelamento não alcança a loja.
- **Recuperar antes do aniversário:** 1.548 anuais já desligaram, mas só vencem depois de 29/11.
  - Não aparecem no churn de 60 dias, mas são perda quase certa em dez–jan.
  - É uma fila barata para o CRM.

### Ligação com os segmentos da Fase 3

| Segmento | Prob. média | Saídas esperadas | % no grupo B |
|---|---:|---:|---:|
| Afastando-se | 20,9% | 471 | 14 |
| Sem treino na janela | 16,0% | 118 | 12 |
| Recém-chegados em ritmo de subida | 11,1% | 190 | 58 |
| Regulares do app · ar livre | 8,8% | 310 | 53 |
| Regulares do relógio | 8,4% | 317 | 56 |
| Regulares do app · indoor | 7,7% | 213 | 56 |

- **Os Afastando-se têm o maior risco, mas quase todos já estão nas filas de recuperação (A ou C).** Só 14% deles ainda estão em "prevenir".
- **A prevenção é sobretudo com os regulares e os recém-chegados mensais:** muita gente, com risco menor e espalhado. É aí que o modelo, e não o segmento, escolhe quem contatar.

## 5. Limites

- **Nível:** o nível de 13,7% vem de ago–set. Novembro e dezembro podem ser diferentes e não há um ano anterior de treinos para medir a sazonalidade. Para o ROI, convém usar uma faixa (por exemplo 11% a 16% no grupo B).
- **Poder moderado:** a AUC de 0,68 no grupo B. Com ela, a lista é útil para priorizar, mas não para prometer quem sai.
- **Pouco tempo de dados:** só 3 retratos de treino; o primeiro possível é 31/03.
- **Campanha:** os retratos de 30/06 e 31/07 tiveram os contatados retirados, e a validação de 31/07 inclui o efeito dela. O efeito causal é a Fase 5.
- **Fora do modelo:** idade e sexo (decisão do plano), a pesquisa de saída (viés de seleção), o texto do feed e os mapas de calor (ficam para a fase de IA).

## 6. O que a Fase 5 (campanha e uplift) recebe

- A lista pontuada de 30/09, com as filas de ação.
- O efeito preliminar visto no grupo B de 31/07: controle 13,0%; cupom 7,9%, desafio 9,9%, conteúdo 10,9%. Ainda precisa de teste estatístico, de leitura por segmento e por risco, e do custo de cada braço.
- A regra de retorno do case: só conta quem ficou **por causa** do contato. Por isso, a pergunta da Fase 5 é **em quem o contato muda a decisão**, não quem tem mais risco.
