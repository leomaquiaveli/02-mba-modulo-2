# Correção · G04 · Case Vitaliza (entrega parcial, semana 5)

**Integrantes:** Bernardo Vieira Braz, Fernando Carvalho, Leonardo Maquiaveli, Marcelo Dumoncel Tagliari, Ricardo Terzian
**Entrega:** pasta no Google Drive com a apresentação da segmentação e o link para [github.com/leomaquiaveli/02-mba-modulo-2](https://github.com/leomaquiaveli/02-mba-modulo-2). O repositório foi avaliado como estava no prazo: branch `develop` de 08/11/2026 (a `main` ficou na versão de 26/10/2026). Os commits posteriores à entrega não foram considerados.
**Escopo avaliado:** preparação, análise exploratória e clusterização

| Critério | Conceito |
| --- | --- |
| 1.1 Ambiente e contribuição | Não atende |
| 1.2 Documento executivo | Atende parcialmente |
| 1.3 Documentação técnica | Não atende |
| 2.1 Conteúdo | Não atende |
| 2.2 Storytelling | Atende parcialmente |
| 2.3 Conexão com o módulo | Atende parcialmente |
| 3.1 Limpeza e preparação dos dados | Atende parcialmente |
| 3.2 Análise exploratória de dados | Atende parcialmente |
| 3.3 Técnicas de segmentação | Não atende |
| 3.4 Caracterização dos segmentos e contexto de negócio | Não atende |
| 3.5 Interpretação dos resultados e insights | Não atende |

---

## 1. Formato e organização

### 1.1 Ambiente e contribuição (Não atende)

O ambiente não atende por três motivos. A estrutura está certa, com pastas de papel definido (documentos, código, relatórios, artefatos por trilha e um espaço por integrante), dependências declaradas e scripts com caminhos relativos, o que permitiria rodar em outra máquina o que estivesse versionado.

1. A análise não está no repositório. A segmentação, os cruzamentos e os números da apresentação saíram de consultas feitas pelo agente do BigQuery, e nenhuma delas foi versionada. Sem elas, ninguém consegue refazer ou conferir os números da entrega. Também não há arquivo de contexto para o agente nem registro de decisões, e a branch com o trabalho mais recente nunca foi integrada à `main`.
2. O repositório guarda o que não deveria. A base bruta completa está num repositório público, embora o primeiro commit anuncie que os dados ficariam fora do Git, e um relatório traz o caminho absoluto da máquina de quem o gerou. Com isso, os dados do case ficam abertos a qualquer pessoa. Há ainda dezenas de guias sobre o case e um README de 800 linhas, que dificultam achar o trabalho do grupo.
3. O trabalho foi feito por um integrante com o agente, sem divisão de frentes nem revisão, como mostra a tabela.

| Integrante | Commits | Linhas adicionadas | PRs abertos | Revisões em PRs de colegas | Período | Outros registros |
| --- | ---: | ---: | --- | --- | --- | --- |
| Leonardo | 12 | 12.681, sem contar a base bruta | 0 | 0 | 26/10; 07 e 08/11 | Criou o repositório, os guias, os playbooks e os artefatos |
| Ricardo | 2 (notas de estudo) | 121 | 0 | 0 | 09/11 | Montou a pasta do Drive e enviou a apresentação em 15/11 |
| Bernardo | 0 | 0 | 0 | 0 | sem registro | Criou uma branch própria em 09/11, sem commits |
| Marcelo | 0 | 0 | 0 | 0 | sem registro | Criou uma branch em 09/11, sem commits; enviou a resposta no AdaLove |
| Fernando | 0 | 0 | 0 | 0 | sem registro | Há uma branch com o nome dele, sem commits |

Em 26/10, dia em que o repositório foi criado, um único commit trouxe o README, os guias e os quatro artefatos do módulo (semanas 5 e 10), já com resultados. Em 07 e 08/11 vieram os playbooks, que pedem a cada integrante que refaça sozinho, com o agente do BigQuery, o caminho até esses artefatos. Os outros quatro integrantes só entraram como colaboradores em 09/11, e nenhum preencheu os artefatos na própria pasta, como o roteiro pedia. Não houve pull request nem revisão. O guia do grupo diz que os artefatos foram "revisados pelo grupo", mas não há rastro dessa revisão, e a apresentação enviada não diz quem a fez. Por isso, não é possível saber o que cada integrante fez nem se alguém além do autor conferiu os números.

**Para ajustar**
- Dividir as frentes entre os cinco, com um dono para cada parte e commits ao longo da etapa, em vez de cada um refazer sozinho o mesmo caminho.
- Revisar o PR do colega, com comentários, e integrar o trabalho na `main`.
- Versionar as consultas e o código que geram cada número e cada gráfico da entrega.
- Tirar a base bruta do Git e o caminho absoluto do relatório.
- Criar o arquivo de contexto do agente e um registro de decisões, e enxugar o README para que ele explique o projeto do grupo.

### 1.2 Documento executivo (Atende parcialmente)

O executivo atende em parte. O formato está certo, com três telas, títulos que dizem o achado, números com fonte e gráficos com leitura, o que permite à diretoria entender cada tela sem apoio. A história, porém, não atende ao que esta entrega pede, por três motivos.

1. Ela fala de quem vai cancelar, quando deveria apresentar quem são os assinantes. A renovação desligada é usada para escolher as variáveis, para separar os grupos e para fechar a apresentação com o risco em reais. O escopo desta entrega é a segmentação, e o churn fica para a etapa seguinte.
2. Os segmentos não aparecem como pessoas. Cada grupo é descrito pela frequência e pelo ambiente de treino, sem plano, canal de aquisição, tempo de casa ou objetivo declarado. Com isso, quem lê não consegue imaginar quem está em cada grupo nem o que oferecer a ele.
3. A recomendação principal está errada. Priorizar os Entusiastas Oscilantes depende de uma contagem de treinos que deixa de fora os do relógio, e mais de 70% desse grupo usa relógio. Contando todos os treinos de setembro, cerca de dois terços deles treinaram cinco vezes ou mais, então a maior parte do grupo não é oscilante (ver 3.1).

Além disso, uma das três telas é sobre a limpeza dos dados. Esse conteúdo interessa à equipe técnica e deveria estar na documentação, e não no material para a diretoria.

**Para ajustar**
- Abrir a apresentação pelo que a segmentação revela sobre os assinantes (quem são, como treinam, com que plano, canal e tempo de casa).
- Deixar o risco de saída como leitura adicional, depois do perfil dos grupos.
- Refazer os números da última tela depois de corrigir a contagem de treinos.
- Tirar a limpeza do executivo.

### 1.3 Documentação técnica (Não atende)

A documentação técnica não atende porque não registra o trabalho do grupo e traz afirmações que não correspondem ao repositório. Os documentos são guias sobre o case, roteiros para o agente e artefatos produzidos de uma vez, no primeiro dia, antes do trabalho do grupo. Quem lê não descobre o que o grupo decidiu, testou ou descartou. Como o texto não passou por uma revisão crítica, há quatro afirmações falsas, e cada uma faz o leitor confiar num resultado que não existe.

1. O `ARTEFATO_TECH_SEMANA5_A1.md` descreve uma clusterização com sete variáveis padronizadas, mas os grupos saíram de duas regras de corte, como a própria apresentação diz. O playbook do grupo aponta essa diferença e pede que se escreva o método de fato executado, e o documento não foi corrigido.
2. O mesmo documento traz as métricas de uma regressão logística que nenhum código do repositório produz.
3. O `src/02_pipeline_gemini_multimodal_crm.py` escreve métricas de modelo, custo e lucro como valores fixos no código, e esses valores aparecem como se fossem resultado.
4. Os artefatos aparecem como "revisados pelo grupo", e o primeiro commit anuncia que os dados ficariam fora do Git. Nenhuma das duas coisas aconteceu.

A única correção visível no histórico mostra o mesmo problema. A persona dos Atletas de Rua dizia que eles sincronizam relógio, a consulta mostrou que poucos têm relógio, e a frase foi trocada sem que ninguém investigasse o motivo. A investigação teria levado ao erro na contagem de treinos, que muda a segmentação (ver 3.1). Também não há registro de decisões, de alternativas descartadas nem do que deu errado, e o tom é de chat, com emojis, alertas e exclamações, o que não cabe num documento técnico.

**Para ajustar**
- Trocar os guias e os artefatos gerados por documentos que registrem o trabalho do grupo, com as decisões de limpeza (motivo e linhas afetadas), o método de segmentação de fato usado e o que ficou em aberto.
- Retirar o que não tem código ou consulta por trás.
- Corrigir as afirmações falsas.
- Fazer cada documento passar pela revisão de outro integrante antes de entrar.

---

## 2. Qualidade da entrega

### 2.1 Conteúdo (Não atende)

O conteúdo não atende por três motivos. Estão certos os números de referência. A base pagante de 30/09 foi reconciliada com o enunciado, a população de cada análise está dita, e a preparação tratou cortesias, registros posteriores ao corte e grafias, que mudariam as contagens.

1. A segmentação e o principal achado foram calculados sobre uma contagem de treinos que deixa de fora os treinos de relógio. Por isso, o tamanho dos grupos e a recomendação principal estão errados (ver 3.1).
2. Há afirmações sem evidência, como as métricas da regressão logística e os "persuadíveis comprovados no teste A/B". Nenhum código ou consulta do repositório produz esses resultados, então o leitor não tem como conferi-los.
3. A entrega trata do churn e da ação de CRM, que são da semana 10, e deixa incompleta a segmentação, que é o pedido desta etapa. Os fatos abaixo mostram isso.
   - No executivo, as três telas classificam os grupos pelo risco de saída e terminam em receita em risco e ação de CRM.
   - Os dois gráficos da apresentação são de renovação desligada.
   - Os resultados da semana 10 (regressão logística, efeito da campanha, política de contato e retorno em reais) estão no repositório desde o primeiro dia.
   - Dois terços do código são do pipeline da semana 10, e a segmentação não tem código.

**Para ajustar**
- Refazer a contagem de treinos com todas as origens e, a partir dela, os segmentos e os números do executivo.
- Seguir a ordem combinada, fazendo primeiro o básico e bem feito, na sequência da base, da exploração dos assinantes e dos segmentos.
- Tratar churn, efeito da campanha e valor como desdobramento, e só com o código que os produz.

### 2.2 Storytelling (Atende parcialmente)

O storytelling atende em parte. Está certo o encadeamento da apresentação, que vai das variáveis à regra, aos grupos e à ação, com títulos que dizem o achado, e quem lê acompanha o raciocínio de uma tela para a outra. A história, porém, tem três problemas.

1. Ela responde à pergunta de onde agir para reter, e a pergunta desta etapa é quem são os assinantes. Por isso, quem lê chega ao fim sem saber quem são as pessoas de cada grupo.
2. No repositório, a história não tem um começo. A entrega fica no meio de guias, trilhas e roteiros, e quem chega não encontra num só lugar o caminho que vai da base aos segmentos.
3. O executivo e a documentação técnica contam métodos diferentes para os mesmos quatro grupos. A apresentação descreve duas regras de corte, e o documento técnico descreve uma clusterização com variáveis padronizadas. O leitor não sabe qual dos dois foi feito.

**Para ajustar**
- Contar a entrega a partir da pergunta "quem são os assinantes da Vitaliza", da base à exploração e aos segmentos, com o risco como leitura adicional.
- Criar um ponto de entrada que leve direto a essa história.
- Descrever o mesmo método no executivo e na documentação técnica.

### 2.3 Conexão com os conteúdos do módulo (Atende parcialmente)

A conexão com o módulo atende em parte. Estão presentes a conferência de qualidade dos arquivos, a reconciliação da população com os números do case, o cuidado com o corte e com o retrato de 01/10 e o uso do agente com roteiros que trazem pergunta, fontes e conferência. Essas práticas evitam contar a população errada ou usar dados posteriores ao corte. Faltam, porém, três pontos centrais.

1. A entrega não tem K-Means, padronização, cotovelo nem silhueta, que são o centro técnico do módulo. Sem eles, os grupos não saem dos dados, e sim de regras escolhidas pelo grupo (ver 3.3).
2. O vocabulário do módulo é usado fora do sentido, o que faz o leitor achar que foi aplicado um método que não foi. Grupos formados por regra são chamados de clusters, e as médias deles, de centróides. A segmentação é apresentada como "sem vazamento", embora as variáveis e o corte tenham sido escolhidos pela taxa de renovação desligada. Persuadíveis e sleeping dogs são categorias de efeito do contato, que esta etapa não mede.
3. O uso da IA está ao contrário do que o módulo trabalha. No módulo, a IA é ferramenta, com o humano no papel de quem pede, confere e decide. Aqui o agente produziu os artefatos antes do trabalho do grupo, e o roteiro pede aos integrantes que cheguem ao "gabarito". Com isso, o trabalho do grupo passa a ser reproduzir um resultado pronto.

**Para ajustar**
- Fazer a análise no grupo, com o agente guiado por um arquivo de contexto, e registrar o que foi conferido e decidido.
- Aplicar o K-Means como foi visto nas aulas (ver 3.3).

---

## 3. Qualidade da análise de dados e segmentação

### 3.1 Aplicação das técnicas de limpeza e preparação dos dados (Atende parcialmente)

A limpeza atende em parte. A auditoria dos arquivos está boa, mas a preparação deixou de fora o erro que mais afeta a análise, a contagem de treinos. A auditoria mediu contagens, chaves duplicadas, registros posteriores ao corte, cortesias separadas da base pagante, grafias de sistema e de tipo de treino unificadas, o "nenhum" do relógio tratado como ausência e os eventos usados como fonte do histórico no lugar do retrato de 01/10. Esses cuidados deixam a população da análise correta. A preparação tem, porém, três problemas.

1. A contagem de treinos está incompleta. A tabela de uso mensal conta só os treinos registrados pelo app e ignora os de relógio, e a segmentação foi feita sobre ela. Em setembro, ela soma 97.928 treinos dos pagantes, enquanto `atividades.parquet` soma 140.409 com todas as origens e 99.257 só com a origem `app`. Quem treina com relógio aparece com menos treinos do que fez e cai nos grupos de baixa frequência. Contando todas as origens, 3.489 dos 5.391 Entusiastas Oscilantes (65%) treinaram cinco vezes ou mais em setembro, e 615 dos 2.313 Inertes treinaram.
2. O sinal estava nos dados e não foi investigado. Entre os Oscilantes, 71,5% têm relógio, contra 8,5% entre os Atletas de Rua, embora na base o relógio esteja com 38,2% dos pagantes e quase não mude o risco (15,49% de renovação desligada com relógio, contra 15,10% sem). Uma variável que não separa o risco não deveria se concentrar tanto num grupo formado pela frequência, e essa concentração apontava para a contagem. O fuso mostra o mesmo descuido. Os 34 treinos posteriores ao corte são todos do Garmin, que grava em UTC, e só esses foram convertidos, sem que a correção passasse a valer para os demais treinos dessa origem.
3. A auditoria deixou de fora dois problemas de pagamentos e não aplicou os tratamentos que encontrou. Ela não pegou as cobranças duplicadas nem os valores em dois formatos em pagamentos, que afetam qualquer conta feita sobre essa tabela. Os tratamentos aparecem como "implementados no pipeline", mas o script de auditoria só conta os casos e não aplica nenhuma conversão, então a base limpa não pode ser reproduzida.

**Para ajustar**
- Medir o uso a partir de `atividades.parquet`, com todas as origens e o fuso do Garmin corrigido, e conferir contra a tabela de uso mensal.
- Investigar a causa quando um número parecer estranho, como a concentração de relógio num grupo, antes de seguir.
- Registrar cada tratamento com motivo, critério e linhas antes e depois, num script ou numa consulta versionada.
- Conferir as cobranças duplicadas e os formatos de valor em pagamentos, e registrar como foram tratadas as datas de nascimento-padrão.
- Tirar as contas de teste pelo critério do case, o e-mail `@vitaliza.com.br`. Hoje ele coincide com o plano cortesia, mas por acaso.

### 3.2 Análise exploratória de dados (Atende parcialmente)

A exploração atende em parte. Os cruzamentos estão bem feitos, mas a exploração mede só o churn e não descreve os assinantes. O grupo testou hipóteses sobre a subida do churn e cruzou dez variáveis com a renovação desligada, sempre em taxa, e leu os resultados com cuidado. Registrou, por exemplo, que o relógio e o número de amigos não separam o risco e que o treino acompanhado pode refletir motivação prévia, sem afirmar causa. A exploração tem, porém, dois problemas.

1. Ela não descreve a base que vai ser segmentada. Os dez cruzamentos e os dois gráficos da apresentação têm a renovação desligada como medida, e no prazo o repositório não tinha nenhum gráfico. Não há distribuição das variáveis de uso, nem leitura de forma, assimetria e extremos, nem um retrato de como os assinantes treinam, há quanto tempo assinam, por onde chegaram e o que declararam querer. Sem isso, o grupo não sabe quais variáveis precisam de transformação antes do K-Means nem conhece as pessoas que vai agrupar.
2. Nada da exploração pode ser refeito. As tabelas e os gráficos existem só nos documentos e na apresentação, sem a consulta que os gerou, então nenhum número pode ser conferido.

**Para ajustar**
- Descrever a base de assinantes antes de agrupar.
- Explorar as variáveis que vão entrar no K-Means, com distribuição e leitura.
- Versionar as consultas, os gráficos e as tabelas agregadas.

### 3.3 Aplicação das técnicas de segmentação (Não atende)

A segmentação não atende porque não há K-Means, e as regras usadas no lugar dele foram escolhidas pelo risco de saída. Os grupos saíram de duas regras, a de cinco ou mais treinos no mês e, para quem passa dela, a de metade ou mais dos treinos ao ar livre. O corte tem uma justificativa de produto (cerca de um treino por semana), mas as regras têm três problemas.

1. As regras foram escolhidas olhando a renovação desligada. A frequência entrou por ser a variável que mais separa o risco, com 55,38 pontos percentuais entre a categoria de maior e a de menor taxa. O corte foi posto onde a curva de risco "para de cair", mas a própria curva segue em queda depois dele, de 3,92% com cinco treinos para 0,82% com 13 ou mais. Como os grupos foram desenhados para separar essa taxa, a diferença de risco entre eles deixa de ser evidência, o contrário do que a apresentação afirma.
2. A segmentação depende de um único mês de uso. Quem viajou em setembro vira "inerte", mesmo que treine com regularidade no resto do ano.
3. Faltam as etapas do método. Não houve padronização, escolha de k, cotovelo, silhueta nem checagem de estabilidade, e o documento técnico descreve uma clusterização que não foi feita. Sem essas etapas, não há como saber se quatro grupos descrevem bem a base.

**Para ajustar**
- Aplicar o K-Means sobre os pagantes, com variáveis de comportamento medidas em todas as origens e numa janela maior que um mês.
- Padronizar as variáveis e tratar assimetria e extremos antes de agrupar.
- Escolher o k pelo cotovelo e pela silhueta, junto com o sentido de negócio, e pôr os gráficos na entrega.
- Usar a renovação desligada só depois, para ler os grupos.
- Apresentar as regras, se o grupo quiser mantê-las, como comparação com o K-Means, dizendo o que cada método mostra.

### 3.4 Caracterização dos segmentos e contextualização com o negócio (Não atende)

A caracterização não atende porque o perfil do maior grupo está errado e nenhum grupo é descrito pelas pessoas. Os grupos têm nome, tamanho, médias de treino e uma ação, o que é o ponto de partida certo.

1. O perfil do maior grupo está errado. Os Entusiastas Oscilantes são 5.391 pagantes (36,54% da base), e o perfil deles ("treina 2,2 vezes por mês; 71,5% usam relógio") é efeito da contagem incompleta, já que 65% deles treinaram cinco vezes ou mais em setembro quando se contam todas as origens (ver 3.1). A persona também traz atributos sem número por trás, como a meta declarada no onboarding e as pausas por lesão ou falha técnica, que o próprio roteiro do grupo manda retirar. Atributos sem dado levam a ações pensadas para um perfil que a base não confirma.
2. Os grupos são descritos pelo risco de saída. Os nomes vêm de categorias de efeito do contato (garantidos, persuadíveis, sleeping dogs), e duas das três linhas da ficha de persona tratam de por que a pessoa sai e de quanto custa perdê-la. Plano, canal, tempo de casa, aquisição e objetivo declarado não aparecem por segmento, embora mudem entre eles. A fatia de planos mensais, por exemplo, vai de 7% nos Inertes a 54% nos Regulares Indoor. Sem esse retrato, produto, conteúdo e comunicação não sabem o que oferecer a cada grupo.

**Para ajustar**
- Refazer os segmentos e descrever cada um pelas pessoas, dizendo como treinam, quando, com que plano e canal, há quanto tempo assinam, por onde chegaram e o que declararam querer, incluindo o que ficou fora do modelo.
- Dizer o que cada perfil significa para produto, conteúdo e comunicação.
- Dar nomes pelo comportamento, sem rótulos de efeito que esta etapa não mede.

### 3.5 Interpretação dos resultados e insights (Não atende)

A interpretação não atende porque a conclusão central muda quando a contagem é corrigida e as outras conclusões vão além do que a segmentação permite afirmar.

1. A conclusão central depende da contagem incompleta. A entrega conclui que o maior risco recuperável está nos Entusiastas Oscilantes, com 819 assinantes de renovação desligada e R$ 19,3 mil por mês em risco. Com todas as origens, o grupo de 1 a 4 treinos cai de 5.391 para 2.517 pagantes, com 44,1% de renovação desligada, e o de cinco ou mais sobe para 10.538, com 1,8%. O tamanho do grupo prioritário e o valor em risco, que sustentam a recomendação, mudam.
2. Os rótulos de persuadíveis e de sleeping dogs afirmam um efeito de contato que a segmentação não mede. O apoio deles é uma leitura da campanha que está no documento da semana 10, sem código. Assim, a entrega recomenda contatar um grupo e deixar outro sem contato, sem evidência de que o contato muda o comportamento de algum deles.
3. A entrega pula etapas. Ela vai para a regressão logística, o efeito da campanha e o retorno em reais com a preparação, a exploração dos assinantes e a caracterização incompletas. Não há leitura do que os segmentos permitem afirmar, e os limites listados tratam das lojas, da cobertura temporal das fontes, das anomalias e do retrato de 01/10, sem nenhum sobre a segmentação. Quem lê não sabe até onde pode confiar nos grupos.

A ideia de separar os inativos que ainda renovam dos que já desligaram a renovação é útil para o CRM, mas pertence à próxima etapa e depende de uma contagem correta de quem está inativo, já que 615 dos 2.313 Inertes treinaram em setembro.

**Para ajustar**
- Dizer, para cada segmento refeito, o que a Vitaliza aprende sobre os assinantes e o que muda a partir disso.
- Incluir a conexão com o churn depois, como leitura adicional dos grupos, com o código que a sustenta.

---

## Resumo

A entrega tem uma base que pode ser aproveitada. A auditoria dos arquivos foi medida, a base pagante foi reconciliada com o enunciado e a apresentação tem formato claro, com títulos que dizem o achado.

O pedido desta etapa era preparar a base, explorar os assinantes e segmentá-los com K-Means, e a entrega não cumpre esse pedido por quatro motivos.
- Não há K-Means. Os grupos saíram de regras escolhidas pela renovação desligada, e a exploração e o executivo tratam do churn, que é da etapa seguinte.
- O maior segmento foi medido com uma contagem que ignora os treinos de relógio, e a recomendação principal depende dele.
- A documentação foi produzida pelo agente antes do trabalho do grupo, descreve um método que não foi executado e traz resultados sem código.
- O repositório mostra um integrante produzindo com o agente, os demais sem registro e nenhuma revisão.

Para a entrega final, o grupo precisa recomeçar pelo básico, com o trabalho dividido entre os cinco, e recontar os treinos com todas as origens, explorar os assinantes, rodar o K-Means e descrever as pessoas de cada segmento, com cada número ligado à consulta que o gerou.

## Nota

| Bloco | Pontos |
| --- | ---: |
| 1. Formato e organização (até 2,0) | 0,25 |
| 2. Qualidade da entrega (até 3,0) | 1,00 |
| 3. Qualidade da análise de dados e segmentação (até 5,0) | 1,00 |
| **Nota final** | **2,25** |

---

*Avaliação conduzida pelo professor, com apoio de Inteligência Artificial Generativa na organização e na compilação.*
