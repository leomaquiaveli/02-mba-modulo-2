# Análise das pendências do Anexo A

Este documento organiza a comparação das decisões pendentes ou com campos
de autoria ainda vazios no Anexo A. As alternativas abaixo não são aprovadas
automaticamente: o grupo deve confirmar fatos, nomes e eventuais alternativas
não registradas nos arquivos disponíveis.

**Separação de evidência:** o histórico comprovado nos artefatos inclui a
decisão registrada em 12/12 pelo top 10% e a comparação com o top 20%. A frase
de 24/11, o corte efetivamente defendido antes de 26/11 e a cronologia completa
da aula não foram recuperados. Trechos classificados como “reconstrução
metodológica” explicam o raciocínio atual e não devem ser apresentados como
fala, corte ou acontecimento histórico.

## 1. Medição do uso de treino

### Pendência/metodologia

Definir a fonte e a janela usadas para medir o treino dos assinantes.

**Forma da decisão:** decisão coletiva do grupo. Foram apresentadas opções
para que a escolha da melhor metodologia fosse feita por comparação objetiva:
metodologia, cobertura das fontes, estabilidade da janela e qualidade para a
segmentação.

### Alternativa A — escolhida

Usar `atividades.parquet`, considerar todas as origens (app e relógios),
deduplicar registros e usar uma janela de 90 dias (jul–set/2026).

**Por que foi escolhida**

- Conta treinos de diferentes fontes, em vez de tratar usuários com relógio
  como menos ativos;
- permite uma visão mais estável do comportamento do que um único mês;
- a correção do horário do Garmin preservou os usuários e removed o deslocamento
  do horário, sem incluir treino após o corte;
- a evidência registrada no Anexo A mostra que `uso_mensal.csv` soma 97.928
  treinos em setembro, enquanto a base consolidada com todas as origens soma
  139.393.

### Alternativa B

Usar `uso_mensal.csv`, que conta principalmente o app.

**Por que foi considerada**

- É uma tabela agregada mensal já disponível e poderia simplificar a preparação;
- pode ser útil como conferência do uso registrado pelo app.

**Por que não foi melhor que A**

- Deixa de fora treinos de relógio e pode subestimar usuários;
- o Anexo registra concentração desse problema em grupos formados por
  frequência;
- não representa a atividade completa que a segmentação precisa medir.

### Alternativa C

Usar a mesma metodologia completa, mas uma janela de um mês.

**Por que foi considerada**

- É mais simples e reproduz diretamente uma fotografia mensal;
- exige menos histórico e pode acompanhar variação recente.

**Por que não foi melhor que A**

- Um mês pode tornar um usuário inativo por férias, viagem ou atraso pontual;
- a janela curta aumenta a sensibilidade a sazonalidade e eventos do período;
- a metodologia escolhida oferece uma leitura de 90 dias e ainda pode ser
  comparada mês a mês.

**Campo pendente**

O grupo decidiu coletivamente estruturar e comparar as alternativas antes da
escolha. Caso o Anexo A precise registrar defesa individual de cada opção,
identificar quem especificamente defendeu a Alternativa B e/ou a Alternativa C.
Os nomes não devem ser inferidos sem ata, chat ou confirmação dos integrantes.

## 2. Número de grupos da segmentação

### Pendência/metodologia

Definir o número e o método de segmentação dos pagantes.

**Forma da decisão:** decisão coletiva do grupo. Como na decisão anterior,
as opções foram apresentadas e comparadas para permitir uma escolha baseada
em métricas, estabilidade e utilidade de negócio.

### Alternativa A — escolhida

Usar K-Means com 5 grupos de comportamento e um sexto grupo de usuários sem
treino na janela, tratado por regra.

**Por que foi escolhida**

- A silhueta é quase plana entre números próximos de grupos;
- com k = 4, os regulares do app indoor e ao ar livre ficariam juntos;
- a divisão em 5 preserva diferenças comportamentais relevantes para desafios;
- o agrupamento foi considerado estável (ARI registrado ≥ 0,989);
- o grupo sem treino não deve ser forçado a um perfil baseado em centróides.

### Alternativa B

Usar k = 4.

**Por que foi considerada**

- A silhueta registrada era um pouco maior (0,238);
- menos grupos podem resultar em interpretação e operação mais simples.

**Por que não foi melhor que A**

- A diferença de silhueta não foi suficiente para superar a diferença de sentido
  de negócio;
- k = 4 juntaria perfis indoor e outdoor que o plano de retenção poderia tratar
  de forma diferente;
- simplicidade não é suficiente quando a redução do número de grupos esconde
  uma diferença acionável.

### Alternativa C

Incluir rede social como variável da segmentação.

**Por que foi considerada**

- Rede social pode representar ambiente de apoio e motivação;
- é uma variável potencialmente relevante para experiência e engajamento.

**Por que não foi melhor que A**

- O Anexo não a registra como parte da solução adotada;
- o conjunto escolhido já tinha base comportamental mais direta para a ação;
- antes de admitir a variável, seria necessário confirmar qualidade dos dados,
  cobertura e efeito na estabilidade;
- o registro disponível não demonstra ganho suficiente para justificar sua
  inclusão.

**Campo pendente**

O grupo decidiu coletivamente estruturar e comparar as alternativas. Caso o
Anexo A precise registrar defesa individual de cada opção, identificar quem
especificamente defendeu k = 4 e quem defendeu incluir rede social. Os nomes
não devem ser inferidos sem ata, chat ou confirmação dos integrantes.

## 4. Corte do atendimento humano

### Pendência/metodologia

Definir o tamanho da fila elegível para atendimento humano e registrar como o
grupo chegou ao corte.

### Alternativa A — escolhida

Atender o top 10% dos elegíveis do grupo B, cerca de 652 pessoas, com metade
para controle do desafio e metade para atendimento no teste proposto.

**Por que foi escolhida**

- mantém o atendimento humano dentro da capacidade registrada;
- o top 20% ultrapassaria o limite operacional tratado no Anexo;
- o corte foi ligado à precisão e recall observados na validação;
- a divisão permite testar o efeito incremental do CS contra o desafio;
- no corte atual, a validação registra precisão de 27,5% e recall de 21,6%.

### Alternativa B

Atender o top 20%, cerca de 1.303 pessoas.

**Defesa e reconsideração**

Ricardo Terzian defendeu esta alternativa. Ao verificar que ela ultrapassa o
limite de capacidade registrado para o atendimento humano, ele concordou com a
Alternativa A.

**Por que foi considerada**

- aumenta o recall, alcançando mais saídas elegíveis;
- mede o efeito em uma fila maior e pode aumentar aprendizado estatístico.

**Por que não foi melhor que A**

- ultrapassa o limite de capacidade registrado para atendimento;
- reduz a precisão para cerca de 23,2%;
- aumenta o recall para cerca de 36,3%, mas troca alcance por mais contatos de
  menor precisão e maior custo;
- a escolha atual priorizou um teste factível e o custo operacional do CS.

### Alternativa C

Manter ou recalibrar um corte anterior não recuperado.

**Por que foi considerada**

- o guia exige registrar o corte anterior e a frase defendida pelo grupo;
- o corte pré-aula pode refletir uma calibração, hipótese ou preferência anterior
  do grupo.

**Por que não pode ser comparada com segurança agora**

- o valor do corte anterior não foi recuperado dos arquivos disponíveis;
- a frase exata de 24/11 não foi recuperada;
- não há registro suficiente para explicar o que mudou em 26/11;
- atribuir top 20%, outra fração ou uma mudança de opinião por inferência criaria
  inconsistência entre histórico e reconstrução metodológica.

**Campos pendentes**

- corte defendido antes de 26/11;
- frase de 24/11;
- integrante que defendeu o corte anterior;
- resultado da calibração de 26/11;
- síntese de o que mudou e por quê.

## 6. Desafio sem desconto versus cupom

### Pendência/metodologia

Definir a oferta principal para o grupo elegível.

### Alternativa A — escolhida

Usar desafio sem desconto.

**Por que foi escolhida**

- gera contato e engajamento sem conceder benefício financeiro automaticamente;
- evita custo de desconto em usuários que poderiam ficar sem ação;
- no teste registrado, o desafio manteve efeito positivo no desfecho observado;
- o ganho líquido foi considerado mais favorável do que a opção de cupom no
  top 10%;
- todos os custos e premissas precisam continuar visíveis na planilha.

### Alternativa B

Oferecer cupom no top 10%.

**Defesa e reconsideração**

Todos os integrantes defenderam o cupom no top 10% como alternativa a ser
avaliada. Após comparar o efeito com o custo e o ganho líquido, todos
concordaram que o resultado financeiro não era atrativo o suficiente e seguiram
com a Alternativa A.

**Por que foi considerada**

- o cupom reduziu a saída observada em B para 6,4%, contra 7,6% com desafio;
- pode ser uma oferta direta e compreensível para o usuário.

**Por que não foi melhor que A**

- o benefício também seria dado a quem ficaria de qualquer jeito;
- o ganho líquido registrado cai de R$ 44,1 mil para R$ 24,2 mil no top 10%;
- a comparação precisa considerar custo e efeito incremental, não apenas redução
  absoluta da saída.

### Alternativa C

Oferecer cupom para todos os elegíveis.

**Defesa e reconsideração**

Ninguém defendeu especificamente esta alternativa. Ela foi mantida no conjunto
de opções para enriquecer a comparação e verificar o impacto de ampliar o
alcance da oferta.

**Por que foi considerada**

- poderia aumentar o alcance da oferta;
- simplificaria a elegibilidade e a operação.

**Por que não foi melhor que A**

- custaria cerca de R$ 226,5 mil, acima do teto registrado;
- diluiria o investimento em pessoas que não precisam de desconto;
- não apresenta o mesmo controle de custo da alternativa escolhida.

Como não houve defesa individual dessa alternativa, ela funciona como cenário
comparativo amplo, não como uma proposta defendida por um integrante específico.

## 7. Exclusão de segmentos de alto risco da intervenção

### Pendência/metodologia

Definir quais grupos devem ficar fora do contato na campanha.

### Alternativa A — escolhida

Não contatar “Sem treino na janela” nem “Afastando-se”.

**Por que foi escolhida**

- no grupo sem treino, o sinal de saída subiu de 9% no controle para
  32%–36% com mensagem, sugerindo possível dano;
- em “Afastando-se”, o intervalo registrado cruza zero;
- a evidência não sustenta expansão nesses grupos;
- a decisão reduz o risco de acordar ou prejudicar usuários em subgrupos com
  resposta incerta.

### Alternativa B

Contatar todo o risco alto, incluindo “Sem treino na janela” e “Afastando-se”.

**Defesa e reconsideração**

Nenhum integrante defendeu contatar os grupos classificados como “sleeping
dogs”. O grupo considerou medir o potencial de perda desse tipo de atividade
como uma ação interessante para estimar o impacto e fazer a gestão de risco,
mas não como uma recomendação de contato imediato.

**Por que foi considerada**

- poderia aumentar o alcance e poderia incluir usuários que poderiam ser retidos;
- medir o efeito em um ambiente controlado poderia ajudar a estimar o potencial
  de impacto e dano;
- uma regra única de alto risco seria mais simples de operar.

**Por que não foi melhor que A**

- o possível dano observado no grupo sem treino impede tratar “risco” como
  sinônimo automático de benefício;
- em “Afastando-se”, a incerteza não permite afirmar que o contato ajuda;
- o custo de uma campanha com efeito negativo ou inconclusivo pode superar o
  ganho;
- a alternativa escolhida prefere aprender e proteger antes da expansão.

Como nenhum integrante defendeu o contato direto desses grupos, a alternativa
não possui defensor individual. Qualquer experimentação futura deve ser tratada
como teste de impacto/risco, com controle e critérios de suspensão, não como
expansão automática da campanha.

## Próximo preenchimento necessário

Os conteúdos das alternativas podem ser usados como rascunho, mas os campos
abaixo dependem de confirmação humana:

- nomes dos defensores das alternativas 1, 2, 6 e 7;
- corte anterior à aula de 26/11;
- frase exata de 24/11;
- integrante que defendeu o corte anterior;
- resultado da calibração de 26/11 e o que mudou;
- confirmação de que o grupo aceita a redação das comparações.
