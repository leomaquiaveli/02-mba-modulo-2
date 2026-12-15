# Vitaliza · Relatório técnico final · Grupo 04

Data de corte: 30/09/2026. Dados do case, fictícios. Arquivo gerado por `src/board_deck_relatorio.py`; não editar à mão.

## 1. Pergunta e conclusão

Em quem agir, com qual mensagem e quanto isso rende, dentro de R$ 40,0 mil por mês de CRM.

Conclusão proposta pela análise, a confirmar pelo grupo: agir antes do cancelamento com o desafio do app, sem desconto, para 6.517 assinantes elegíveis, e testar em grupos pequenos o contato do CS e a pausa da assinatura. No cenário realista, o plano custa R$ 7,1 mil em dois meses e preserva R$ 53,9 mil.

## 2. Situação

- Pagantes ativos em 30/09: 14.753, 57,5% no anual e 70,2% cobrados pela loja.
- Churn mensal: 5,6% em 2025 e 6,6% de janeiro a setembro de 2026, com 8,1% em abril e 5,0% em setembro.
- Perdas médias em 2026: 924 por mês. CAC: R$ 118.
- Saídas de junho a setembro: 3.389, sendo 2.271 pela loja e 1.118 pelo site.

Origem: [numeros.md](board_deck/numeros.md), calculado de `dados/brutos/assinaturas.csv`.

## 3. Preparação dos dados

Notebook [01](../notebooks/01_preparacao_uso_e_base.ipynb); decisões em [decisoes.md](../decisoes.md).

- O uso vem de `atividades.parquet`, com todas as origens. `uso_mensal` coincide com a origem `app` em 91,5% dos usuário-mês.
- O Garmin grava em UTC e foi convertido para Brasília.
- Removidas 9.426 cópias de treino entre app e relógio e 1.941 cobranças repetidas.
- Treinos de setembro por pagante: 1.698 sem treino, 2.532 com 1 a 4 e 10.523 com 5 ou mais.
- A correção do Artefato 1 cita 2.517 no grupo de 1 a 4 treinos. Esse número corrige o fuso sem remover duplicatas; o grupo remove as duplicatas e adota 2.532.

## 4. Exploração

Notebook [02](../notebooks/02_exploracao_assinantes.ipynb). O churn não entra nesta etapa.

- 51,5% treinam menos da metade dos dias por semana que declararam.
- 69% treinaram nos três meses; 737 pagantes não treinaram de julho a setembro.

## 5. Segmentação

Notebook [03](../notebooks/03_segmentacao_kmeans.ipynb). K-Means sobre oito variáveis de comportamento, com k = 5, mais o grupo sem treino na janela. A silhueta é baixa (0,22–0,24), então os grupos são perfis típicos, com fronteiras difusas. Estabilidade: ARI ≥ 0,99. O churn só é lido depois.

| Segmento | Pagantes | % da base | % anual | Treinos/mês (mediana) | Churn real 60 d | Saídas esperadas 60 d |
|---|---|---|---|---|---|---|
| Regulares do relógio | 3.756 | 25,5 | 49 | 10,3 | 7,6% | 317 |
| Regulares do app · ar livre | 3.540 | 24,0 | 52 | 10,7 | 8,0% | 310 |
| Regulares do app · indoor | 2.756 | 18,7 | 49 | 9,7 | 6,5% | 213 |
| Afastando-se | 2.246 | 15,2 | 87 | 1,0 | 20,6% | 470 |
| Recém-chegados em ritmo de subida | 1.718 | 11,6 | 44 | 4,0 | 9,7% | 190 |
| Sem treino na janela | 737 | 5,0 | 100 | 0,0 | 19,0% | 118 |

## 6. Modelo de churn

Notebook [04](../notebooks/04_modelo_churn.ipynb) e [retratos_churn.py](../src/retratos_churn.py). Separação no tempo: treino nos retratos de março a maio, validação em 31/07, previsão de 30/09 a 29/11.

- Quem desligou a renovação e vence na janela sai em 98% dos casos. Por isso o modelo atua só no grupo B (renovação ligada e vencimento em 60 dias), com regressão logística.
- Validação no grupo B: AUC 0,68. Capturar 20% de maior risco alcança 41% das saídas. O modelo prioriza; não prevê com certeza quem sai.
- Saídas esperadas em 60 dias: 1.618.

## 7. Campanha de 10/08

Notebook [05](../notebooks/05_campanha_e_roi.ipynb), seções 1 a 6. Sorteio em quatro braços; intervalos de 95% e correção de Holm para três comparações; observação de 51 dias.

Base sorteada inteira:

| Desfecho | Braço | Controle | Tratado | Redução (p.p.) | IC 95% | p (Holm) |
|---|---|---|---|---|---|---|
| saiu | Desafio | 9,9% | 8,7% | 1,2 | -0,2 a 2,5 | 0,185 |
| saiu | Cupom | 9,9% | 8,0% | 1,9 | 0,6 a 3,2 | 0,015 |
| saiu | Conteúdo | 9,9% | 9,2% | 0,7 | -0,7 a 2,0 | 0,327 |
| saiu | Qualquer mensagem | 9,9% | 8,6% | 1,2 | 0,2 a 2,4 | - |
| em saída | Desafio | 11,6% | 8,9% | 2,7 | 1,2 a 4,3 | 0,00175 |
| em saída | Cupom | 11,6% | 10,2% | 1,4 | -0,2 a 3,0 | 0,185 |
| em saída | Conteúdo | 11,6% | 11,2% | 0,4 | -1,2 a 2,0 | 0,633 |
| em saída | Qualquer mensagem | 11,6% | 10,1% | 1,5 | 0,2 a 2,8 | - |

Na base inteira, o efeito do desafio sobre a saída não é significativo. A política usa o grupo B (renovação ligada e vencimento em 60 dias), que é o público do contato:

| Grupo B, saída | Controle | Tratado | Redução (p.p.) | IC 95% |
|---|---|---|---|---|
| Desafio | 11,4% | 7,6% | 3,8 | 1,8 a 5,9 |
| Cupom | 11,4% | 6,4% | 5,1 | 3,1 a 7,1 |
| Conteúdo | 11,4% | 8,9% | 2,5 | 0,4 a 4,7 |

Esse recorte é exploratório: não entra na correção de Holm. A semana 8 do plano serve para confirmá-lo.

- Em quem estava sem treino na janela (base inteira, renovação ligada), a mensagem aumentou a saída ou o desligamento da renovação, de 9% para 32% a 36%.
- Em "Afastando-se", o sinal vai na mesma direção, com intervalos que cruzam zero.
- Nenhuma cobrança com desconto aparece no grupo cupom; o custo da oferta foi suposto cheio.

## 8. Política de contato e threshold

- Fila de 30/09: 6.928 no grupo B; 6.517 elegíveis; 5.865 recebem o desafio e 652 ficam sem mensagem, para medir; 388 sem contato e 23 em recuperação de pagamento.
- Alto toque em teste: risco a partir de 21,8% (top 10%), com 326 em CS e 326 em controle. Precisão de 27,5% e recall de 21,6% no controle de 31/07.
- Cupom descartado: no top 10%, o ganho cai de R$ 44,1 mil para R$ 24,2 mil.
- Caminho A (agir no cancelamento): alcance de 2.455 em 60 dias, 584 pelo site. Caminho B (agir antes): 6.517. A empata com B se a reversão subir mais de 10 pontos, hipótese não testada.

## 9. Retorno financeiro

Notebook 05, seção 9, e [planilha com fórmulas](fase5_roi.xlsx). Receita preservada contada em 6 meses.

| Novembro e dezembro | Pessimista | Realista | Otimista |
|---|---|---|---|
| Saídas evitadas | 113 | 321 | 530 |
| Receita preservada | R$ 18,4 mil | R$ 53,9 mil | R$ 89,5 mil |
| Custo total | R$ 7,1 mil | R$ 7,1 mil | R$ 7,1 mil |
| Ganho líquido | R$ 11,3 mil | R$ 46,8 mil | R$ 82,4 mil |
| ROI (ganho ÷ custo) | 1,6 | 6,6 | 11,7 |
| Payback (meses) | 2 | 1 | 1 |

- Custo realista: CS R$ 5,9 mil, infraestrutura R$ 1,0 mil, IA R$ 116 e envios R$ 71.
- Só com o efeito medido (desafio), o ganho é R$ 32,7 mil. O plano se paga com o desafio a partir de 5,9% de redução relativa da saída.
- Sensibilidade: limite inferior do intervalo do desafio, R$ 25,4 mil; metade do efeito, R$ 26,9 mil; metade da fila executada, R$ 22,9 mil; saída do grupo B entre 11% e 16%, R$ 39,0 mil a R$ 53,5 mil.
- Premissas sem medição: efeito do CS e da pausa, preço da IA e infraestrutura.

## 10. Comunicação com IA generativa

Notebook [06](../notebooks/06_genai_briefing_retencao.ipynb) e [relatório da Fase 6](fase6_genai_comunicacao.md).

- Só dados agregados chegam ao modelo, um Qwen2.5 1.5B local. Tarifa de API igual a zero; CPU e revisão ainda sem medição.
- Teste A/B proposto: 2.606 com texto padrão e 2.607 com texto adaptado.
- Pausa: 195 elegíveis na simulação de 30/09, contra a projeção de 2.455 usada no retorno, que inclui fluxo futuro e outro critério. Alinhar antes do lançamento.
- Os textos gerados exigiram revisão editorial. Não houve envio, medição de efeito ou projeção de ganho no ROI.

## 11. Limites e pendências

- O efeito do desafio vem de uma única campanha, de 51 dias, e não observa a renovação do anual.
- O nível de risco vem de agosto e setembro; não há um ano anterior de treinos para medir sazonalidade.
- As pontuações são de 30/09 e precisam ser refeitas antes de cada envio.
- LGPD e disponibilidade da pausa nas lojas: conferir antes do primeiro envio.
- A confirmar pelo grupo: recomendação e threshold, escolha dos três clientes, critério de valor dos segmentos, critério de exclusão da pausa e autoria das decisões no [Anexo A](board_deck/anexo_a_diario_de_decisoes.md).

## 12. Como reproduzir

Python com as bibliotecas de `requirements.txt` e os dados em `dados/brutos/` (fora do Git). Na ordem:

1. Notebooks 01 a 05.
2. `python src/genai_mensagens_retencao.py` e notebook 06.
3. `python src/board_deck_numeros.py`
4. `python src/board_deck_slides.py`
5. `python src/board_deck_render.py`
6. `python src/board_deck_relatorio.py`
