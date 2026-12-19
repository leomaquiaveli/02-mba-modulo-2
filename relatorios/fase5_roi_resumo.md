# Fase 5 · Campanha, threshold e ROI: resumo

- **Código:** `notebooks/05_campanha_e_roi.ipynb` (roda depois dos notebooks 01 a 04).
- **Planilha com fórmulas:** `relatorios/fase5_roi.xlsx` (abas Premissas, Base, Cenarios, Sensibilidade, LTV e KPIs; só agregados).
- **Figuras:** `relatorios/figuras/fase5_*.png`.
- **Decisões:** `decisoes.md`, seção "Fase 5".

## 1. Recomendação

**Agir antes (B) como base, com um teste barato no cancelamento (A).**

| Camada | Quem | O quê |
|---|---|---|
| Base | grupo B elegível (6.517): 5.865 recebem e 652 ficam sem mensagem, para medir | desafio por push e e-mail |
| Alto toque, em teste | top 10% de risco (652, a partir de 22%): metade controle | contato do CS |
| Teste A | quem desliga a renovação: metade controle | pausa na tela do site e push no intervalo da loja |
| Fora | "Sem treino na janela" e "Afastando-se" | nenhuma mensagem |
| Trilha própria | cobrança recusada (23) | recuperação de pagamento |

**Cupom não entra:** somado ao desafio, não se paga em nenhum corte.

## 2. A campanha de 10/08 (sorteio; 51 dias de observação)

- No grupo B, a saída foi de 11,4% no controle, 6,4% com cupom, 7,6% com desafio e 8,9% com conteúdo.
- No terço de maior risco, cupom e desafio levaram a saída de 18,8% para 12,4%.
- Em quem estava **sem treino na janela**, a parcela que saiu ou desligou a renovação foi de 9% para 32% a 36% com mensagem.
- Nenhuma cobrança com desconto aparece no grupo cupom; o custo da oferta foi suposto cheio.

## 3. ROI em 60 dias (novembro e dezembro)

| | Pessimista | Realista | Otimista |
|---|---:|---:|---:|
| Saídas evitadas | 113 | 321 | 530 |
| Receita preservada (6 meses) | R$ 18,4 mil | R$ 53,9 mil | R$ 89,5 mil |
| Custo total | R$ 7,1 mil | R$ 7,1 mil | R$ 7,1 mil |
| Ganho líquido | R$ 11,3 mil | R$ 46,8 mil | R$ 82,4 mil |
| ROI (ganho ÷ custo) | 1,6 | 6,6 | 11,7 |
| Payback | 2 meses | 1 mês | 1 mês |

**Só com o que foi medido** (desafio, sem contar CS nem pausa), o ganho realista é de **R$ 32,7 mil**.

- **Custo:** CS R$ 5.868, infraestrutura R$ 1.000, IA R$ 116 e envios R$ 71. São cerca de R$ 3,5 mil por mês, dentro dos R$ 40 mil.
- **O CS, sozinho, não se paga no cenário realista** (custa R$ 5,9 mil e preserva R$ 2,7 mil). Ele está no plano para medir um efeito desconhecido; precisa reduzir a saída em 11 p.p. para se pagar em 6 meses.
- **LTV em risco no grupo B elegível:** R$ 374 mil.
- **Por que não gastar os R$ 40 mil:** a oferta que consumiria o orçamento (cupom) não se paga, e o desafio não tem custo de oferta.

## 4. Sensibilidade (ganho realista de R$ 46,8 mil)

| Se... | Ganho vira |
|---|---:|
| o valor for contado em 3 meses / 12 meses | R$ 26,9 mil / R$ 76,2 mil |
| o efeito do desafio for o limite inferior / superior do intervalo | R$ 25,4 mil / R$ 68,3 mil |
| CS e pausa não tiverem efeito | R$ 32,7 mil |
| só metade da fila for executada | R$ 22,9 mil |
| o efeito do desafio for metade do medido | R$ 26,9 mil |

- **Premissa mais frágil:** o efeito do desafio vem de uma única campanha. O plano inteiro se paga só com ele a partir de uma redução relativa de 5,9% (medida: 33%).
- O preço da IA quase não muda o resultado.

## 5. A objeção mais forte e a resposta

"Agir no cancelamento fala com quem já decidiu sair, e agir antes gasta contato com quem ficaria de qualquer jeito."

- O contato antecipado custa pouco, porque não há oferta.
- Quem já tinha desligado não voltou mais por receber mensagem (4,0% no controle; 1,1% a 2,1% com mensagem, intervalos cruzando zero).
- Dos 702 da fila "recuperar já" em 30/09, só 231 ainda são assinantes em 01/11.

## 6. Acompanhamento

| Quando | O que olhar | Gatilho |
|---|---|---|
| Semana 2 | desligamentos entre contatados e controle; custo de IA medido | parar se os contatados desligarem mais |
| Semana 6 | reversão pela pausa | encerrar se não for maior que no controle |
| Semana 8 | saída do grupo B contra o controle; efeito do CS | revisar se o desafio render menos de 2 p.p. |
| Semana 10 | payback e decisão de manter, ajustar ou parar | — |

## 7. Relação com as fases anteriores

- A Fase 3 sugeriu "Afastando-se" como alvo principal da campanha, antes de haver resultado do sorteio. Na campanha de agosto, o efeito da mensagem nesse grupo foi negativo no total e inconclusivo dentro do grupo B (536 pessoas, intervalos que cruzam zero); por prudência, ele **fica fora da mensagem** e deve ser testado à parte. Vale o resultado da Fase 5.
- "Sem treino na janela": a Fase 3 pedia um teste separado. A campanha mostrou que a mensagem aumentou a saída ou o desligamento da renovação (9% para 32% a 36%), então ele também fica fora.
- Os números da Fase 4 (6.928 no grupo B, 1.618 saídas previstas) são os usados aqui, sem alteração.

## 8. Limites

- Efeito medido em 51 dias, em push e e-mail; não se observou a renovação do anual.
- As pontuações são de 30/09; é preciso pontuar de novo antes de enviar.
- Custos de IA e de infraestrutura são premissas aceitas pelo grupo, a substituir pelo que a Issue #4 medir.
- Os efeitos de CS e pausa (5 p.p. e 5% no realista) são hipóteses aceitas pelo grupo, não medições.
- O controle sem mensagem é sorteado fora do top 10%; no topo, a comparação é entre desafio com e sem CS.
- Os "três clientes reais" do deck saem da base da Vitaliza, que é a que o modelo pontua.
- A redução relativa é a média do grupo B; não há estimativa confiável por segmento.
