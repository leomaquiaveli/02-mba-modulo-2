# Fase 3 · Segmentos de assinantes (K-Means): resumo

Código: `notebooks/03_segmentacao_kmeans.ipynb`. Gráficos: `relatorios/figuras/fase3_*.png`. Decisões: `decisoes.md`, seção "Fase 3".
Base: 14.753 pagantes em 30/09/2026. Uso de jul–set/2026 com todas as origens (app, relógio), já limpo (Fase 1).
Tabelas: `dados/processados/segmentos_20260930.parquet` e `segmentos_20260731.parquet`.

## 1. Como os grupos foram feitos

- **Quem entra:** 14.016 pagantes que treinaram ao menos uma vez em jul–set. Os **737** sem nenhum treino formam um 6º grupo à parte, porque as proporções (% ar livre, % relógio) não existem para eles.
- **Variáveis:** só comportamento. São 8: treinos por mês, duração média, regularidade entre os meses, tendência, dias desde o último treino, % ao ar livre, % com relógio e sessões no app. Contrato, canal, motivação e demografia **não entram**; servem para descrever os grupos depois.
- **Tratamento:** corte em p1/p99, log nas variáveis assimétricas, z-score.
- **Escolha de k = 5:**
  - A silhueta é baixa de k = 3 a 10 (0,216 a 0,238), e k = 5 tem o menor valor (0,216). Os assinantes formam um contínuo, não ilhas, e o grupo diz isso no deck.
  - Com k = 4, os regulares do app ficam juntos. O k = 5 apenas os separa em indoor e ar livre, dois públicos que pedem conteúdo diferente.
  - Os grupos são estáveis: ARI ≥ 0,99 entre sementes e entre subamostras.
- **Churn:** fica de fora da segmentação e só é usado depois, para ler o risco de cada grupo (item 3.2 da correção).

## 2. Os seis segmentos

| Segmento | Pagantes | % | Treinos/mês | Último treino (dias, mediana) | Traço que define |
|---|---:|---:|---:|---:|---|
| Regulares do relógio | 3.756 | 25,5 | 10,3 | 2 | 78% dos treinos vêm do relógio; abrem pouco o app (11 sessões em 90d) |
| Regulares do app · ar livre | 3.540 | 24,0 | 10,7 | 1 | 80% corrida, caminhada, pedal; muito app (41 sessões) |
| Regulares do app · indoor | 2.756 | 18,7 | 9,7 | 2 | 85% funcional, força, yoga, HIIT; muito app (38 sessões) |
| Afastando-se | 2.246 | 15,2 | 1,0 | 23 | Treinavam e pararam; uso caindo, irregular |
| Recém-chegados em ritmo de subida | 1.718 | 11,6 | 4,0 | 1 | Tempo de casa de 0,9 mês; uso crescendo |
| Sem treino na janela | 737 | 5,0 | 0 | 92 | Pagam e não treinam há 3 meses |

### Fichas

**Regulares do relógio (25,5%)**
- **Perfil:** treinam tanto quanto os regulares do app, mas registram pelo relógio e quase não abrem o app.
- **Origem no A1:** 58,7% dos "Entusiastas Oscilantes" do A1 estão aqui. Eram gente que treina, e o A1 não via esses treinos porque `uso_mensal` só conta o app.
- **Implicação:** o valor percebido está no registro automático e não nas telas do app. Faz sentido dar resumos e conquistas no próprio relógio e por notificação, sem exigir que abram o app.

**Regulares do app · ar livre (24,0%)**
- **Perfil:** o grupo mais ativo e o que mais usa o app.
- **Motivação:** "desempenho" é 17,8% aqui, contra 4,2% nos indoor.
- **Implicação:** planilhas, metas de prova e evolução de pace. É o público de desafios e de indicação.

**Regulares do app · indoor (18,7%)**
- **Perfil:** fazem força, funcional e yoga em casa ou na academia.
- **Motivação:** "bem-estar" é a mais alta de todos os grupos (22%).
- **Risco:** o menor churn real (6,5%).
- **Implicação:** conteúdo de treino guiado, variedade e rotina. Não precisa de campanha de retenção, só de cuidado com o produto.

**Recém-chegados em ritmo de subida (11,6%)**
- **Perfil:** quase todos com menos de 2 meses de casa. Treinam pouco mas sobem mês a mês, e cumprem só 25% do que prometeram no cadastro.
- **Aquisição:** é o grupo com mais gente vinda de influenciador (24,8%).
- **Risco:** perto da média (9,7%).
- **Implicação:** é o onboarding. O momento crítico é a primeira renovação mensal (56% estão no mensal), então o foco é fixar o hábito nas primeiras semanas.

**Afastando-se (15,2%)**
- **Perfil:** treinaram no começo da janela e pararam, com o último treino há 23 dias (mediana).
- **Contrato:** 87% estão no plano anual.
- **Risco:** **66,8% já desligaram a renovação ou cancelaram no site** em 30/09, e o churn real é de 20,6%, o dobro da base.
- **Leitura:** o anual "segura" a saída até o aniversário do plano; a decisão de sair já foi tomada, só não apareceu no `data_fim`.
- **Implicação:** a Fase 3 sugeria este grupo como alvo da campanha. **A Fase 5 mudou essa leitura:** o efeito da mensagem em agosto foi incerto, e o grupo fica **sem contato proativo**, por precaução.

**Sem treino na janela (5,0%)**
- **Perfil:** 99,6% anuais, com 15,7 meses de casa. Pagam sem usar.
- **Risco:** 34,5% com sinal de saída e churn real de 19,0%.
- **Implicação:** a Fase 3 pedia um teste separado. **A Fase 5 mostrou** que a mensagem veio junto de mais sinais de saída (9% no controle, 32% a 36% com mensagem), e o grupo fica **sem contato**.

## 3. Risco por segmento (lido depois da segmentação)

| Segmento | Sinal de saída em 30/09 | Churn real em 60 dias (31/07 → 29/09) | Saídas |
|---|---:|---:|---:|
| Regulares do app · indoor | 4,2% | 6,5% | 170 |
| Regulares do relógio | 4,5% | 7,6% | 279 |
| Regulares do app · ar livre | 4,3% | 8,0% | 276 |
| Recém-chegados em ritmo de subida | 3,4% | 9,7% | 116 |
| Sem treino na janela | 34,5% | 19,0% | 144 |
| **Afastando-se** | **66,8%** | **20,6%** | **484** |
| Base inteira | 15,3% | 10,5% | 1.469 |

- **Como foi medido:** o churn real usa o mesmo modelo, com as mesmas escalas, aplicado ao retrato de 31/07 (uso de mai–jul). As saídas vão até 29/09, dentro do corte.
- **Concentração do risco:** Afastando-se e Sem treino somam 20% da base e 43% das saídas (628 de 1.469).

## 4. Comparação com o A1

| Grupo do A1 | Onde está agora |
|---|---|
| Atletas de Rua (4.089) | 76% em Regulares do app · ar livre |
| Regulares Indoor (2.960) | 80% em Regulares do app · indoor |
| Inertes (2.313) | 60% em Afastando-se, 32% em Sem treino |
| **Entusiastas Oscilantes (5.391)** | **59% em Regulares do relógio**, 15% Afastando-se, 12% Recém-chegados |

- **O que se manteve:** três grupos do A1 sobrevivem com outro método.
- **O que se desfez:** o maior grupo do A1 era sobretudo um efeito do dado incompleto (treino de relógio invisível em `uso_mensal`). Era isso que a correção apontava.
- **O que é novo:** dois grupos importantes para a decisão, Recém-chegados e Afastando-se, só aparecem quando entram a tendência e a recência.

## 5. Pontos para a próxima fase

- **Modelo de churn:** o segmento entra como variável, mas o modelo precisa de mais do que isso. O sinal de renovação desligada é muito forte e talvez seja quase o próprio alvo; decidir se ele entra como variável ou como filtro.
- **Campanha:** definida na Fase 5, com o efeito medido no sorteio de agosto. O público são os recém-chegados e os regulares que ainda renovam; Afastando-se e Sem treino ficam fora.
- **Limite:** a silhueta baixa indica fronteiras difusas entre os grupos. No deck, os segmentos são apresentados como perfis típicos, não como caixas fechadas.
