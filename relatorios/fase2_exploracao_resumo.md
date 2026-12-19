# Fase 2 · Quem são os assinantes da Vitaliza: resumo

Código: `notebooks/02_exploracao_assinantes.ipynb`. Gráficos: `relatorios/figuras/fase2_*.png`. Decisões: `decisoes.md`, seção "Fase 2".
Base: 14.753 pagantes em 30/09/2026, uso de jul–set/2026 com todas as origens (Fase 1). **O churn não entra nesta fase.**

## 1. Contrato

| | |
|---|---|
| Plano | 57,5% anual · 42,5% mensal |
| Canal de cobrança | 70,2% loja (App Store 36,6%, Google Play 33,6%) · 29,8% site (cartão 20,3%, Pix 9,5%) |
| Aquisição | orgânico 31,4% · influenciador 16,9% · Meta Ads 16,4% · indicação 15,1% · Google Ads 10,4% · parceria corporativa 9,8% |
| Tempo de casa | mediana de **8,6 meses**; **51%** começaram a pagar em 2026 e 82% em 2025–2026 |
| Cupom de influenciador | 1.040 já pagaram a anuidade com cupom (7,0%); 41,7% dos que vieram por influenciador |

O plano quase não muda com o canal. A exceção é **influenciador**, o único canal com mais mensais que anuais (54%).

## 2. O que declararam no cadastro

| Motivação (palavras-chave) | % dos pagantes | % no anual |
|---|---:|---:|
| Saúde clínica (colesterol, pressão, médico, dor) | 15,0 | 52 |
| Desempenho (pace, 10k, planilha, evoluir) | 13,6 | **74** |
| Bem-estar (ansiedade, sono, disposição) | 13,4 | 49 |
| Peso e estética | 13,0 | 56 |
| Companhia (grupo, namorado, trabalho) | 12,3 | 56 |
| Sem resposta útil | 30,1 | 57 |

Nível declarado: intermediário 40%, iniciante 36%, avançado 17%.

## 3. Declarado × real (candidata a tese do grupo)

Quase ninguém cumpre o que prometeu no cadastro: **51,5%** treinam menos da metade dos dias por semana que declararam, e só **5%** treinam mais. O real cresce devagar com o declarado: quem prometeu 7 dias treina ~3,3 (mediana), quem prometeu 2 treina ~1,1. A promessa mede **intenção**, não hábito. A relação com o risco de saída fica para depois do K-Means.

## 4. Como treinam (jul–set)

- **Regularidade alta:** 69% treinaram nos três meses; 5% (737) não treinaram nenhuma vez.
- **Volume:** mediana de 7,7 treinos por mês e 20 dias ativos em 90 dias.
- **Ambiente em três terços:** quase só indoor 32%, misto 36%, quase só ar livre 32%.
- **Relógio:** 62% de quem treina nunca usa; 4% usam sempre.
- **Companhia:** só 7,7% treinaram acompanhados alguma vez.
- **Rede:** mediana de 1 seguidor e 1 post em 90 dias; cerca de 25% sem nenhum.
- **Demografia (só descrição):** idade mediana de 47 anos, 50% mulheres, 49% em SP.

## 5. O que a Fase 3 (K-Means) recebe

- **Candidatas:** comportamento de treino, uso do app e rede. Contrato e demografia ficam para **descrever** os grupos.
- **Redundância:** treinos por mês, dias ativos e minutos têm ρ ≥ 0,96; fica só uma.
- **Transformação proposta:** log1p nas assimétricas (minutos, recência, sessões, rede), corte no p99, z-score.
- **Decisão em aberto:** como tratar os 5% sem treino nas variáveis de proporção (0 ÷ 0). As opções são um grupo à parte ou um valor neutro.
- **Pouca variação:** companhia e rede variam pouco e talvez não ajudem a separar grupos.

Tabela pronta: `dados/processados/pagantes_explorados_20260930.parquet` (14.753 × 35).
