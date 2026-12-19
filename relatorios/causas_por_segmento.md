# Por que cada segmento sai e como testar

**Resposta:** **não sabemos a causa principal de saída.** Há uma pista testável, o fim de um objetivo com
data, que aparece no cadastro de toda a base mas explica uma parte pequena das saídas. A pesquisa de
saída não é representativa e serve apenas para levantar hipóteses.

## O alcance da pesquisa de saída

Entre os que renovavam e saíram depois dos retratos de março a maio (2.703 pessoas):

- **6% responderam** (172) e **4% escreveram** algo (114).
- **Nenhum respondente assina pelas lojas**, que são 70% de quem saiu. A pesquisa só ouve o site.
- As respostas começam em junho.
- Quem respondeu treinava um pouco mais e era um pouco mais novo de casa que os demais.

Por isso, nenhum percentual dos comentários descreve a base.

## A evidência que antecede a saída

No cadastro, antes de qualquer saída, parte das pessoas cita um evento no objetivo. Entre quem renovava
e vencia na janela (retratos de março a maio, uma linha por pessoa):

| Grupo | Saiu em 60 dias: citou evento | Não citou | Diferença (IC 95%) |
|---|---:|---:|---|
| Todos | 26,3% | 18,5% | +7,9 p.p. (5,3 a 10,4) |
| Menos de 6 meses de casa | 32,9% | 21,1% | **+11,8 p.p. (8,2 a 15,3)** |
| 6 meses ou mais | 16,5% | 16,0% | +0,5 p.p. (−2,7 a 3,7) |

Este dado não depende da pesquisa: vem do cadastro, respondido antes da saída. **O alcance é pequeno.**
Das 1.677 saídas do grupo, 349 foram de quem citou um evento, e só cerca de 104 (6%) excedem o que
seria esperado sem o evento. Entre os com menos de 6 meses, cerca de 91 de 1.001 (9%). Depois dos 6
meses não há diferença.

## Hipóteses por segmento

São pontos de partida para teste, não diagnósticos. A coluna da pesquisa vale só para assinantes do site.

| Segmento | Hipótese a testar | Evento no cadastro: diferença | Pista da pesquisa (nº de textos) | Desafio em agosto |
|---|---|---|---|---|
| Regulares do relógio | Objetivo com data acabou | +7,3 p.p. (2,7 a 11,8) | 68% objetivo (134) | 4,7 p.p. (1,7 a 8,0) |
| Regulares do app · ar livre | Objetivo com data acabou | +5,0 p.p. (0,5 a 9,5) | 69% objetivo (124) | 1,8 p.p. (−2,1 a 5,7) |
| Regulares do app · indoor | Objetivo com data acabou | +12,9 p.p. (6,6 a 19,1) | 67% objetivo (70) | 5,5 p.p. (1,9 a 9,3) |
| Recém-chegados em ritmo de subida | Hábito não sobrevive ao fim do objetivo | +10,3 p.p. (5,6 a 15,1) | 37% objetivo (62) | 29,0 p.p. (12,6 a 45,0), só 161 pessoas |
| Afastando-se | Desgaste com o produto ou mesmice | sem diferença | 21% cada (28) | −1,1 p.p. (−10,4 a 8,4) |
| Sem treino na janela | Desânimo ou pausa | sem diferença conclusiva | 59% (22) | não reduziu; não contatar |

As hipóteses usadas nos prompts da fase 6 (por exemplo, "a rotina ao ar livre pode perder variedade")
seguem **sem teste**: a pesquisa não basta para confirmar nem para descartar.

## Como testar

### Teste 1: "próximo objetivo" (os quatro primeiros segmentos)

- **Quem:** renova, vence na janela, menos de 6 meses de casa e citou um evento. Em setembro: 533 pessoas.
- **Braços (sorteio 1:1):** desafio padrão × desafio que convida a marcar o próximo objetivo com data.
- **Medida:** saída em 60 dias, por intenção de tratar. Leitura por segmento só como exploratória.
- **Tamanho:** partindo de 32,9% de saída, detectar 8 p.p. pede 501 pessoas por braço (80% de poder, 5%
  bicaudal). Com 533 no total, um único ciclo só detecta cerca de 11 p.p. **São precisos dois ciclos.**
- **Decisão:** adotar se o intervalo de 95% da diferença ficar acima de zero.

### Teste 2: falhas do produto (Afastando-se)

- **Sem contato:** a política manda não contatar este segmento, e há só 304 na fila (3 p.p. pediriam
  3.439 por braço). Um teste com mensagem não cabe.
- **O que fazer:** corrigir as falhas de aplicativo, GPS e cobrança citadas nos comentários.
- **Medida:** reclamações e saída do segmento antes e depois da correção. É um acompanhamento, sem grupo
  de controle, e não prova causa.

### Sem treino na janela

Não testar mensagem: o contato de agosto não reduziu saídas e, na medida "em saída", piorou.

## Limites

- A pesquisa não é representativa (ver acima): 643 respostas, 440 com comentário, só do site.
- A causa das demais saídas, mais de 90%, continua desconhecida.
- A classificação é por palavras-chave, sem conferência contra uma amostra rotulada à mão.
- A diferença do evento é observacional: mostra quem sai mais, não prova que o fim do evento causa a
  saída. É o que o teste 1 mede.
- Não temos a data do evento. O teste precisaria perguntá-la.
- A reação ao desafio por segmento vem de recortes do teste de agosto, não planejados.

## Reproduzir

`python src/causas_segmento.py` (grava `saidas/causas_segmento.json`, só agregados). Sem API.
