# Prévia do texto dos slides

Gerado por `src/board_deck_slides.py`. Não editar à mão.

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

