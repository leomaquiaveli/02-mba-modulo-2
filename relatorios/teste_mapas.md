# Os mapas de calor melhoram a previsão? (objetivo 5, parte de imagem)

**Resposta:** lidos por contagem de pixels, não melhoram o modelo escolhido. Recomendamos não pagar
por uma leitura mensal com IA sem antes mostrar, numa amostra, que ela acha o que a contagem não achou.

## O que foi feito

- **Imagens:** `heatmaps_2026-07-31.zip`, 12.426 mapas de 192×192 (o ZIP traz ainda 5 arquivos de
  sistema do macOS, ignorados).
- **Variáveis por mapa:** pixels de rota; parte intensa e média (mais amarelo, mais passagens);
  parte da rota perto de parque, água e avenida; espalhamento; número de trechos; quadras visitadas;
  repetição.
- **Pessoas:** grupo B de 31/07 com mapa: 6.308 → 6.003, com 644 saídas em 60 dias.
- **Comparação:** o mesmo modelo com e sem as variáveis, nas mesmas divisões (3 repetições de
  validação cruzada de 5 partes). Intervalo de 95% por reamostragem de pessoas.

## Resultado

| Modelo | AUC sem mapas | AUC com mapas | Ganho (IC 95%) | PR-AUC sem → com |
|---|---:|---:|---|---|
| Regressão logística (a escolhida) | 0,687 | 0,686 | −0,001 (−0,007 a 0,004) | 0,266 → 0,265 |
| Boosting | 0,667 | 0,679 | +0,012 (0,002 a 0,023) | 0,220 → 0,239 |

As variáveis dos mapas sozinhas chegam a AUC 0,53 (0,50 é sorteio).

## Como ler

- Na logística, o ganho é zero dentro da margem de erro.
- No boosting há um ganho pequeno, mas o resultado com mapas ainda fica abaixo da logística sem
  mapas. A escolha do modelo não muda.

## Limites

- Só há mapas de 31/07 e 30/09, e apenas 31/07 tem o desfecho. A comparação é feita dentro de um
  retrato, sem separação no tempo como no modelo principal (notebook 04). Por isso as AUCs não se
  comparam com as dele.
- A leitura por IA generativa, que o enunciado pede comparar com a contagem de pixels, **não foi
  testada**.
- A parte de **texto** do objetivo 5 continua em aberto.
- O teste vale para as 6.003 pessoas com mapa: só quem treinou ao ar livre tem imagem.

## Reproduzir

`python src/teste_mapas.py` (cerca de 1 minuto e meio). Grava os números em
`saidas/teste_mapas.json`, só agregados. Não usa API nem tem custo.
