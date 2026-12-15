# Registro de decisões

| Data | Arquivo | Problema | Decisão | Critério | Linhas afetadas | Quem |
|------|---------|----------|---------|----------|-----------------|------|
| 03/12/2026 | assinaturas.csv | 60 cortesias (plano `cortesia`, canal `interno`) não pagam | Remover do modelo de churn | plano_atual = cortesia | 60 | Claude (modelo churn) |
| 03/12/2026 | eventos_assinatura.csv, pagamentos.csv, feed_posts.csv | Lojas em UTC, site em Brasília | Converter UTC para Brasília (−3h) antes de filtrar por data | data_hora termina em "Z" | eventos e pagamentos das lojas | Claude (modelo churn) |
| 03/12/2026 | usuarios.csv | Nascimento 1900-01-01 (placeholder) e datas futuras | Tratar como nulo na idade | ano ≤ 1900 ou data > 30/09/2026 | 412 + 194 | Claude (modelo churn) |
| 03/12/2026 | usuarios.csv | `relogio_conectado` e `versao_app` são retrato de 01/10 | Não usar como variável (vazamento de tempo); relógio vem da origem dos treinos | coluna inteira | — | Claude (modelo churn) |
| 03/12/2026 | uso_mensal.csv | Mês sem linha para o usuário | Considerar 0 treinos, 0 sessões | ausência de linha no mês | — | Claude (modelo churn) |

## Fase 1 · preparação (notebooks/01_preparacao_uso_e_base.ipynb)

Revisão pedida na correção do A1 (itens 2.1 e 3.1). As linhas desta seção substituem as de 03/12 quando tratam do mesmo ponto.

| Data | Arquivo | Problema | Decisão | Critério | Linhas afetadas | Quem |
|------|---------|----------|---------|----------|-----------------|------|
| 05/12/2026 | usuarios.csv | 959 contas duplicadas: mesmo e-mail com maiúscula, cadastro posterior (119 depois do corte), sem nenhum registro em outra tabela | Remover a cópia; fica a conta mais antiga | e-mail em minúsculas repetido | 64.948 → 63.989 (−959) | Fernando (com Claude) |
| 05/12/2026 | usuarios.csv, assinaturas.csv | 60 contas de teste internas | Remover. Critério do case (e-mail), não o plano cortesia; hoje os dois coincidem | e-mail termina em `@vitaliza.com.br` | 63.989 → 63.929 (−60); assinaturas 32.643 → 32.583 (−60) | Fernando (com Claude) |
| 05/12/2026 | usuarios.csv | Nascimento 1900-01-01 (placeholder) e nascimento depois do cadastro | Tratar como nulo (substitui a linha de 03/12) | ano ≤ 1900 ou nascimento > data_cadastro | 408 + 187 | Fernando (com Claude) |
| 05/12/2026 | usuarios.csv | `sexo` e `sistema` com grafias diferentes | Padronizar em F/M/nulo e minúsculas | primeira letra de `sexo`; `sistema` em minúsculas | — | Fernando (com Claude) |
| 05/12/2026 | assinaturas.csv | Base pagante em 30/09 | `inicio` ≤ 30/09 e `data_fim` vazia ou > 30/09; confere 14.753, 57/43 anual/mensal e o mix de canais do enunciado | — | 14.753 pagantes | Fernando (com Claude) |
| 05/12/2026 | atividades.parquet | Garmin grava em UTC: pico de horário 3h depois do app; os 34 treinos "de 01/10" são todos do Garmin | Converter só o Garmin (−3h). Depois disso a curva horária coincide com a do app (diferença de 76,4% para 1,5%) e nenhum treino passa do corte | origem = `garmin` | 207.954 convertidos; 5.828 mudam de dia, 188 de mês; 34 voltam para 30/09 (não removidos) | Fernando (com Claude) |
| 05/12/2026 | atividades.parquet | Tipos em PT e EN (`run`, `walk`, `strength`, `ride`, só no app) | Unificar em português; ambiente ar livre = corrida, caminhada, pedal; indoor = funcional, força, yoga, hiit | mapa de tipos | 11 → 7 tipos | Fernando (com Claude) |
| 05/12/2026 | atividades.parquet | Mesmo treino gravado pelo relógio e pelo app (início 0–2 min de diferença, duração e FC iguais em ~96%); de 3 a 10 min só 18% têm duração igual, então não são cópias | Remover a cópia do app, manter a do relógio | mesmo usuário e tipo, origens diferentes, início até 2 min, duração ±10% | 1.254.475 → 1.245.049 (−9.426) | Fernando (com Claude) |
| 05/12/2026 | atividades.parquet | Duplicata exata na mesma origem | Remover | mesmo usuário, início, origem, tipo e duração | −2 | Fernando (com Claude) |
| 05/12/2026 | atividades.parquet | ~1.270 pares na mesma origem e no mesmo minuto, com tipos diferentes | Manter (não há como saber se é erro); ponto em aberto | — | — | Fernando (com Claude) |
| 05/12/2026 | uso_mensal.csv | Conta só os treinos do app: bate com `atividades` origem `app` em 91,5% dos usuário-mês, contra 86,2% com todas as origens. Em set/2026, 97.928 treinos dos pagantes contra 139.393 com todas as origens (limpo) | Não usar para medir treino. O uso vem de `atividades.parquet` (todas as origens, limpo). Só `sessoes_app` continua vindo daqui | — | Oscilantes do A1: 5.391 → 2.532 com 1 a 4 treinos; 3.474 (64%) deles treinaram 5+ | Fernando (com Claude) |
| 05/12/2026 | atividades.parquet | Segmentação com um mês só | Variáveis de uso na janela de 01/07 a 30/09/2026 | 3 meses antes do corte | 14.753 pagantes; 737 sem treino na janela | Fernando (com Claude) |
| 05/12/2026 | pagamentos.csv | `valor` em dois formatos (`R$ 34,90` só no cartão e no Pix) | Converter para número | tira "R$", troca vírgula por ponto | 19.750 valores | Fernando (com Claude) |
| 05/12/2026 | pagamentos.csv | 1.941 cobranças repetidas: ids consecutivos, tudo igual até o segundo, todas aprovadas | Tratar como registro duplicado na exportação e remover (não como cobrança dupla ao cliente) | usuário, data e hora, valor, método, status e tentativa iguais | 165.548 → 163.607 (−1.941) | Fernando (com Claude) |

## Fase 2 · exploração dos assinantes (notebooks/02_exploracao_assinantes.ipynb)

| Data | Arquivo | Problema | Decisão | Critério | Linhas afetadas | Quem |
|------|---------|----------|---------|----------|-----------------|------|
| 05/12/2026 | — | A exploração do A1 media só o churn | Nenhuma variável de saída (renovação desligada, `data_fim`, motivo) entra na Fase 2; o risco só lê os grupos depois do K-Means | regra da correção (3.2 e 3.3) | — | Fernando (com Claude) |
| 05/12/2026 | onboarding.csv | `objetivo_texto` é livre, com erros de digitação e respostas vazias ("x", "asdf", "😂") | Classificar em 5 motivações por palavras-chave (dicionário no notebook) + 2ª passada por semelhança (≥ 0,85) com as frases já classificadas; respostas sem conteúdo = `sem_resposta_util`. A extração com IA (objetivo 5) será comparada com esta regra | palavras-chave sem acento; `difflib` | 14.753 pagantes: 30,1% sem resposta útil, 2,6% sobram em "outros" (205 recuperados na 2ª passada) | Fernando (com Claude) |
| 05/12/2026 | onboarding.csv | `dias_por_semana` em 22 formatos ("3", "3x", "3 vezes", "todos") | Converter para número 1–7; "todos" = 7 | primeiro dígito do texto | 13.262 com valor (89,9%) | Fernando (com Claude) |
| 05/12/2026 | pagamentos (limpo) | Cupom de influenciador não tem coluna própria | Marcar quem já pagou R$ 239,90 até o corte | `valor` = 239,90 | 1.040 pagantes (7,0%) | Fernando (com Claude) |
| 05/12/2026 | amizades.csv, feed_posts.csv | Registros depois do corte | Excluir antes de contar | `desde` > 30/09; `data_hora` ≥ 01/10 | 273 relações | Fernando (com Claude) |
| 05/12/2026 | — | Candidatas ao K-Means | Só comportamento (treino, app, rede). Contrato e demografia ficam para descrever os grupos. Proposta de tratamento (a confirmar na Fase 3): log1p nas assimétricas, corte no p99, z-score; manter só uma de treinos/dias ativos/minutos (ρ ≥ 0,96) | assimetria > 1; Spearman | — | Fernando (com Claude) |

## Fase 3 · segmentação K-Means (notebooks/03_segmentacao_kmeans.ipynb)

| Data | Arquivo | Problema | Decisão | Critério | Linhas afetadas | Quem |
|------|---------|----------|---------|----------|-----------------|------|
| 05/12/2026 | atividades (limpo) | Variáveis de proporção sem sentido para quem não treinou (0 ÷ 0) | Os 737 pagantes sem treino em jul–set ficam fora do K-Means, como 6º segmento "Sem treino na janela" | treinos_90d = 0 | 14.753 → 14.016 no K-Means; 737 à parte | Fernando (com Claude) |
| 05/12/2026 | — | Escolha das variáveis | 8 de comportamento: treinos/mês, duração média, regularidade (CV mensal), tendência, dias desde o último treino, % ar livre, % relógio, sessões no app em 90d. Dias ativos e minutos totais saem (ρ ≥ 0,96 com treinos/mês). Maior correlação restante: 0,73 | Spearman; redundância da Fase 2 | — | Fernando (com Claude) |
| 05/12/2026 | — | Rede social (posts, seguidores) | Fora do K-Means: varia pouco (mediana 1) e piora a silhueta em todos os k (ex.: k=5, 0,216 → 0,163). Fica só para descrever | silhueta com e sem rede | — | Fernando (com Claude) |
| 05/12/2026 | — | Escala e caudas | Corte em p1/p99, log1p em treinos/mês, duração, regularidade, recência e sessões (assimetria > 1 ou perto), z-score. Os limites e a escala ajustados em 30/09 são reaproveitados no retrato de 31/07 | assimetria antes/depois no notebook | — | Fernando (com Claude) |
| 05/12/2026 | — | Número de grupos | k = 5. A silhueta é baixa e quase plana de 3 a 10 (0,22–0,24), então não há k "natural"; k=4 tem silhueta um pouco maior (0,238) mas junta os regulares do app indoor e ao ar livre num grupo só. Com k=5 os grupos de k=4 se mantêm e só esse se divide em dois, que pedem conteúdo diferente. Estável: ARI ≥ 0,998 entre 20 sementes e ≥ 0,989 em subamostras de 80% | utilidade para a ação + estabilidade | 14.016 em 5 grupos (1.712 a 3.756) | Fernando (com Claude) |
| 05/12/2026 | — | Nomes dos segmentos | Regra fixa sobre os centróides (maior % relógio, maior tendência, maior recência, e ar livre × indoor nos dois restantes), para o nome não depender da numeração do K-Means | centróides padronizados | — | Fernando (com Claude) |
| 05/12/2026 | eventos_assinatura.csv, assinaturas.csv | Ler o risco sem usar o futuro | Churn só entra depois da segmentação. (a) Sinal de saída em 30/09: último evento é renovação desligada ou cancelamento no site. (b) Churn real: mesmo modelo aplicado ao retrato de 31/07 (uso de mai–jul) e saída = `data_fim` entre 01/08 e 29/09 | tudo antes do corte | 14.032 pagantes em 31/07; 1.469 saídas (10,5%) | Fernando (com Claude) |

## Fase 4 · modelo de churn (notebooks/04_modelo_churn.ipynb, src/retratos_churn.py)

| Data | Arquivo | Problema | Decisão | Critério | Linhas afetadas | Quem |
|------|---------|----------|---------|----------|-----------------|------|
| 05/12/2026 | assinaturas.csv | Situação de cada pagante em datas passadas | Reconstruir por `inicio` e `data_fim`: cada usuário tem uma única assinatura (nenhum volta a assinar), e o churn mensal calculado assim bate com o enunciado (abr: 1.154/14.237 = 8,1%; set: 714/14.319 = 5,0%) | `inicio` ≤ t e (`data_fim` vazia ou > t); rótulo = `data_fim` em (t, t+60] | 14.237 (31/03) a 14.032 (31/07) por retrato | Fernando (com Claude) |
| 05/12/2026 | atividades.parquet | Treinos começam em 01/01/2026; o plano previa retratos desde 31/01 | Primeiro retrato em 31/03 (90 dias completos). Treino: 31/03, 30/04, 31/05; validação: 31/07; 30/06 fora da validação porque o rótulo invadiria a janela | janela de 90 dias + rótulo de 60 dias antes do retrato de validação | 3 retratos de treino em vez de 5 | Fernando (com Claude) |
| 05/12/2026 | eventos_assinatura.csv | Renovação desligada quase revela a resposta (98% saem quando o vencimento cai na janela) | Separar em 3 grupos por regra: A (desligou e vence em 60 dias), B (renovação ligada e vence em 60 dias), C (anual que só renova depois). A e C recebem a taxa observada; o modelo é treinado só no grupo B, onde a prevenção é possível | último evento entre ligar/desligar até t; aniversário do anual | B = 45% das linhas e 58% das saídas | Fernando (com Claude) |
| 05/12/2026 | — | Logística × XGBoost | Regressão logística (C = 0,1). XGBoost empata na AUC (0,67–0,68), perde em PR-AUC e captura, e explica pior | teste interno 31/03+30/04 → 31/05, sem tocar na validação | — | Fernando (com Claude) |
| 05/12/2026 | usuarios.csv | Idade e sexo | Fora do modelo; servem só para descrever (variam pouco entre segmentos e complicam a explicação) | decisão do plano aprovado | — | Fernando (com Claude) |
| 05/12/2026 | pesquisa_saida.csv, feed (texto), heatmaps | Fontes com viés ou que pedem IA | Fora do modelo nesta fase: a pesquisa só tem quem já saiu (~10% de resposta); texto e imagem ficam para a fase de IA | — | — | Fernando (com Claude) |
| 05/12/2026 | onboarding.csv | Motivação de quem não era pagante em 30/09 | Mesma regra da Fase 2 aplicada a todos os assinantes; a 2ª passada por semelhança usa as frases de todos. Em 30/09 bate com a Fase 2 em 99,99% | dicionário e difflib da Fase 2 | 1 pagante muda de categoria | Fernando (com Claude) |
| 05/12/2026 | campanha_ago26.csv | A campanha de 10/08 cai na janela dos retratos de 30/06 e 31/07 | No modelo final, tirar os contatados (desafio, cupom, conteúdo) desses dois retratos; manter o controle e quem saiu antes de 10/08 (fora do sorteio) com peso 0,253 (fração do controle) | grupo da campanha | 19.876 linhas retiradas; 1.437 com peso | Fernando (com Claude) |
| 05/12/2026 | — | O modelo superestima o nível do churn (o churn cai ao longo de 2026) | Ajustar só o intercepto para que o grupo B de 31/07 sem contato (controle + saídas antes de 10/08, ponderado) tenha média prevista igual à real (13,7%). A ordenação não muda | churn "sem ação" mais recente antes do corte | ajuste de −0,151 no logit | Fernando (com Claude) |

## Fase 5 · campanha de 10/08 (notebooks/05_campanha_e_roi.ipynb)

| Data | Arquivo | Problema | Decisão | Critério | Linhas afetadas | Quem |
|------|---------|----------|---------|----------|-----------------|------|
| 12/12/2026 | campanha_ago26.csv | O subgrupo de cada pessoa não pode depender da mensagem | Medir perfil, grupo A/B/C e risco em 09/08, véspera do envio | `retrato(2026-08-09)` | 14.072 dos 14.120 sorteados | Bernardo (com Claude) |
| 12/12/2026 | campanha_ago26.csv | Quem começou a pagar em 10/08 não tem histórico | Deixar fora da análise | sem retrato em 09/08 | −48 | Bernardo (com Claude) |
| 12/12/2026 | assinaturas.csv, eventos_assinatura.csv | Em 51 dias o anual quase não sai, mesmo tendo decidido | Dois desfechos: **saiu** (`data_fim` de 10/08 a 30/09) como principal e **em saída** (saiu ou renovação desligada em 30/09) como secundário, só para quem estava com a renovação ligada | churn do case + sinal antecipado | 11.719 com renovação ligada | Bernardo (com Claude) |
| 12/12/2026 | campanha_ago26.csv | Três mensagens contra um controle | IC 95% de Newcombe e correção de Holm no resultado geral; recortes tratados como exploratórios | 87 comparações em recortes | — | Bernardo (com Claude) |
| 12/12/2026 | pagamentos.csv | Nenhuma cobrança com 30% de desconto no grupo cupom depois do envio | No ROI, supor o custo cheio do desconto (premissa conservadora, a confirmar pelo grupo) | cobranças de R$ 27,93 = 0 | 0 cobranças | Bernardo (com Claude) |
| 12/12/2026 | saidas/scores_20260930.parquet | Cobrança recusada dá risco de 99% e pede outra ação | Trilha de recuperação de pagamento, fora da fila de mensagem | `carencia_90d` = 1 no grupo B de 30/09 | 23 | Bernardo (com Claude) |
| 12/12/2026 | campanha_ago26.csv | A mensagem piorou ou não mostrou efeito em parte da base | **Proposta:** não contatar "Sem treino na janela" e "Afastando-se" (este com intervalo cruzando zero) | efeito na campanha por segmento | 389 no grupo B (1 deles em carência, vai para a trilha de pagamento) | Bernardo (com Claude), a confirmar pelo grupo |
| 12/12/2026 | — | Valor de segurar um assinante é premissa | Calcular dois horizontes (6 meses com 6,6% de perda ao mês, e LTV) e usar o efeito relativo médio do grupo B | premissas.md + campanha | 6.517 elegíveis | Bernardo (com Claude), a confirmar pelo grupo |
| 12/12/2026 | saidas/scores_20260930.parquet | Corte da camada de alto toque no grupo B | **Top 10% dos elegíveis**, metade CS e metade controle; todos os elegíveis recebem o desafio. Descartado: top 20% (mede o efeito com mais folga, mas passa o limite de 600 atendimentos do CS e tem menos precisão) | precisão 28% e recall 22% no controle de 31/07; capacidade do CS | 652 no teste (326 por braço) | Bernardo |
| 12/12/2026 | eventos_assinatura.csv | A reversão no cancelamento (aposta A) nunca foi testada com oferta | Tratar a taxa como hipótese (5%, 10%, 15%) e calcular o ponto de empate com B | empate em +10 p.p.; religa espontânea de 5,0% (abr–jun) | 2.455 no alcance de 60 dias | Bernardo (com Claude) |
| 12/12/2026 | — | Qual aposta recomendar | **B como base e A como teste barato** (pausa na tela do site e push no intervalo da loja, metade em controle). Descartado: somente B; somente A | B tem efeito medido em sorteio; A precisaria de +10 p.p. de reversão, nunca testados, para empatar | B: 6.517; A: ~2.455 no alcance | Bernardo |
| 12/12/2026 | — | Medir o efeito em novembro e dezembro exige um grupo sem mensagem | **Proposta:** 10% do grupo B elegível sem mensagem | custa R$ 4 mil a R$ 5 mil do ganho realista | cerca de 650 | Bernardo (com Claude), a confirmar pelo grupo |
| 12/12/2026 | — | Custos e efeitos sem medição | Premissas: CS +5 p.p. e pausa +5% no realista (0 no pessimista); IA a US$ 2 e US$ 10 por milhão de tokens; R$ 500 por mês de infraestrutura | planilha `relatorios/fase5_roi.xlsx` | — | Bernardo (com Claude), a confirmar pelo grupo |
| 12/12/2026 | — | Plano, controle, hipóteses e custos da Fase 5 estavam como proposta | **Aprovados pelo grupo:** desafio + teste de CS + teste de pausa; 10% sem mensagem (descartados 20% e nenhum); CS +5 p.p. e pausa +5% no realista (descartado zerar); R$ 116 de IA e R$ 500 por mês de infraestrutura até haver medição | resposta do grupo | 652 sem mensagem | Grupo 04 (respondido por Bernardo) |
| 12/12/2026 | saidas/fila_retencao_20260930.parquet | O controle de 10% não podia se misturar com o teste do CS | Sortear o controle fora do top 10% | semente 42 | 5.865 desafio, 652 sem mensagem | Bernardo (com Claude) |
| 12/12/2026 | — | Base dos "três clientes reais" do deck | Base da Vitaliza. Descartado: `gym_churn_us.csv` (o modelo não pontua esse arquivo) | resposta do grupo | 3 exemplos | Grupo 04 (respondido por Bernardo) |

## Fase 6 · Comunicação de retenção (12/12/2026)

- Adotar a fila da Frente 2 em 30/09, sem alterar o corte. Dos 6.928 registros do grupo B, preservar 23 em pagamento e 388 sem contato. As junções por ID e segmento conservaram todas as linhas esperadas. Nenhuma imputação ou correção de dados.
- Seguir o PR #10 e reservar 652 dos 6.517 elegíveis sem mensagem, fora do alto toque. Dos 5.865 com desafio, manter os 652 do teste de CS com texto comum. Nos demais 5.213, sortear por segmento e faixa de risco para comparar convite padrão e contextualizado sem confundir o efeito do atendimento. A alocação é proposta, sem envios ou resultados observados.
- Gerar por perfil agregado com no mínimo 20 pessoas. Usar hipóteses editoriais e tom definido pelo risco. Excluir identificadores e sinais individuais. Uma recompensa inventada no piloto motivou filtros e revisão editorial antes do uso.
- Medir tokens com API local e separar pilotos, tentativas e custo de infraestrutura. Os exemplos brutos são evidências de geração, sem autorização de disparo. Ver [método e limitações](relatorios/fase6_genai_comunicacao.md).
- Estratégia A (pausa), complemento da issue #4. Simular o evento com o grupo A do corte de setembro e testar a divisão 1:1 por canal. Por prudência, manter as exclusões de segmento e carência da Frente 2. Dos 702, restam 195 para o ensaio, sem interseção com B. A previsão de alcance da fase 5 permanece separada e requer validação dos critérios pelo grupo.
- Separar o custo da pausa do desafio e descartar a primeira rodada de pausa na revisão editorial por sugerir economia sem evidência. Nenhum disparo ou alteração nas premissas financeiras.

## Frente 4 · Board Deck e relatório final (src/board_deck_*.py)

| Data | Arquivo | Problema | Decisão | Critério | Linhas afetadas | Quem |
|------|---------|----------|---------|----------|-----------------|------|
| 15/12/2026 | assinaturas.csv | Perdas por mês no deck | Usar a média real de 2026 (924), não 6,6% × 14.753. **Proposta, a confirmar pelo grupo** | perdas = ativos no início do mês que terminaram nele | — | Bernardo (com Claude) |
| 15/12/2026 | atividades.parquet | 2.532 (grupo) x 2.517 (professor) com 1 a 4 treinos em setembro | Manter 2.532: o 2.517 corrige só o fuso, sem remover duplicatas | tabela em `relatorios/board_deck/numeros.md` | 15 pagantes de diferença | Bernardo (com Claude) |
| 15/12/2026 | campanha_efeito_recortes.parquet | Na base inteira o desafio não reduz a saída de forma significativa | Dizer no deck e no relatório que a política se apoia no grupo B, recorte exploratório | 11,4% x 7,6%, IC 1,8 a 5,9 | — | Bernardo (com Claude) |
| 15/12/2026 | segmentos e scores de 30/09 | Critério de valor dos segmentos | Margem líquida mensal em risco; taxa do canal aplicada à anuidade do site. **Proposta, a confirmar pelo grupo** | premissas.md | 14.753 pagantes | Bernardo (com Claude) |
