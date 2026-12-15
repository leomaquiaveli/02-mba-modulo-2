# Frente 4 · Board Deck e relatório técnico final (Issue #5): plano e registro

Branch de trabalho: `artefatos-bernardo2`. Execução local, um commit por passo. Nada é enviado ao repositório sem acordo do grupo. Se o grupo concordar, este arquivo vira a descrição do PR e é removido na abertura dele.

## Premissas

- **Fontes permitidas:** somente o que o grupo construiu a partir das Issues e que está na `develop` (Fases 1 a 6, notebooks 01 a 06, `src/`, `decisoes.md`, `relatorios/`). Nada anterior à reconstrução de 12/12.
- **Fases 1 a 4 são válidas** (decisão do Bernardo, 15/12). O PR #9 (Fase 6, GenAI) foi aprovado e entrou na `develop`.
- **Frase de 24/11 e threshold anterior à aula do César ficam de fora.** O threshold do deck é o atual do grupo (Fases 4 e 5).
- **Guia do Artefato 2:** vale só como estrutura (6 slides, perguntas do Conselho, itens de autoria). Os trechos sobre o arquivo do Artefato 1 não se aplicam: a base é a da Vitaliza.
- **Critério de aceite:** Correção G04 do professor. Contagem de treinos com todas as origens, K-Means, segmentos descritos como pessoas, cada número ligado a código versionado, nenhuma afirmação sem evidência, documentos revisados por outro integrante, IA como ferramenta e o grupo decidindo.
- **Formatos:** deck em HTML e PPTX, gerados do mesmo `numeros.json`. Relatório técnico e anexos entram nesta rodada.
- **Regras do repositório (AGENTS.md):** sem dados individuais nem caminhos locais no Git, mostrar números intermediários, registrar decisões em `decisoes.md`, nenhuma informação posterior a 30/09/2026.
- **Decisões do grupo ainda em aberto** entram no deck marcadas como "a confirmar pelo grupo". A IA propõe, o grupo decide.

## Entregas (pasta `relatorios/board_deck/`)

- `numeros.json` e `numeros.md`: cada número do deck com a origem (notebook, célula ou arquivo).
- `deck.html` e `deck.pptx`: 6 slides.
- `anexo_a_diario_de_decisoes.md`, `anexo_b_uso_de_ia.md`.
- `relatorios/RELATORIO_TECNICO_FINAL.md`.

## Passos

- [x] **0.** Este `todo.md`: premissas, plano e registro das interações.
- [x] **1.** `src/board_deck_numeros.py` gera `numeros.json` e `numeros.md` (inclui Fase 6). Reconciliar 2.532 (Fase 1) com 2.517 (professor). Nenhum número digitado à mão.
- [x] **2.** Slide 2, quem cancela: 6 segmentos descritos como pessoas, antes e depois da correção, faixa "sem treino na janela" e 3 clientes reais (linha, score, segmento, decisão).
- [x] **3.** Slides 1 e 3: diagnóstico e Caminho A × B, com o alcance real de cada um.
- [x] **4.** Slides 4 e 5: recomendação, threshold, marcos das 10 semanas, intervenção por segmento, ROI em 3 cenários, custo de IA e KPIs, mensagem gerada (Fase 6).
- [x] **5.** Slide 6: 3 ou 4 riscos com sinal de alerta, plano B e efeito da premissa mais frágil.
- [x] **6.** Deck em HTML e PPTX. Conferência visual e teste dos 10 segundos. Inclui `python-pptx` no `requirements.txt`.
- [x] **7.** Anexo A (diário de decisões, 5 a 8 entradas) e Anexo B (registro de uso de IA). Link para `fase5_roi.xlsx`.
- [x] **8.** `RELATORIO_TECNICO_FINAL.md`: tom objetivo, sem emojis, cada número com seu notebook.
- [x] **9.** Revisão contra a Correção G04 e o checklist do guia.
- [x] **10.** Descrição do PR pronta, sem abrir e sem enviar.

## Registro das interações

| Data | Interação | Resultado |
|---|---|---|
| 15/12 | Bernardo pede para executar a Issue #5 em branch local, com plano, passo a passo e este registro | Plano montado a partir da Issue #5, do guia do Artefato 2 e da `develop` |
| 15/12 | Bernardo define as premissas: ignorar o arquivo do Artefato 1 e tudo anterior a 12/12, usar só a `develop` e PRs posteriores, com a Correção G04 como critério | Plano refeito com essas fontes |
| 15/12 | Bernardo aprova o PR do Marcelo (#9) e responde: Fases 1 a 4 válidas, frase de 24/11 e threshold anterior fora, formato HTML e PPTX, relatório e anexos nesta rodada | Branch atualizada com a `develop` (`8422053`); plano ajustado |
| 15/12 | Bernardo aprova o plano e a instalação de `python-pptx` | Início da execução pelo passo 0 |
| 15/12 | Bernardo manda seguir para o passo 1 | Script e tabela de números com origem |
| 15/12 | Bernardo manda seguir para o passo 2 | Slide 2 e três clientes reais |
| 15/12 | Bernardo manda seguir para o passo 3 | Slides 1 e 3 |
| 15/12 | Bernardo manda seguir para o passo 4 | Slides 4 e 5 |
| 15/12 | Bernardo manda seguir para o passo 5 | Slide 6 |
| 15/12 | Bernardo manda seguir para o passo 6 | Deck em HTML e PPTX |
| 15/12 | Bernardo manda seguir para o passo 7 | Anexos A e B |
| 15/12 | Bernardo manda seguir para o passo 8 | Relatório técnico final |
| 15/12 | Bernardo manda seguir para o passo 9 | Revisão final e correções |
| 15/12 | Bernardo manda seguir para o passo 10 | Descrição do PR, sem abrir e sem enviar |

## Registro de execução

- **Passo 0 (15/12):** `todo.md` criado a partir do plano aprovado.
- **Passo 1 (15/12):** `src/board_deck_numeros.py` grava `numeros.json` e `numeros.md` (101 números, só agregados). Conferências contra o enunciado: 14.753 ativos, churn de abril (1.154/14.237) e setembro (714/14.319), 3.389 saídas de junho a setembro (2.271 loja, 1.118 site). Reconciliação: 2.517 (professor) corrige só o fuso; 2.532 (grupo) também remove duplicatas. A planilha `fase5_roi.xlsx` não guarda valores calculados, por isso o ROI é lido das saídas versionadas do notebook 05.
- **Passo 2 (15/12):** `src/board_deck_slides.py` monta o slide 2 (6 segmentos, faixa "não acordar", antes e depois do Artefato 1) e o anexo dos 3 clientes (linhas 5.457, 2.441 e 2.185 da fila). Prévia em `relatorios/board_deck/slides.md`. A confirmar pelo grupo: critério de valor (margem mensal em risco) e a escolha dos 3 clientes.
- **Passo 3 (15/12):** slides 1 (diagnóstico) e 3 (Caminho A × B) em `board_deck_slides.py`. Perdas por mês: 924 (média real de 2026), no lugar da aproximação 6,6% × 14.753. Fatos sobre o Strava vêm do enunciado do case.
- **Passo 4 (15/12):** slides 4 (recomendação, threshold, objeção, marcos) e 5 (intervenção por segmento, ROI em 3 cenários, KPIs, mensagem). A confirmar pelo grupo: recomendação e threshold; alinhar o critério de exclusão da pausa (195 no retrato de 30/09 x projeção de 2.455).
- **Passo 5 (15/12):** slide 6 com 4 riscos (impacto em R$, sinal de alerta, plano B) e a premissa mais frágil (efeito do desafio). A conferir antes do lançamento: LGPD e disponibilidade da pausa nas lojas.
- **Passo 6 (15/12):** `src/board_deck_render.py` gera `deck.html` e `deck.pptx` com as mesmas caixas: 6 slides e 2 anexos (perfil dos segmentos; 3 clientes e mensagem). Conferido: PPTX exportado pelo PowerPoint, sem texto cortado; HTML sem estouro de caixa no navegador. `python-pptx` incluído no `requirements.txt`. O teste dos 10 segundos precisa de alguém de fora do trabalho.
- **Passo 7 (15/12):** Anexo A com 7 decisões datadas (3 mudaram depois da correção ou da campanha) e Anexo B com o registro de uso de IA. Pendente do grupo: quem defendeu cada alternativa e outros usos de IA.
- **Passo 8 (15/12):** `src/board_deck_relatorio.py` gera `relatorios/RELATORIO_TECNICO_FINAL.md`. Achado na redação: na base inteira o efeito do desafio sobre a saída não é significativo (1,2 ponto, p de Holm 0,185); a política se apoia no grupo B (11,4% para 7,6%, IC 1,8 a 5,9), recorte exploratório. Relatório e slides 2, 3 e 4 passaram a dizer isso.
- **Passo 9 (15/12):** revisão contra a Correção G04 e o guia. Corrigido: título do slide 1 contradizia o push na loja; LTV em risco faltava no slide 5; risco "acordar" sem valor em R$; número fixo no rodapé do slide 2 e premissas sem conferência; README sem ponto de entrada; `decisoes.md` sem a Frente 4. Testes da Fase 6: 16 de 16. Sem caminho local, ID de usuário, emoji ou número de outra versão do case nas entregas.

## Checklist do passo 9

| Critério | Situação |
|---|---|
| Treinos com todas as origens e K-Means | Atendido (notebooks 01 e 03) |
| Segmentos descritos como pessoas | Atendido (slide 2 e anexo 1) |
| Cada número ligado a código ou documento | Atendido (`numeros.md`; premissas conferidas pelos scripts) |
| Títulos com a conclusão; nenhuma conversão de 100%; custo de IA | Atendido |
| Três clientes, planilha com fórmulas, Anexos A e B | Atendido; Anexo B resume os trechos, sem transcrição |
| LTV, ROI em 3 cenários, KPIs, payback, riscos com plano B | Atendido |
| Frase de 24/11 e threshold anterior à aula | **Fora por decisão do Bernardo**; o guia pede |
| Captura de tela da mensagem do app | **Falta**: há o texto, a Fase 6 não tem tela |
| Teste dos 10 segundos | **Falta**: alguém de fora |
| Revisão por outro integrante; autoria no Anexo A | **Falta**: depende do grupo |
| Todo integrante explica qualquer slide | **Falta**: ensaio do grupo |
| Fora desta frente: `main` sem o trabalho e base bruta no histórico público | **Aberto** (Issue #6); os dois pesam no critério 1.1 |

- **Passo 10 (15/12):** descrição do PR escrita abaixo. Cadeia `numeros` → `slides` → `render` → `relatorio` rodada de novo: só o `deck.pptx` muda, pela hora de gravação. PR não aberto e nada enviado.

## Descrição do PR (rascunho)

**Título:** feat(frente-4): Board Deck de 6 slides, relatório técnico final e anexos

**Base:** `develop` · **Origem:** `artefatos-bernardo2` · **Issue:** #5

### O que muda
- Deck em HTML e PowerPoint: 6 slides e 2 anexos (`relatorios/board_deck/`).
- Relatório técnico final (`relatorios/RELATORIO_TECNICO_FINAL.md`).
- Anexo A (diário de decisões) e Anexo B (uso de IA).
- Quatro scripts `src/board_deck_*.py`: o deck e o relatório são gerados dos dados, das saídas dos notebooks e de documentos conferidos.
- README com link para o resultado; `decisoes.md` com a Frente 4; `python-pptx` no `requirements.txt`.
- Inclui uma correção da Frente 2: caminhos locais removidos das saídas do notebook 05 e resumo da Fase 5 atualizado.

### Como conferi
- 14.753 pagantes, churn de abril e setembro e saídas por canal batem com o enunciado (o script para se não baterem).
- PowerPoint exportado e conferido slide a slide; HTML sem estouro de caixa no navegador.
- 16 testes da Fase 6 passando.
- Para reproduzir, depois dos notebooks 01 a 06: `board_deck_numeros.py`, `board_deck_slides.py`, `board_deck_render.py`, `board_deck_relatorio.py`.

### Para o grupo decidir antes do merge
1. Recomendação e threshold (top 10%, a partir de 21,8%).
2. Defesa do efeito do desafio: significativo no grupo B (11,4% para 7,6%), não na base inteira.
3. Alcance da pausa: 195 no retrato de 30/09 contra a projeção de 2.455.
4. Perdas por mês (924), critério de valor dos segmentos e escolha dos 3 clientes.
5. Autoria no Anexo A e outros usos de IA no Anexo B.

### O que não está feito
- Captura de tela da mensagem do app (há o texto).
- Frase de 24/11 e threshold anterior à aula do César (deixados de fora).
- Teste dos 10 segundos e ensaio do grupo.
