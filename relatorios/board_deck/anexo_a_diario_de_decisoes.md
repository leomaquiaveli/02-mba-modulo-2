# Anexo A · Diário de decisões

Fontes: `decisoes.md`, resumos das fases e comentários dos pull requests. "Quem" é quem registrou ou aprovou a decisão no repositório; quando o registro não diz quem defendeu cada alternativa, o campo fica a confirmar pelo grupo.

| Nº | Data | Decisão | Alternativas descartadas | Quem | Evidência que decidiu |
|---|---|---|---|---|---|
| 1 | 05/12 (na `develop` em 12/12) | Contar treinos em todas as origens, com o fuso do Garmin corrigido e sem cópias app × relógio. **Mudou depois da correção do Artefato 1** | Usar `uso_mensal.csv`, que conta só o app | Fernando | `uso_mensal` coincide com a origem app em 91,5% dos usuário-mês; quem treinou 1 a 4 vezes em setembro passa de 5.391 para 2.532 |
| 2 | 05/12 (na `develop` em 12/12) | Segmentar com K-Means (k = 5) mais o grupo "Sem treino na janela". **Mudou depois da correção do Artefato 1** | Regras de corte escolhidas pela renovação desligada; k = 4, que junta indoor e ar livre | Fernando | Cotovelo e silhueta; grupos estáveis (ARI ≥ 0,99); churn só lido depois da segmentação |
| 3 | 05/12 (na `develop` em 12/12) | Modelar só o grupo B (renovação ligada, vence em 60 dias), com regressão logística | Um modelo único na base toda (AUC 0,93 vinda de regras já conhecidas); XGBoost | Fernando | 98% de quem desligou e vence sai; na validação, AUC 0,68 no grupo B |
| 4 | 12/12 | Antes do merge das Fases 1 a 4, tirar os arquivos da versão anterior do churn, que contradiziam o notebook 04 | Manter as duas versões no repositório | Leonardo pediu (revisão do PR #1); Bernardo aprovou | Os arquivos antigos ainda citavam `uso_mensal`, 5.391 "Entusiastas Oscilantes" e XGBoost |
| 5 | 12/12 | Não enviar mensagem a "Sem treino na janela" nem a "Afastando-se". **Mudou com o resultado da campanha** | Tratar "Afastando-se" como alvo principal, como a Fase 3 sugeria | Grupo 04 (registrado por Bernardo) | Sem treino: saída ou desligamento de 9% no controle para 32% a 36% com mensagem. Afastando-se: mesmo sentido, com intervalo cruzando zero |
| 6 | 12/12 | Recomendar agir antes (B) como base e testar a pausa no cancelamento (A). Cupom fora | Só A; só B; cupom no top 10% a 30% ou para todos | Bernardo; plano aprovado pelo grupo; Marcelo aprovou o PR #10 | B tem efeito medido em sorteio; A precisaria de mais de 10 pontos de reversão, nunca testados, para empatar; cupom reduz o ganho |
| 7 | 12/12 | Testar o CS no top 10% de risco, metade em controle, com 10% dos elegíveis sem mensagem | Top 20% no CS; 20% ou nenhum controle | Grupo 04 (registrado por Bernardo) | Top 20% passa a capacidade do CS; sem controle não há como medir |

## A confirmar pelo grupo antes da entrega

- Quem defendeu cada alternativa descartada nas decisões 1 a 3, 5 e 7.
- A escolha dos 3 clientes do deck e o critério de valor dos segmentos (margem mensal em risco), ainda propostos pela análise.
- O critério de exclusão da pausa: 195 elegíveis no retrato de 30/09 contra a projeção de 2.455.
