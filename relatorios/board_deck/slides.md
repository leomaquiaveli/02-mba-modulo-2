# Prévia do texto dos slides

Gerado por `src/board_deck_slides.py`. Não editar à mão.

## Slide 1 · O que está acontecendo e por que agir agora?

**Perdemos 924 assinantes por mês e 67% saem pela loja, onde só dá para agir antes**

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

**Não acordar: sem treino na janela.** Na campanha sorteada de 10/08, quem recebeu mensagem saiu ou desligou a renovação em 32% a 36% dos casos, contra 9% no controle. Em "Afastando-se" o sinal vai na mesma direção, mas o intervalo cruza zero (15% no controle). Os dois ficam fora da mensagem.

**O que mudou desde o Artefato 1.** Quatro grupos por regra viraram seis por K-Means, com treinos de todas as origens. O maior grupo, "Entusiastas Oscilantes" (5.391), vinha de contar só o app: com o relógio, quem treinou 1 a 4 vezes em setembro são 2.532, e 59% daquele grupo hoje é "Regulares do relógio".

_Os 20% parados respondem por 36% das saídas esperadas em 60 dias. * Motivação principal entre quem respondeu; a maioria não respondeu de forma útil. Margem em risco: probabilidade de saída × margem líquida mensal (anuidade do site com a taxa do canal é premissa do grupo). Segmentos são perfis típicos (silhueta baixa)._

Fontes: Notebooks 01 a 05; relatorios/fase3_segmentos_resumo.md; Correção G04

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
| Impacto em 60 dias | R$ 22,9 mil a R$ 68,6 mil, se a pausa reverter 5 a 15 pontos a mais. Nunca testado. | R$ 44,2 mil com o desafio, efeito medido em sorteio. |
| Alcance | 2.455 que desligam a renovação; só 584 passam por tela própria (site). | 6.517 elegíveis com a renovação ligada. |
| Risco | Chega a quem já decidiu. Na loja, só há o intervalo entre os dois avisos. | Contatar quem ficaria de qualquer jeito ou acordar quem estava parado. Modelo com poder moderado (AUC 0,68). |
| Frente ao Strava | Defende a assinatura na saída, sem mudar o que o produto oferece. | Usa o desafio e o perfil de treino, o terreno da personalização. |

**O melhor argumento de cada lado.** A: fala só com quem já deu o sinal, e empataria com B com reversão a mais de 10 pontos. B: chega aos 70% da loja antes da decisão e não exige desconto.

_Receita preservada em 6 meses. Valor de B antes de separar o grupo de controle. As taxas de reversão de A são hipóteses do grupo. A escolha está no slide 4._

Fontes: notebooks/05_campanha_e_roi.ipynb, célula 43; fase4_modelo_resumo.md; enunciado do case

