# Vitaliza: premissas do case

> Extraído de `Vitaliza - Enunciado do case.pdf` (Inteli MBA · Módulo 2). A seção "Premissas de negócio" é a seção 03 do PDF; os fatos da base e as regras do case vêm das seções 01 e 02. Em caso de dúvida, o PDF é a referência.

## Datas e horizonte

- **Data de corte da base:** 30/09/2026. Exportação dos arquivos: 01/10/2026.
- **Horizonte de previsão:** probabilidade de cada assinante sair nos **60 dias seguintes ao corte, até 29/11/2026**.
- O modelo deve ser avaliado em dados que não viu no treino, com **separação no tempo**, e **sem usar informação posterior ao corte**.
- Os valores de negócio abaixo são os que o financeiro e o CRM usam para planejar **novembro e dezembro de 2026**.

## Fatos da base (seção 01)

- Lançamento: setembro de 2020. Modelo freemium; o Premium começa com **7 dias de teste**.
- 64.948 contas cadastradas; a maior parte usa só a versão grátis. Cerca de 4 em cada 10 contas têm relógio conectado.
- Assinantes pagantes: 8.540 no início de 2025, cerca de 13.200 no fim de 2025, **14.753 em 30/09/2026**.
- Dos 14.753 ativos no corte: **57% anual e 43% mensal**.
- Canal de cobrança: App Store 36,6%, Google Play 33,6%, cartão (site) 20,3%, Pix (site) 9,5%.
- No mensal, quem decide sair deixa de pagar no mês seguinte; no anual, só na renovação.
- **Churn mensal** (métrica da empresa) = assinaturas perdidas no mês ÷ assinantes ativos no início do mês.
  - Média de 5,6% ao mês em 2025 e de 6,6% de janeiro a setembro de 2026.
  - Pior mês: abril de 2026, com 1.154 perdas sobre 14.237 ativos no início do mês (8,1%).
  - Agosto de 2026: 5,9%. Setembro de 2026: 5,0%.
  - Base ativa no início de setembro de 2026: 14.319.

## Fatos relevantes para a análise (seção 02)

- Três fatos registrados em 2026, nenhum testado como causa da subida do churn: reajuste do mensal em 01/03/2026, início da pesquisa de saída em junho e campanha de retenção em 10/08/2026.
- Quem paga pela loja cancela fora do app. A Vitaliza recebe dois avisos sem motivo: renovação automática desligada e, no fim do período pago, assinatura expirada. Entre os dois, a pessoa continua assinante.
- De junho a setembro de 2026, 3.389 assinaturas terminaram: 2.271 pela loja e 1.118 pelo site. Só 353 responderam à pesquisa de saída (cerca de 10%): **viés de seleção**.
- Uma oferta na hora do cancelamento só alcança quem paga pelo site; para os outros ~70%, é preciso agir antes ou entre os dois avisos da loja.
- Campanha de 10/08/2026: 14.120 pagantes sorteados em 4 grupos (desafio, cupom, conteúdo, controle). Resultado nunca analisado.

## Premissas de negócio (seção 03)

### Preço e receita

| Item | Valor |
|---|---|
| Plano mensal (desde 01/03/2026) | R$ 39,90 |
| Plano mensal (até 28/02/2026) | R$ 34,90 |
| Plano anual | R$ 299,90 (equivale a R$ 24,99/mês, 37% menos que o mensal) |
| Anual com cupom de influenciador | R$ 239,90 no primeiro ano; preço cheio a partir da renovação |

O preço é o que o assinante paga, não o que a Vitaliza recebe:

| Canal | Taxa | Mensalidade de R$ 39,90 deixa | Anuidade de R$ 299,90 deixa |
|---|---|---|---|
| App Store / Google Play | 15% | R$ 33,92 | R$ 254,92 |
| Cartão (site) | 3,5% | R$ 38,50 | não informado no PDF |
| Pix Automático (site) | 0,99% | R$ 39,50 | não informado no PDF |

### Custo de servir e de adquirir

- **Custo de servir:** R$ 4,20 por assinante por mês (infraestrutura, conteúdo e suporte), enquanto a pessoa for assinante, use ou não o app.
- **CAC médio em 2026:** R$ 118 por assinante novo (cerca de três mensalidades e meia de receita líquida de um mensal da loja).

### Canais de contato (capacidades para nov. e dez. de 2026)

| Canal | Custo | Teto |
|---|---|---|
| Push | desprezível | no máximo 1 por assinante por semana |
| E-mail | R$ 0,01 por envio | sem limite prático |
| WhatsApp | R$ 0,40 por mensagem | 1.500 mensagens/mês (R$ 600 com o teto todo) |
| Ligação ou chat ativo do CS | R$ 18,00 por atendimento | 300 atendimentos/mês (R$ 5.400 com o teto todo) |

1.500 mensagens de WhatsApp alcançam cerca de 1 em cada 10 pagantes; 300 atendimentos, cerca de 1 em cada 50.

### Ofertas

| Oferta | Para | Custo |
|---|---|---|
| 30% de desconto por 3 meses | plano mensal | R$ 11,97/mês sobre R$ 39,90, ou R$ 35,91 nos três meses |
| 1 mês grátis no fim do ciclo | plano anual | R$ 25,00 de receita abatida |
| Pausa da assinatura por até 60 dias | qualquer plano | receita do período adiada |
| Plano de treino ou conteúdo personalizado | qualquer plano | sem custo direto |

Oferta dada a quem ficaria de qualquer jeito, ou a quem sairia de qualquer jeito, é custo sem retorno.

### Orçamento

- **Orçamento de CRM:** R$ 40.000 por mês, já contando os descontos concedidos.
- O custo de IA generativa (escrever mensagens, extrair informação de texto, ler imagens) **sai do mesmo orçamento**. Calcular pela tabela de preços do provedor escolhido pelo grupo.

### Regra de retorno

Só entra na conta a receita de quem ficou **por causa do contato**, menos o custo dos contatos e das ofertas. Quem ficaria de qualquer jeito não entra, e o cupom que recebeu é custo.
