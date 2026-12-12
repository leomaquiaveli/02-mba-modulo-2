# Retenção com IA generativa · Frente 3

Refs #4 · Dependência de campanha e ROI em #3 · Base do PR `develop` · Revisão solicitada a Fernando na abertura.

## Objetivo

Usar os seis segmentos e o risco de churn em 60 dias para orientar o conteúdo do desafio. A Frente 2 decide quem recebe contato. A geração trabalha com perfis agregados por segmento e faixa de risco. Nenhuma mensagem será enviada nesta entrega.

## 1. Reproduzir a fila de 30/09/2026

- [ ] Seguir o [comentário do Bernardo](https://github.com/leomaquiaveli/02-mba-modulo-2/issues/4) e registrar o commit usado. O notebook 05 está em `origin/artefatos-bernardo` (referência conferida em `cb85308`). Com a árvore limpa, usar checkout temporário em modo detached, conferir dependências do .venv e preparar dados/brutos sem sobrescrever originais. Executar 01 a 05 em ordem, salvando cópias em dados/execucao. Voltar a `artefatos-Marcelo-Tagliari` antes de editar. Se necessário, obter os três arquivos diretamente com Bernardo por canal privado.
- [ ] Em `src/genai_mensagens_retencao.py`, ler os arquivos abaixo. Validar esquema, unicidade de user_id, cobertura, probabilidades entre 0 e 1 e consistência de segmento e score. Usar a fila como base e registrar contagens antes e depois de cada junção e filtro. Investigar divergências antes de gerar.

| Arquivo local | Uso |
| --- | --- |
| `dados/processados/segmentos_20260930.parquet` | Comportamento por segmento |
| `saidas/scores_20260930.parquet` | Risco dos 14.753 pagantes |
| `saidas/fila_retencao_20260930.parquet` | Grupo B, trilha e teste_alto_toque |

- [ ] Reconciliar a prévia do Bernardo com os dados calculados. Das 6.928 pessoas, 6.517 seguem para desafio, 388 ficam sem contato e 23 em pagamento. Usar a trilha e o corte da Frente 2. Esses totais servem para conferência, nunca para preencher saídas.

## 2. Do perfil ao texto

- [ ] Mostrar os seis segmentos no diagnóstico e explicar a decisão de contato. Excluir “Sem treino na janela” e “Afastando-se” da geração. Reservar carência para pagamento. Oferecer apenas o desafio por push e e-mail, sem cupom.
- [ ] Para cada público elegível, calcular tamanho, distribuição de prob_churn_60d, frequência, recência e padrão de treino. Usar o risco agregado para priorizar os briefings e o comportamento para propor uma barreira e um convite. Distinguir hipótese de causa comprovada.
- [ ] Montar o prompt com campos agregados permitidos. Bloquear grupos pequenos que permitam identificação, user_id, nome, CPF, e-mail e registros individuais. Manter chaves no .env. Validar a saída estruturada por canal, tom, CTA, ausência de promessas, menções ao score e ofertas indevidas. Encaminhar exemplos para revisão humana.

## 3. Desenho do teste A/B

- [ ] Proposta para isolar o efeito do texto entre elegíveis com teste_alto_toque = fora. Sortear por assinante em proporção 1:1 dentro de segmento e faixa de risco, com semente registrada. A recebe o texto padrão do desafio e B a versão contextualizada. Manter oferta, canais, horário e variante do assinante consistentes.
- [ ] Preservar o experimento de CS (326 com contato e 326 em controle). Ambos permanecem na campanha padrão, fora do sorteio de copy. O efeito incremental do CS continua desconhecido.
- [ ] Definir antes do disparo a amostra mínima e o efeito detectável. Comparar churn em 60 dias por braço sorteado, diferença em pontos percentuais e intervalo de confiança de 95%. Acompanhar adesão e descadastro. Documentar o desenho sem atribuir resultados a um teste ainda não executado.

## 4. Custo e validação

- [ ] Registrar por chamada modelo, versão do prompt, tokens de entrada e saída medidos pela API, tentativas e tarifa datada por milhão. Somar produtos de tokens pelas respectivas tarifas e dividir por um milhão. Registrar moeda e câmbio usado em reais.
- [ ] Separar custo por geração, por peça aprovada e por destinatário alcançado, considerando reutilização. Entregar à #3 o total e as premissas de volume, sem duplicar custo de CS ou presumir ganho de retenção.
- [ ] Testar com dados sintéticos duplicatas, ausências, exclusões, vazamento de identificadores, sorteio reproduzível sem sobreposição, resposta inválida e cálculo de custo. Depois validar com a fila real e registrar exemplos gerados e consumo efetivo. Identificar estimativas separadamente.
- [ ] Publicar apenas resultados agregados e exemplos revisados em `relatorios/fase6_genai_comunicacao.md`. Registrar critérios e decisões em `decisoes.md`. Conferir o diff por dados individuais e segredos.

## Abertura do PR

- [ ] Atualizar este texto com entregas, comandos de reprodução, evidências de testes, custos e limitações. Copiar a versão final para a descrição do PR, substituir Refs #4 por Closes #4 se concluída e remover esta seção operacional da descrição.
- [ ] Antes de abrir o PR, remover `todo.md` em commit próprio e confirmar sua ausência no diff contra develop. Abrir o PR para develop com o texto salvo e solicitar revisão a Fernando.
