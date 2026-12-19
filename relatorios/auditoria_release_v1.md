# Auditoria da release v1.0 · 19/12/2026

Checklist da issue 6: execução limpa dos notebooks, coerência dos números e varredura do repositório. Base auditada: `develop` depois do PR 15.

## 1. Execução dos notebooks do zero

Ambiente: Linux, Python 3.13.18, pandas 3.1.2, scikit-learn 1.10.0, xgboost 3.4.1. Dados: os 12 arquivos originais do case, em `dados/brutos/`. Comando: `src/preparar_dados.py` (notebooks 01 a 05) e, depois, o notebook 06.

| Notebook | Tempo | Comparação com as saídas do Git |
|---|---:|---|
| 01 · Preparação | 14 s | Contagens idênticas (14.753 pagantes; 9.430 pares duplicados; 150.572 linhas usuário × mês; 1.941 cobranças repetidas) |
| 02 · Exploração | 8 s | Idêntico |
| 03 · Segmentação | 18 s | Idêntico |
| 04 · Modelo | 22 s | Logística idêntica. Árvore e XGBoost mudam na 3ª casa decimal (ver abaixo) |
| 05 · Campanha e ROI | 9 s | Idêntico, incluindo cenários e sensibilidade. A planilha regenerada é igual até a 12ª casa |
| 06 · Briefing e mensagens | — | Roda sem erro e passa em todas as conferências internas |

Testes do app (`tests/test_app.py`): 24 aprovados. O app executa todas as células com os dados preparados.

**Árvore e XGBoost.** As sementes estão fixas. A diferença vem provavelmente das versões das bibliotecas, porque o `requirements.txt` só pede versões mínimas. A captura no top 10% da árvore de profundidade 5 passa de 18,7% para 18,9%; a do XGBoost de profundidade 4, de 22,7% para 22,5%. Nenhum número do deck depende desses dois modelos, e a escolha da logística não muda.

**Figuras.** Mesmo conteúdo. Mudam a fonte e alguns pixels no tamanho, por diferença de sistema operacional.

## 2. Origem dos números

Cada número do deck, do relatório técnico, dos anexos A e B e do resumo da fase 5 foi buscado nas saídas gravadas dos notebooks, em `saidas/*.json`, nos extratos de custo de tokens e na planilha. O que não apareceu foi conferido à mão.

| Documento | Números | Nas saídas ou na planilha | Conferidos à mão | Sem origem |
|---|---:|---:|---:|---:|
| Board deck (6 slides e 3 anexos) | 142 | 122 | 20 | 0 |
| Relatório técnico | 160 | 138 | 22 | 0 |
| Anexo A | 31 | 24 | 7 | 0 |
| Anexo B | 7 | 7 | 0 | 0 |
| Resumo da fase 5 | 46 | 37 | 9 | 0 |

Os conferidos à mão são premissas do case (CAC de R$ 118), contas simples (valor mensal por segmento, 924 × R$ 118, 3.540 + 3.756 + 2.756) ou valores arredondados em "mil" das células 25, 49 e 51 do notebook 05. As contagens por segmento do slide 5 (903, 1.679, 1.390 e 1.893) estão na célula 1 do notebook 06. Os três clientes do anexo foram conferidos na fila de 30/09: posições 452 (26,4%, sorteado para o CS), 2.634 (13,7%, fora do corte) e 795 (22,5%, sem contato).

## 3. Varredura do repositório

- Nenhum dado bruto nem arquivo com uma linha por usuário. Os CSVs versionados são extratos de custo de tokens, e as planilhas são agregadas.
- Nenhum identificador de usuário ou de pagamento em saída de notebook.
- Nenhum segredo nem `.env`. O único trecho parecido com chave fica dentro de uma imagem PNG embutida no notebook 03.
- Nenhum caminho local.

## 4. Mudanças feitas a partir da auditoria

- **Notebook 01:** as células 8, 16, 19 e 33 exibiam linhas com `user_id` e `pagamento_id`, apagadas à mão antes de cada commit. Agora não exibem linhas; as contagens continuam.
- **Notebook 06:** passou a ter as saídas gravadas (agregadas, sem identificador), para que as contagens do slide 5 tenham origem.
- **Board deck:** Strava e a pergunta do deck no slide 1; a diferença entre 24% e 33% de alcance da oferta em tela no slide 3; o peso dos recém-chegados no topo do score no slide 4; sinal, gatilho e prazo de resposta no slide 5; a origem dos três clientes no anexo.
- **Relatório técnico:** o resultado do boosting no teste dos mapas de calor.

## 5. Pontos em aberto

- O app grava no código o corte de 21,8% e uma faixa "médio" a partir de 10%, só no rótulo do risco (`app/app_retencao.py`). A decisão de contato vem da fila da fase 5.
- As versões das bibliotecas não estão fixadas.
