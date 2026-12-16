# Anexo B · Registro de uso de IA

Grupo 04 · Vitaliza · Board Deck

**Regra do grupo:** a IA propõe e o grupo decide. Segmento, corte, caminho recomendado e premissas do ROI são decisões do grupo e estão no [Anexo A](anexo_A_diario_decisoes.md). Toda conta da IA foi refeita nos notebooks. A planilha recalculada no Excel dá os mesmos valores do notebook 05.

Campos em **[a preencher]** dependem do registro de quem usou a ferramenta.

| Fase e data | Ferramenta | Para quê | Trecho do que a IA propôs | O que o grupo manteve, mudou ou descartou, e por quê | Quem |
|---|---|---|---|---|---|
| Fase 1 · 05/12 | Claude Code | Limpar e medir o uso | "Converter só o Garmin (−3h). Depois disso a curva horária coincide com a do app." | **Mantido.** A conferência mostrou a diferença de horário caindo de 76,4% para 1,5% e nenhum treino passando do corte. | Fernando |
| Fase 3 · 05/12 | Claude Code | Escolher o número de grupos do K-Means | Comparação de k de 3 a 10 por silhueta e estabilidade; k = 4 tinha a maior silhueta (0,238) | **Mudado:** o grupo ficou com k = 5. Com k = 4, os regulares do app indoor e ao ar livre ficariam juntos, mas pedem desafios diferentes. | Fernando |
| Fase 4 · 05/12 | Claude Code | Escolher o modelo de churn | "Escolha: regressão logística, C = 0,1 [...] a logística dá coeficientes legíveis para o Board." | **Mantido.** Em 16/12, o grupo pediu para incluir árvore de decisão e random forest na comparação, como pede o enunciado. Nenhuma superou a logística. | Fernando |
| Fase 5 · 12/12 | Claude Code | Analisar a campanha, o corte e o ROI | Medir perfil e risco na véspera; dois desfechos; correção de Holm; top 10% para o CS; B como base e A como teste; três cenários e planilha com fórmulas | **Mantidos**, com mudança nas premissas: as personas anteriores foram descartadas e o top 20% também, por passar do limite do CS. As premissas foram aprovadas pelo grupo em 12/12. Detalhe em `relatorios/fase5_uso_de_ia.md`. | Bernardo |
| Fase 6 · 12/12 | Qwen2.5 1.5B (local, llama.cpp) | Escrever push e e-mail por segmento | "Participe do Desafio Vitaliza!"; na pausa, uma primeira versão sugeria economia | **Mudado:** a primeira rodada da pausa foi descartada por prometer economia sem evidência. Filtros e revisão editorial passaram a valer antes de qualquer uso. Os textos são exemplos e não autorizam envio. | Marcelo |
| Fase 6 · 12/12 | [a preencher] | Programar a geração e a medição de tokens (`src/genai_mensagens_retencao.py`) | [a preencher] | [a preencher] | Marcelo |
| Frente 4 · [data] | [a preencher] | Montar o deck, o relatório técnico e o roteiro de defesa | [a preencher] | [a preencher] | Ricardo |
| Revisão · 16/12 | Claude Code | Revisar a entrega antes de 18/12 contra o guia, a rubrica e as aulas | Reduzir o slide 2 a 4 segmentos, com a decisão de cada um; riscos com impacto em R$ e LGPD; anexo com três clientes da fila; árvore de decisão e random forest no notebook 04; hipóteses da subida de 2026 no notebook 02 | **[a preencher pelo grupo]:** o que foi aceito, mudado ou descartado. A frase de 24/11 e o corte anterior a 26/11 foram deixados em branco para o grupo, porque a IA não tem esse registro. | Fernando |
