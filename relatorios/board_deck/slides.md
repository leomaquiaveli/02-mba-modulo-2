# Prévia do texto dos slides

Gerado por `src/board_deck_slides.py`. Não editar à mão.

## Slide 1 · O que está acontecendo e por que agir agora?

**Perdemos 924 assinantes por mês e 67% saem pela loja, sem passar por uma tela da Vitaliza**

- **6,6%**: churn mensal de jan. a set./2026 (5,6% em 2025)
- **924**: assinaturas perdidas por mês em 2026
- **R$ 118**: CAC para repor cada uma (R$ 109 mil por mês)

**Por que agir agora**

- O churn subiu em 2026, com pico de 8,1% em abril (setembro: 5,0%), e nenhuma causa foi testada.
- 2.271 das 3.389 saídas de jun. a set. foram pela loja: a Vitaliza recebe avisos sem motivo e não vê a tela de cancelamento.
- Só 353 responderam à pesquisa de saída, uma minoria que se escolheu sozinha.
- O Strava já vende personalização (análises por treino, em 2024) e anunciou a compra do Runna, de planos de corrida (2025).

**A pergunta deste deck.** Em quem agir, com qual mensagem e quanto isso rende, dentro de R$ 40 mil por mês de CRM?

_Churn mensal = perdas no mês ÷ ativos no início do mês, sem contas de teste. Reposição = perdas médias × CAC (conta do grupo)._

Fontes: Enunciado do case; dados/brutos/assinaturas.csv; src/board_deck_numeros.py

## Slide 2 · Quem cancela: o que os dados dizem?

**68% treinam com regularidade; o risco se concentra nos 20% que estão parando ou pararam**

| Segmento | Pagantes | Quem são | Treinos/mês · último | Plano · tempo de casa | Aquisição · objetivo* | Churn 60 d | Margem/mês em risco |
|---|---|---|---|---|---|---|---|
| Regulares do relógio | 3.756 (25,5%) | Treinam muito e registram pelo relógio | 10,3 / 2 d | 49% anual · 10,1 m | orgânico 32% · saúde clínica | 7,6% | R$ 9,5 mil |
| Regulares do app · ar livre | 3.540 (24,0%) | Corrida, caminhada e pedal pelo app | 10,7 / 1 d | 52% anual · 10,0 m | orgânico 32% · desempenho | 8,0% | R$ 9,3 mil |
| Regulares do app · indoor | 2.756 (18,7%) | Força, funcional e yoga pelo app | 9,7 / 2 d | 49% anual · 9,8 m | orgânico 31% · bem-estar | 6,5% | R$ 6,3 mil |
| Recém-chegados em ritmo de subida | 1.718 (11,6%) | Começaram há pouco, ritmo subindo | 4,0 / 1 d | 44% anual · 0,9 m | orgânico 29% · peso e estética | 9,7% | R$ 5,8 mil |
| Afastando-se | 2.246 (15,2%) | Treinavam e estão parando | 1,0 / 23 d | 87% anual · 9,0 m | orgânico 32% · desempenho | 20,6% | R$ 9,7 mil |
| Sem treino na janela | 737 (5,0%) | Pagam sem treinar há 3 meses | 0,0 / 92 d | 100% anual · 15,7 m | orgânico 30% · desempenho | 19,0% | R$ 2,1 mil |

**Não acordar: sem treino na janela.** Na campanha sorteada de 10/08 (base inteira), quem recebeu mensagem saiu ou desligou a renovação em 32% a 36% dos casos, contra 9% no controle. Em "Afastando-se" o sinal vai na mesma direção, mas o intervalo cruza zero (15% no controle). Os dois ficam fora da mensagem.

**O que mudou desde o Artefato 1.** Quatro grupos por regra viraram seis por K-Means, com treinos de todas as origens. O maior grupo, "Entusiastas Oscilantes" (5.391), vinha de contar só o app: com o relógio, quem treinou 1 a 4 vezes em setembro são 2.532, e 59% daquele grupo hoje é "Regulares do relógio".

_Os 20% parados respondem por 36% das saídas esperadas em 60 dias. * Motivação principal entre quem respondeu; a maioria não respondeu de forma útil. Margem em risco: probabilidade de saída × margem líquida mensal (anuidade do site com a taxa do canal é premissa do grupo). Segmentos são perfis típicos (silhueta baixa)._

Fontes: Segmentos: notebook 03; score: notebook 04; campanha: notebook 05 (recortes); relatorios/fase3_segmentos_resumo.md; Correção G04

### Anexo do slide 2: Três clientes reais da base (fila de 30/09)

| Linha da fila | Score 60 d | Segmento | Corte (top 10%) | O que a Vitaliza faz |
|---|---|---|---|---|
| 5.457 | 47,9% | Regulares do app · ar livre | dentro | desafio por push e e-mail, mais contato do CS (teste) |
| 2.441 | 10,4% | Regulares do app · indoor | fora (abaixo do corte) | desafio por push e e-mail |
| 2.185 | 53,0% | Afastando-se | fora (segmento excluído) | nenhuma mensagem |

Corte: probabilidade a partir de 21,8%. Escolha por regra fixa: maior risco no braço com CS, risco mediano entre quem recebe só o desafio e maior risco entre os excluídos.

## Slide 3 · O que cada caminho entrega?

**Agir no cancelamento pode render mais, mas nunca foi testado; agir antes alcança mais e já foi medido**

|  | A · agir no cancelamento | B · agir antes, pelo risco |
|---|---|---|
| Impacto em 60 dias | R$ 22,9 mil a R$ 68,6 mil, se a pausa reverter 5 a 15 pontos a mais. Nunca testado. | R$ 44,2 mil com o desafio: no grupo B, 3,8 pontos a menos de saída (IC 1,8 a 5,9). |
| Alcance | 2.455 que desligam a renovação; só 584 passam por tela própria (site). | 6.517 elegíveis com a renovação ligada. |
| Risco | Chega a quem já decidiu. Na loja, só há o intervalo entre os dois avisos. | Contatar quem ficaria de qualquer jeito ou acordar quem estava parado. Modelo com poder moderado (AUC 0,68). |
| Frente ao Strava | Defende a assinatura na saída, sem mudar o que o produto oferece. | Usa o desafio e o perfil de treino, o terreno da personalização. |

**O melhor argumento de cada lado.** A: fala só com quem já deu o sinal, e empataria com B com reversão a mais de 10 pontos. B: chega aos 70% da loja antes da decisão e não exige desconto.

_Receita preservada em 6 meses. Valor de B antes de separar o grupo de controle. As taxas de reversão de A são hipóteses do grupo. A escolha está no slide 4._

Fontes: notebooks/05_campanha_e_roi.ipynb, célula 43; fase4_modelo_resumo.md; enunciado do case

## Slide 4 · O que vocês propõem?

**Agir antes com o desafio, sem desconto, e testar no cancelamento antes de investir**

**Três argumentos**

- No grupo B, o desafio baixou a saída de 11,4% para 7,6% no sorteio e custa só o envio: R$ 44,2 mil preservados em 6 meses.
- Cupom não entra: no top 10% ele baixa o ganho de R$ 44,1 mil para R$ 24,2 mil.
- Mensagem pode acordar quem estava parado: "Sem treino na janela" e "Afastando-se" ficam de fora.

| Camada | Quem | O quê |
|---|---|---|
| Base | 6.517 elegíveis: 5.865 recebem e 652 ficam sem mensagem, para medir | Desafio por push e e-mail |
| Alto toque (teste) | Risco a partir de 21,8% (top 10%): 326 com CS e 326 em controle | Contato do CS |
| Teste no cancelamento | Quem desliga a renovação, metade em controle | Pausa na tela do site e push no intervalo da loja |
| Fora | 388 parados e 23 com cobrança recusada | Nenhuma mensagem; os recusados vão para recuperação de pagamento |

**Threshold e preço do erro.** No top 10%, 27,5% dos apontados saíram e o corte pegou 21,6% das saídas (controle de 31/07). Aceitamos deixar a maior parte das saídas fora do alto toque: o CS custa R$ 18 por contato e todos os elegíveis já recebem o desafio. O top 20% mediria melhor, mas passaria a capacidade do CS.

**A objeção mais forte: agir antes gasta contato com quem ficaria de qualquer jeito.** Sem oferta, o contato custa o envio. E esperar o cancelamento não se mostrou melhor: entre quem já tinha desligado, 4,0% religaram no controle e 1,1% a 2,1% com mensagem.

| Marco (nov. e dez.) | O que estará pronto |
|---|---|
| Semana 2 | Base pontuada de novo, envios rodando, custo de IA medido; parar se os contatados desligarem mais |
| Semana 6 | Leitura do teste de pausa; encerrar se não reverter mais que o controle |
| Semana 8 | Saída do grupo B contra o controle e efeito do CS |
| Semana 10 | Payback e decisão: manter, ajustar ou parar |

_O efeito do desafio é o medido numa campanha só (51 dias). CS e pausa são hipóteses em teste. Recomendação proposta pela análise; a decisão é do grupo._

Fontes: notebooks/05_campanha_e_roi.ipynb (células 25, 29, 33, 40); relatorios/fase5_roi_resumo.md

## Slide 5 · Quanto custa, quanto volta e como acompanhamos?

**Custa R$ 7,1 mil em dois meses e preserva R$ 53,9 mil no cenário realista; só o desafio já paga**

| Segmento | Sinal e gatilho | Canal e oferta | Resposta esperada |
|---|---|---|---|
| Recém-chegados | Hábito frágil; renovação no prazo de 60 dias | Push e e-mail: desafio, primeiro passo | Até a semana 8 |
| Regulares · ar livre | Elegível do grupo B | Push e e-mail: desafio, nova rota | Até a semana 8 |
| Regulares · indoor | Elegível do grupo B | Push e e-mail: desafio, variar o treino | Até a semana 8 |
| Regulares do relógio | Elegível do grupo B | Push e e-mail: desafio ligado ao relógio | Até a semana 8 |
| Top 10% de risco (qualquer um acima) | Risco a partir de 21,8% | CS (teste) além do desafio | Semana 8 |
| Desligou a renovação | Aviso de renovação desligada | Site: tela de pausa. Loja: push de pausa (teste) | Semana 6 |
| Afastando-se e Sem treino | Parados | Nenhuma mensagem; testar à parte depois | - |

| Novembro e dezembro | Pessimista | Realista | Otimista |
|---|---|---|---|
| Saídas evitadas | 113 | 321 | 530 |
| Receita preservada (6 meses) | R$ 18,4 mil | R$ 53,9 mil | R$ 89,5 mil |
| Custo total | R$ 7,1 mil | R$ 7,1 mil | R$ 7,1 mil |
| Ganho líquido | R$ 11,3 mil | R$ 46,8 mil | R$ 82,4 mil |
| ROI (ganho ÷ custo) | 1,6x | 6,6x | 11,7x |
| Payback | 2 meses | 1 mês | 1 mês |

**Custo e orçamento (realista).** CS R$ 5,9 mil, infraestrutura R$ 1,0 mil, IA R$ 116 e envios R$ 71: R$ 3,5 mil por mês, dentro de R$ 40,0 mil. Só com o efeito medido o ganho é R$ 32,7 mil; o plano se paga com o desafio a partir de 5,9% de redução da saída. LTV em risco no grupo B elegível: R$ 373,9 mil.

**Métricas e gatilhos**

- Saída do grupo B contra o controle: meta de 4 pontos; alerta abaixo de 2 (semana 8).
- Desligamento da renovação, contatados x controle: parar se os contatados desligarem mais (semanas 2 e 4).
- Reversão pela pausa: 5 pontos a mais; encerrar se não passar do controle (semana 6).
- Efeito do CS: precisa de 11 pontos para se pagar (semana 8).
- Churn do grupo B (mensal) e payback em até 2 meses; reavaliação do plano na semana 10.

**Mensagem do app para o cliente da linha 2.441 (Regulares indoor, score 10,4%).** Gerada (push): "Desafio Vitaliza: Varie a Rotina com Treinos em Casa!" Revisada para uso (push): "Varie o treino em casa com o desafio Vitaliza." E-mail: "Que tal mudar a sequência do próximo treino em casa? Abra o app e participe do desafio Vitaliza." O texto adaptado ou o padrão sai do sorteio do teste A/B; nada foi disparado.

_Premissas do grupo: efeito do CS (+5 p.p.) e da pausa (+5 p.p.) no realista, IA a US$ 2 e US$ 10 por milhão de tokens, R$ 500/mês de infraestrutura. A geração atual roda em modelo local, sem tarifa; a premissa de R$ 116 fica até definir o modelo de produção. Alcance da pausa: a projeção de 2.455 inclui fluxo futuro; no retrato de 30/09, com as exclusões, são 195 (critérios a alinhar). Planilha com fórmulas: relatorios/fase5_roi.xlsx._

Fontes: notebooks/05_campanha_e_roi.ipynb (célula 49); notebooks/06 e relatorios/fase6_genai_comunicacao.md

## Slide 6 · O que pode dar errado e qual é o plano B?

**Mesmo com metade do efeito do desafio, o plano ainda ganha R$ 26,9 mil**

| Risco | Impacto no ganho realista | Sinal de alerta | Plano B |
|---|---|---|---|
| O desafio render menos que na campanha de agosto | Ganho cai de R$ 46,8 mil para R$ 25,4 mil no limite inferior do intervalo | Semana 8: menos de 2 pontos contra o controle | Cortar o CS, manter o desafio (custo quase zero) e testar o texto adaptado |
| A mensagem acordar quem ficaria | Sem efeito do desafio, sobram R$ 7,1 mil (CS e pausa); efeito negativo daria prejuízo | Semanas 2 e 4: contatados desligam a renovação mais que o controle | Parar os envios do segmento afetado e ampliar a lista de exclusão |
| A operação executar só parte da fila | Ganho cai de R$ 46,8 mil para R$ 22,9 mil | Semana 2: envios abaixo do previsto | Priorizar do maior risco para o menor |
| O modelo envelhecer (dado de 30/09) | Com saída do grupo B entre 11% e 16%, o ganho vai de R$ 39,0 mil a R$ 53,5 mil | Saída do controle fora dessa faixa | Pontuar de novo antes de cada envio e recalibrar o nível |

**A premissa mais frágil.** O efeito do desafio vem de uma única campanha, de 51 dias. O plano se paga com ele a partir de 5,9% de redução da saída (medido: 33%). CS e pausa sem efeito reduzem o ganho para R$ 32,7 mil.

**Por que estes quatro.** São os que mudam a decisão ou o ganho. O preço da IA ficou de fora: dez vezes mais caro quase não altera o resultado. LGPD e disponibilidade da pausa nas lojas são condições para lançar, a conferir antes do primeiro envio.

_Sensibilidade do cenário realista, uma premissa por vez. O controle de 10% sem mensagem é o que permite ver os alertas._

Fontes: notebooks/05_campanha_e_roi.ipynb (célula 51); relatorios/fase5_roi_resumo.md

