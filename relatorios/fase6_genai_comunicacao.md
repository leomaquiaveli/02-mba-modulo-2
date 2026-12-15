# Fase 6 · O texto adaptado ao perfil reduz a saída em 60 dias?

## Estratégia B · Quem entra no desafio

No corte de 30/09/2026, os seis segmentos cobrem 14.753 pagantes. Dos 6.928 do grupo B, a fila da fase 5 direciona 23 para pagamento e 388 para nenhum contato (303 Afastando-se e 85 Sem treino na janela). Uma pessoa de Afastando-se está entre as 23 em pagamento. Não há comunicação generativa para esses públicos.

Dos 6.517 elegíveis, a [fase 5](fase5_roi_resumo.md) reserva 652 sem mensagem para medir o efeito do desafio fora do alto toque. Só os 5.865 restantes entram nos briefings de push e e-mail, sem cupom. O corte observado de 21,84% de risco separa os 652 do teste de CS (326 com atendimento e 326 em controle). Os dois braços de CS usam o texto padrão e ficam fora do teste de redação. Restam 5.213 pessoas para comparar os textos. As duas reservas de 10% são calculadas sobre os 6.517 elegíveis e não se sobrepõem.

| Segmento | A padrão | B adaptado | Fora do A/B por CS | Hipótese a testar e abordagem de B |
|---|---:|---:|---:|---|
| Recém-chegados em ritmo de subida | 333 | 334 | 236 | Hábito ainda frágil. Sugerir um primeiro passo para criar rotina. |
| Regulares do app · ar livre | 733 | 732 | 214 | Pouca variedade. Convidar a experimentar outra rota de caminhada. |
| Regulares do app · indoor | 673 | 673 | 44 | Repetição. Propor variar o treino em casa. |
| Regulares do relógio | 867 | 868 | 158 | Pouco valor percebido no app. Ligar o treino com relógio ao desafio. |
| **Total** | **2.606** | **2.607** | **652** | |

## Como medir

O [notebook 06](../notebooks/06_genai_briefing_retencao.ipynb) ordena os IDs e sorteia 1:1 dentro de segmento e faixa de risco (até a mediana versus acima dela, semente 42). O assinante mantém seu braço nos dois canais. Oferta, calendário e frequência devem ser iguais. As hipóteses são editoriais. O modelo preditivo estima risco, sem identificar a causa do churn.

Medir saídas em 60 dias por intenção de tratar. Estimar a diferença B menos A em pontos percentuais, ponderando os estratos pelo tamanho, com IC de 95% por bootstrap estratificado. Valor negativo favorece B. Monitorar adesão ao desafio e descadastros. Recortes por segmento são exploratórios. Com 2.606 por braço, teste bilateral a 5%, poder de 80% e variância máxima de uma proporção, o efeito mínimo detectável aproximado é 3,88 p.p. Confirmar a premissa com o baseline antes de qualquer disparo. Não houve envio, medição de efeito ou projeção de ganho no ROI.

## Como os dados orientam a geração

O [módulo](../src/genai_mensagens_retencao.py) une por user_id e segmento os Parquets de segmentos, scores e fila. Valida unicidade, cobertura, grupo, prob_churn_60d, carência, trilha e teste_alto_toque. Interrompe diante de divergências ou ausência de medidas necessárias nos elegíveis. O recorte é o dos Parquets de setembro, sem eventos posteriores ou novas conversões de fuso.

O controle comum é reutilizado por 3.258 pessoas. Para B, a API local recebe medianas de frequência, recência, participação ao ar livre e por relógio, sessões no app, risco médio, tom e foco. Acima ou na mediana de risco dos destinatários do desafio, o tom é acolhedor. Abaixo, enfatiza continuidade. Só entram números agregados e instruções controladas. O limite mínimo é 20 por perfil. Identificadores, texto livre de usuários, nome do segmento e braço experimental ficam fora do prompt.

## Custo para a Frente 2 (#3)

O [extrato por chamada](exemplos_genai/custos_geracao.csv) registra o uso devolvido pela API de chat do llama.cpp, modelo Qwen2.5 1.5B, prompt v4. Em 12/12/2026, 10 chamadas geraram cinco conjuntos de push e e-mail, com 5 tentativas descartadas. Os 2.309 tokens de entrada e 1.100 de saída somam 3.409 tokens, ou 0,581 token por destinatário previsto após reutilização. Os [pilotos v1–v3](exemplos_genai/custos_pilotos.csv) consumiram mais 10.455 tokens de desenvolvimento. A coluna valido indica apenas aprovação automática.

A tarifa local é R$ 0 por milhão, sem câmbio. O componente variável de API é R$ 0 por peça e por destinatário. A fase 5 reserva R$ 116 de IA e R$ 1.000 de infraestrutura em 60 dias. A fase 5 simula uma geração por contato. Esta rodada reutiliza cinco conjuntos e mede somente a tarifa de API local. Os dois cenários têm bases diferentes. A planilha mantém a premissa aprovada pelo grupo até a escolha do modelo de produção. CPU, energia e revisão ainda precisam de medição própria. Para simular provedor pago, multiplicar os tokens de entrada e saída pelas respectivas tarifas em reais por milhão, somar e dividir por um milhão. Dividir o total da rodada por dez peças ou 5.865 destinatários, sem multiplicar a geração por assinante. O consumo deve ser medido novamente se mudar o modelo.

## Revisão de conteúdo

Os [exemplos originais](exemplos_genai/mensagens_geradas.json) preservam os briefings e as respostas da API. O e-mail de recém-chegados menciona uma comunidade que o briefing não confirma. O texto de relógio anuncia funcionalidades sem evidência. As propostas revisadas abaixo removem essas referências. A validação de formato e de tema não garante qualidade editorial. Seguem propostas revisadas para avaliação de CRM, sem promessas de saúde, recompensas ou funções extras. Nenhum desses textos alimenta o código.

| Público | Push | Assunto | Corpo do e-mail |
|---|---|---|---|
| Padrão | Participe do desafio Vitaliza! | Um convite para o próximo treino | Que tal entrar no desafio Vitaliza? Abra o app e participe no seu ritmo. |
| Recém-chegados | Dê o primeiro passo no desafio Vitaliza. | Um começo no seu ritmo | Escolha um horário que caiba no seu dia para o próximo treino. Abra o app e comece o desafio Vitaliza. |
| Ar livre | Que tal uma nova rota no desafio Vitaliza? | Outro caminho para sua caminhada | Escolha um caminho diferente para a próxima caminhada. Entre no desafio Vitaliza pelo app. |
| Indoor | Varie o treino em casa com o desafio Vitaliza. | Uma ideia para treinar em casa | Que tal mudar a sequência do próximo treino em casa? Abra o app e participe do desafio Vitaliza. |
| Relógio | Vai treinar com o relógio? Entre no desafio Vitaliza. | Seu próximo treino com o relógio | Mantenha o relógio na sua rotina de treino. Antes de começar, abra o app e participe do desafio Vitaliza. |

## Estratégia A · Pausa no cancelamento

**Hipótese.** Quem desliga a renovação por uma interrupção temporária pode preferir pausar. O controle segue o fluxo habitual, sem oferta. O tratamento vê a opção de pausa, sem dificultar o cancelamento. No site, a pergunta aparece ao desligar a renovação. Nas lojas, cabe um push entre o desligamento e a expiração, apenas se a assinatura continuar ativa, a renovação seguir desligada e houver permissão de contato.

**Simulação de 30/09.** Dos 14.753 scores, 702 pertencem ao grupo A, com renovação desligada e vencimento na janela. A junção com o retrato de setembro em `dados/processados/retratos_churn.parquet` preserva os 702. Aplicamos conservadoramente as exclusões da Frente 2 também à pausa. Saem 406 de Afastando-se e 101 de Sem treino na janela. Nenhum dos 195 restantes tem carência sinalizada. A pontuação média por canal orienta o briefing agregado, sem determinar o braço. O sorteio por canal usa semente 42 e deixa o excedente ímpar no controle.

| Canal | Controle | Pausa | Tokens de entrada | Tokens de saída |
|---|---:|---:|---:|---:|
| Tela do site | 31 | 31 | 408 | 48 |
| Push nas lojas | 67 | 66 | 138 | 26 |
| **Total** | **98** | **97** | **546** | **74** |

O retrato testa a lógica em dados históricos. Não permite oferecer retroativamente a tela de cancelamento. A previsão de 2.455 da fase 5 inclui estoque e fluxo futuro em 60 dias, com critérios de alcance diferentes. Antes de executar, confirmar as exclusões com a Frente 2, atualizar elegibilidade no evento, manter um único braço por assinante e impedir sobreposição com os controles do desafio.

**Avaliação na semana 6.** Comparar a proporção que religou a renovação no tratamento e no controle por intenção de tratar, estratificando por canal, com IC de 95%. Adotar a mesma janela de observação nos dois braços. Encerrar se a diferença for nula ou negativa. Os 5 p.p. da fase 5 são hipótese. Nenhum contato foi feito.

**Peças para revisão.** Os [originais da API](exemplos_genai/pausa/mensagens_geradas.json) estão separados da sugestão editorial. Para a tela, “Pausar a assinatura?” com opção de seguir com o cancelamento. Para o push, “Quer conhecer a opção de pausar sua assinatura?” Validar a disponibilidade da pausa em cada plataforma antes do uso.

**Medição.** O [extrato da pausa](exemplos_genai/pausa/custos_geracao.csv) soma 620 tokens em quatro chamadas, duas descartadas. O [piloto inicial](exemplos_genai/pausa/custos_piloto.csv) consumiu 296 tokens e foi rejeitado na revisão editorial. Desafio e pausa somam 4.029 tokens nas rodadas finais. A tarifa local por peça é zero para ambos. Os R$ 116 da fase 5 referem-se à geração por contato do desafio. Não somar o piloto nem extrapolar este ensaio para o orçamento sem definir o modelo de produção.

Para reproduzir, executar `python src/genai_mensagens_retencao.py --pausa` após as fases anteriores. Com o servidor local iniciado, acrescentar `--gerar` para obter uma nova rodada em `dados/execucao/pausa_v2/`. Arquivar o lote anterior antes de repetir. O notebook confere os dois canais e a separação com a fila B.

## Reprodução

1. Com os dados privados em `dados/brutos/` e os pacotes de `requirements.txt`, executar 01 a 05 na ordem. Nesta rodada usamos Python 3.12.14 e o notebook 05 da develop em `e292f50` (PR #10). Os notebooks 01 a 04 permaneceram idênticos. Manter `dados/processados/segmentos_20260930.parquet`, `saidas/scores_20260930.parquet` e `saidas/fila_retencao_20260930.parquet` nos caminhos indicados.
2. Na raiz, executar `python -m unittest discover -s tests`, `python src/genai_mensagens_retencao.py` e o notebook 06. O modo padrão apenas calcula os briefings. A validação compara com a rodada registrada.
3. Para nova geração local, usar llama.cpp b6500 e [Qwen2.5 1.5B Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) (SHA-256 `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`). Iniciar `llama-server -m model.gguf --alias Qwen2.5-1.5B-Instruct-Q4_K_M --host 127.0.0.1 --port 18087 -c 2048 -t 4` e rodar `python src/genai_mensagens_retencao.py --gerar`. A amostragem pode variar por ambiente. Arquivar o lote anterior antes de gerar novamente. Revisar o lote completo em `dados/execucao/genai_v4_fase5/` antes de substituir os exemplos agregados. Nunca publicar o conteúdo de dados/ ou os logs.
