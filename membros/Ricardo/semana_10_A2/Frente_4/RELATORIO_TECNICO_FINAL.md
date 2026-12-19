# Vitaliza | Relatório técnico de retenção

Grupo 04 · MBA Inteli · Módulo 2 · Corte em 30/09/2026

## Decisão para o Conselho

Recomendamos testar um desafio sem desconto enquanto a renovação está ligada. Oferecer pausa no cancelamento em um experimento separado. A autorização solicitada cobre R$ 7,1 mil em 60 dias. O cenário central estima ganho líquido de R$ 46,8 mil em seis meses. Se apenas o desafio funcionar como previsto, restam R$ 32,7 mil após todos os custos. As duas estimativas dependem da repetição do efeito de uma única campanha.

[Apresentação ao Conselho](board.html) · [Planilha com fórmulas](fase5_roi.xlsx) · [Anexo A, diário de decisões](anexo_A_diario_decisoes.md) · [Anexo B, uso de IA](anexo_B_uso_de_ia.md)

## 1. Diagnóstico e unidade de análise

O churn mensal divide perdas no mês por ativos no início. A média subiu de 5,6% em 2025 para 6,6% entre janeiro e setembro de 2026. Em média, foram 924 perdas por mês de janeiro a setembro de 2026. Ao CAC médio de R$ 118, a reposição hipotética custa R$ 109.032 por mês. Essa conta não entra no ROI. As lojas concentram 70,2% da cobrança e limitam o acesso à tela de cancelamento.

Fontes disponíveis no projeto: [premissas, seções 1 e 3](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/documentos/enunciado_e_guias/premissas.md), [guia V1](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/documentos/enunciado_e_guias/Passo_a_passo_Board_Deck_Vitaliza_Artefato_2_v1.pdf) e [notebook 02, contrato](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/notebooks/02_exploracao_assinantes.ipynb).

A [fase 1](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/relatorios/fase1_preparacao_resumo.md) mede o treino com todas as origens, porque o agregado mensal (`uso_mensal.csv`) conta só o aplicativo e omite os treinos de relógio. O [notebook 01](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/notebooks/01_preparacao_uso_e_base.ipynb) recompôs atividades de julho a setembro, ajustou horários para Brasília e preservou os pagantes sem treino. A situação histórica vem de eventos de assinatura. O retrato exportado em outubro não reconstrói o passado. Os critérios estão em [decisões](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/decisoes.md).

**Por que o churn subiu em 2026.** O [notebook 02](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/develop/notebooks/02_exploracao_assinantes.ipynb), § 8, reconstrói o churn mês a mês com `inicio` e `data_fim` e bate com o enunciado: 8.540 ativos em janeiro de 2025 e 1.154 perdas sobre 14.237 ativos em abril de 2026. Quatro hipóteses foram testadas com decomposição entre taxa e composição.

| Hipótese | Resultado | Leitura |
|---|---|---|
| Composição da base | efeito de −0,20 p.p. por plano e −0,05 por tempo de casa | descartada: a alta vem da taxa de cada grupo |
| Canal de pagamento | loja +1,0 p.p.; site +1,1 p.p. | descartada como explicação |
| Plano e reajuste de 01/03 | mensal +1,9 p.p.; anual +0,6 p.p.; pico de 14,8% em abril em quem pagava R$ 34,90 | compatível, mas o mensal já subira em janeiro (11,0%) e quem entrou depois do reajuste também sai muito |
| Tempo de casa | menos de 3 meses +2,1 p.p.; 3 a 12 meses +1,8 p.p.; 12 meses ou mais −0,6 p.p. | sustentada: a perda de hábito está nos assinantes recentes |

Cruzamento aponta suspeitos, não prova causa. Sem um grupo que não tenha tido reajuste, não é possível separar o efeito do preço do efeito da safra.

## 2. Quem cancela e quanto representa

O [notebook 03](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/notebooks/03_segmentacao_kmeans.ipynb), células 19 e 27 por índice iniciado em zero, distingue perfil no corte e saídas históricas. Dos 14.753 pagantes, 737 ficaram sem treino. Os outros 14.016 formam cinco grupos por K-Means. Frequência, duração, regularidade, tendência, recência, ambiente, relógio e sessões passam por tratamento de extremos, log quando assimétricas e padronização. Com quatro grupos, o aplicativo reunia treino interno e externo. A quinta divisão permite adaptar o desafio. O sexto segmento segue uma regra de ausência de treino.

| Segmento | Pagantes em setembro | Mensais | Preço equivalente por mês | Churn histórico em 60 dias | Saídas históricas |
|---|---:|---:|---:|---:|---:|
| Afastando-se | 2.246 | 13,0% | R$ 26,93 | 20,6% | 484 |
| Sem treino | 737 | 0,4% | R$ 25,05 | 19,0% | 144 |
| Recém-chegados | 1.718 | 55,9% | R$ 33,33 | 9,7% | 116 |
| App ao ar livre | 3.540 | 48,2% | R$ 32,18 | 8,0% | 276 |
| Relógio | 3.756 | 51,0% | R$ 32,59 | 7,6% | 279 |
| App indoor | 2.756 | 50,8% | R$ 32,57 | 6,5% | 170 |

Estimativa própria de valor por assinante com os preços do enunciado e a fração mensal m da célula 19. Calculamos m × 39,90 + (1 − m) × 299,90 / 12. A média usa percentuais arredondados e ignora cupons, taxas e custos. A planilha de retorno usa margens específicas. As 1.469 saídas pertencem à coorte de 31/07 acompanhada até 29/09. Multiplicar o churn pela base de setembro misturaria coortes.

Os regulares do relógio registram 10,3 treinos mensais e só 11 sessões no app em 90 dias. Abrir pouco o app não basta para diagnosticar abandono: o sinal certo é treino registrado por qualquer origem.

## 3. Risco, corte e capacidade

O [notebook 04](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/notebooks/04_modelo_churn.ipynb) treinou a regressão logística com retratos de março a maio, validou em 31/07 e pontuou em 30/09 para prever até 29/11. A janela de validação inclui a campanha de agosto. A [tabela de validação](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/relatorios/fase4_modelo_resumo.md) separa A, com renovação desligada e vencimento próximo, B, com renovação ligada e vencimento na janela, e C, com vencimento posterior. As regras contratuais explicam parte da AUC de 0,93 na base total. Em B, a AUC é 0,68 e o décimo superior captura 26% das saídas.

O modelo do grupo B foi escolhido seguindo a ordem do enunciado: regressão logística como referência, árvore de decisão, bagging (random forest) e boosting (XGBoost). Todos foram treinados em 31/03 e 30/04 e testados em 31/05 ([notebook 04](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/develop/notebooks/04_modelo_churn.ipynb), célula 12).

| Modelo | AUC | PR-AUC | Captura no top 10% |
|---|---:|---:|---:|
| Logística, C = 0,1 (escolhido) | 0,674 | 0,327 | 22,8% |
| Árvore de decisão, profundidade 5 | 0,622 | 0,230 | 18,7% |
| Random forest, 500 árvores, profundidade 10 | 0,669 | 0,302 | 22,8% |
| XGBoost, 400 árvores, profundidade 4 | 0,674 | 0,302 | 22,7% |

Combinar centenas de árvores não supera a logística, que também se explica melhor ao Conselho. A árvore de profundidade 3 serve para ler as regras: com mais de 14 dias sem treinar e frequência em queda, 63% saíram em 60 dias (107 pessoas). Com até 7 dias sem treinar, mais de 6 meses de casa e frequência estável, 11% (5.463 pessoas).

Após as exclusões de campanha, vale a tabela do [notebook 05](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/notebooks/05_campanha_e_roi.ipynb), § 7.4, célula 29. As métricas são de validação e os volumes são de setembro.

| Fração elegível | Corte aproximado | Precisão | Recall | Pessoas |
|---|---:|---:|---:|---:|
| 10% | 21,8% | 27,5% | 21,6% | 652 |
| 20% | 17,6% | 23,2% | 36,3% | 1.303 |

Dobrar a fila alcançaria mais 14,7 pontos percentuais das saídas, com menor precisão. O teste de atendimento limita o custo enquanto seu efeito é incerto. A cada 100 selecionados no décimo superior, cerca de 28 saíram na validação. A cada 100 saídas elegíveis, a fila identificou cerca de 22. Essa interpretação deriva da tabela e não reproduz o chat da aula.

## 4. Ação, teste e limites

O notebook 05, §§ 4 a 8, acompanha por 51 dias a campanha sorteada em 10/08. Em B, saíram 11,4% no controle, 7,6% com desafio, 6,4% com cupom e 8,9% com conteúdo. A redução do desafio foi de 3,8 pontos ou cerca de 33% relativos. O cupom não cobriu o custo adicional sob a premissa de desconto cheio. Entre os sem treino, sair ou desligar a renovação passou de 9% para 32% a 36% com mensagem. Esse desfecho combinado difere da saída efetiva. Excluir também quem se afasta é uma precaução. Não há efeito confiável por segmento.

- **B.** Recalcular risco e elegibilidade antes da execução. A base de setembro soma 990 novos, 1.882 do app ao ar livre, 1.545 indoor e 2.100 de relógio (aba Base). Dos 6.517, sortear 652 fora do topo para não receber mensagem. Entre os 5.865 com desafio, os 652 do topo se dividem igualmente entre desafio isolado e desafio com atendimento. Comparar o desafio apenas fora do topo e o atendimento apenas dentro dele.
- **A.** A projeção contratual deixa 231 dos 702 da fila inicial ainda ativos em 01/11. Testar pausa no fluxo de novos desligamentos com metade em controle. O site permite oferta em tela. Nas lojas, usar push após o aviso. Separar os 23 casos de cobrança recusada para recuperação de pagamento ([resumo da fase 5](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/relatorios/fase5_roi_resumo.md), § 1).
- **Mensuração proposta.** Registrar o sorteio e comparar por grupo de origem. Medir saídas por pessoa alocada no mesmo horizonte, desligamentos, reversões e custo. Estimar intervalos de confiança para diferenças de proporções. Se a amostra não distinguir benefício de dano, adiar a expansão. Reavaliar anuais no vencimento.

## 5. Viabilidade e governança

Notebook 05, §§ 9.1 a 9.5, células 47 e 49 e abas Cenarios e Sensibilidade. A campanha de novembro e dezembro custa R$ 7.055 pelos componentes arredondados. São 326 atendimentos a R$ 18, R$ 1.000 de infraestrutura, R$ 116 de IA e R$ 71 de envios. Mesmo concentrado em um mês, o total fica abaixo de R$ 40 mil.

| Cenário | Saídas evitadas | Valor preservado em seis meses | Ganho líquido | ROI líquido | Retorno |
|---|---:|---:|---:|---:|---:|
| Pessimista | 113 | R$ 18,4 mil | R$ 11,3 mil | 1,6× | 2 meses |
| Realista | 321 | R$ 53,9 mil | R$ 46,8 mil | 6,6× | 1 mês |
| Otimista | 530 | R$ 89,5 mil | R$ 82,4 mil | 11,7× | 1 mês |

O ROI divide ganho líquido pelo custo. A projeção central soma R$ 39.751,60 de desafio, R$ 2.682,90 de atendimento e R$ 11.431,70 de pausa, com arredondamento. Os dois últimos dependem de hipóteses de redução de 5 pontos e recuperação de 5%, respectivamente. Sem ambos, o desafio cobre todo o custo a partir de 5,9% de redução relativa. Com horizonte de três ou doze meses, o ganho calculado varia de R$ 26.927 a R$ 76.213 (§ 9.3).

A [fase 6](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/relatorios/fase6_genai_comunicacao.md) documenta o [notebook 06](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/notebooks/06_genai_briefing_retencao.ipynb). O Qwen local consumiu 3.409 tokens no desafio e 620 na pausa, sem tarifa de API. A reserva de produção considera geração por contato. O teste reutiliza peças e ainda exige medir processamento, energia e revisão. A [saída original](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/relatorios/exemplos_genai/mensagens_geradas.json) inclui “Participe do Desafio Vitaliza!”. Revisar promessas de funcionalidades e comunidade antes de enviar.

**Limite declarado: texto e imagem como variáveis (objetivo 5 do enunciado).** Usamos IA generativa para **escrever** as mensagens, mas não para **extrair** variáveis de texto e imagem. A motivação declarada no onboarding entrou no modelo por uma regra de palavras-chave (notebook 02, § 2), com 30,1% sem resposta útil. Os mapas de calor foram lidos por contagem de pixels e não melhoraram a regressão logística: AUC de 0,687 sem e 0,686 com mapas, em 6.003 pessoas com mapa no retrato de 31/07 (relatorios/teste_mapas.md). Não testamos a leitura por IA, conferida contra uma amostra rotulada à mão, nem o modelo com variáveis extraídas de texto por IA. Ficam como próximo passo, antes de qualquer gasto com extração em produção.

**Aplicativo web.** O app (pasta app/) executa o modelo de churn, mostra o risco e os motivos de cada assinante, aplica a regra de contato e gera a mensagem com o Claude Sonnet 5.5 a partir do segmento, do score e dos hábitos da pessoa, sem nome, identificador ou pagamento. Filtros automáticos e revisão humana antecedem qualquer envio. Uma mensagem medida em 18/12 custou US$ 0,003. Sem chave de API, o app mostra mensagens gravadas.

**Hipóteses de causa por segmento.** Não sabemos a causa principal de saída. Há uma pista testável: com menos de 6 meses de casa, quem citou no cadastro um evento (prova, viagem) saiu 32,9% em 60 dias, contra 21,1% dos demais. Isso explica cerca de 6% das saídas do grupo que renova e não prova causa. A pesquisa de saída só levanta hipóteses: 6% de quem saiu respondeu, e nenhum pelas lojas (relatorios/causas_por_segmento.md).

O slide 6 operacionaliza os gatilhos do [resumo da fase 5](https://github.com/leomaquiaveli/02-mba-modulo-2/blob/8422053/relatorios/fase5_roi_resumo.md), §§ 3 e 6. Na semana 2, suspender contatos prejudiciais e medir IA. Na 6, encerrar pausa sem aumento da reversão. Na 8, revisar o desafio abaixo de 2 pontos de redução e comparar atendimento com controle. Na 10, conferir prazo de retorno e impedir expansão do atendimento abaixo de 11 pontos de redução, seu equilíbrio estimado.

## 6. Evidências para a revisão do grupo

A conferência usou resultados gravados nos notebooks e relatórios. Os notebooks 02, 04 e 05 foram executados de novo em 16/12, e os números do deck não mudaram. A reprodução integral depende dos dados privados e da execução sequencial dos notebooks 01 a 06. Os dados individuais ficam fora do repositório público.

O anexo do deck traz três clientes reais da fila de 30/09 (notebook 05, § 7.6), identificados pela posição na fila e sem identificador, com score, segmento, corte e ação. Traz também a mensagem que o app gerou para um deles, em chamada real à API, e o briefing que entrou no prompt.
