## Retenção com IA generativa

Closes #4 · Integração com a Frente 2 em #3

### O que mudou

- O módulo da fase 6 conecta os seis segmentos, os scores e a fila da campanha aos briefings de push e e-mail. Somente agregados chegam ao modelo.
- O notebook 06 reproduz a seleção, o sorteio estratificado e o custo por destinatário. O relatório registra hipóteses por segmento, desenho A/B, versões revisadas e limitações.
- O repositório inclui exemplos originais e extratos de tokens por chamada. Os dados individuais continuam fora do Git.

### Como conferi os números

Executei 01 a 05 do commit `cb85308` da Frente 2 em cópia isolada, depois o notebook 06 e dez testes automatizados. Para reproduzir com os Parquets locais, executar `python -m unittest discover -s tests`, `python src/genai_mensagens_retencao.py` e o notebook 06.

- 14.753 pagantes → 6.928 no grupo B → 6.517 no desafio, 388 sem contato e 23 em pagamento.
- 652 preservados no experimento de CS. Os 5.865 restantes se dividem entre texto padrão (2.932) e adaptado (2.933).
- API local Qwen, dez chamadas na rodada v4, incluindo descartes. Foram 2.318 tokens de entrada e 1.123 de saída. Tarifa de API local igual a zero. Pilotos registrados separadamente.

### Pendências e revisão

Fernando, por favor confira a separação dos experimentos, as exclusões, os exemplos e o cálculo de custo para o ROI. O notebook 05 ainda depende da Frente 2. A revisão editorial é necessária porque o modelo local repetiu trechos e usou uma expressão inadequada. CPU, revisão e distribuição ainda precisam ser orçadas. Não houve disparo ou medição de efeito causal.
