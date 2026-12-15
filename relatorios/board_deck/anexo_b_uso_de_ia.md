# Anexo B · Registro de uso de IA

A IA foi usada como ferramenta: propôs, calculou e redigiu. As escolhas de segmento, corte, caminho e premissas são do grupo e estão no Anexo A. Os trechos abaixo resumem o que a IA propôs; não são transcrições.

| Frente | Ferramenta | Para quê | O que a IA propôs | Mantido, mudado ou descartado, e por quê | Quem |
|---|---|---|---|---|---|
| Fases 1 a 4 (05/12) | Claude Code | Limpeza, exploração, K-Means e modelo | Tratamentos de limpeza, k = 5 e modelo só no grupo B | Mantido após revisão do PR #1; arquivos da versão anterior descartados a pedido da revisão | Fernando; revisão de Leonardo e Bernardo |
| Fase 5 (12/12) | Claude Code | Campanha, corte e ROI | Dois desfechos, intervalos com correção, top 10%, B com teste A, três cenários | Mantido; top 20% descartado (capacidade do CS). Detalhe em `relatorios/fase5_uso_de_ia.md` | Bernardo; grupo |
| Fase 6 (12/12) | Qwen2.5 1.5B em máquina local | Gerar push e e-mail por segmento | Cinco conjuntos de mensagens a partir de dados agregados | Mudado: a revisão tirou uma "comunidade" e "funcionalidades" que o briefing não confirmava. Nada foi disparado | Marcelo; revisão de Fernando no PR #9 |
| Frente 4 (15/12) | Claude Code | Plano do deck | Reaproveitar um rascunho anterior e o arquivo didático citado no guia | Descartado: só vale o que foi construído na reconstrução e está na `develop` | Bernardo |
| Frente 4 (15/12) | Claude Code | Números com origem | Script que lê os dados e as saídas dos notebooks | Mantido. Erro corrigido na conferência: as perdas do mês incluíam quem entrou e saiu no mesmo mês (abril dava 1.158; o certo é 1.154) | Bernardo |
| Frente 4 (15/12) | Claude Code | Perdas por mês no slide 1 | 924 (média real de 2026) no lugar de 6,6% × 14.753 ≈ 970 | Proposto pela IA; a confirmar pelo grupo | Bernardo |
| Frente 4 (15/12) | Claude Code | Texto e montagem dos 6 slides e anexos | Títulos, tabelas, riscos e plano B | A confirmar pelo grupo; Bernardo autorizou cada passo | Bernardo |

## O que a IA não fez

- Não disparou mensagem nem alterou a fila de contato.
- Não decidiu pelo grupo: o que ainda é proposta está marcado como "a confirmar pelo grupo".

## Pendências

- Leonardo, Marcelo, Ricardo e Fernando: acrescentar usos de IA que não estejam registrados no repositório.
- O texto e os números do deck precisam de revisão de outro integrante antes da entrega.

Planilha do ROI com fórmulas: [`relatorios/fase5_roi.xlsx`](../fase5_roi.xlsx).
