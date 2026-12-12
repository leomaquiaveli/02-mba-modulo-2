# Campanha, threshold no Grupo B e modelo financeiro de ROI

<!-- Arquivo de trabalho da Issue #3. Antes de abrir o PR, este texto vira a descrição dele e o arquivo é apagado. -->

Resolve a Issue #3 (Frente 2). Revisores: @leomaquiaveli e @marcelotagliari. Destino: `develop`.

## Objetivo

Analisar a campanha de 10/08 e montar o modelo financeiro da retenção dentro do teto de R$ 40 mil por mês,
com todos os números gerados por código versionado.

## Entradas

- Segmentos da Fase 3 e `saidas/scores_20260930.parquet` da Fase 4 (gerados pelos notebooks 01 a 04; ficam fora do Git).
- `campanha_ago26.csv` e os eventos de assinatura.
- Premissas do case em `documentos/enunciado_e_guias/premissas.md` e guia do Artefato 2.

## Tarefas

### 1. Preparar
- [x] Instalar o `requirements.txt` e rodar os notebooks 01 a 04.
- [x] Conferir com o resumo da Fase 4: 1.618 saídas previstas e 6.928 assinantes na fila "Prevenir".

### 2. Campanha
- [x] Comparar os 4 grupos (desafio, cupom, conteúdo, controle) com intervalo de confiança de 95%.
- [x] Abrir por grupo A/B/C, segmento, plano e faixa de risco medida antes de 10/08.
- [x] Dizer o que a campanha não permite afirmar (janela de 51 dias; anual quase não renova nela).
- [x] Identificar quem não contatar.

### 3. Threshold no Grupo B
- [x] Calcular o valor esperado de cada contato (risco × efeito da ação × margem − custo).
- [x] Respeitar R$ 40 mil por mês, 1.500 WhatsApp e 300 atendimentos de CS.
- [x] Informar precisão, recall, alcance e quem fica de fora, com o motivo.
- [x] Avisar os donos das Issues #4 e #5 sobre a fila e o corte assim que definidos.

### 4. As duas apostas
- [x] Comparar agir no cancelamento (Grupo A) e agir antes (Grupo B): impacto, alcance, risco e Strava.
- [x] Responder à objeção mais forte contra o caminho recomendado, com número.

### 5. ROI
- [x] Receita preservada, custo de canais, ofertas e IA (tokens e infraestrutura), LTV em risco e payback.
- [x] Três cenários (pessimista, realista, otimista), mudando só o efeito da ação.
- [x] Sensibilidade: o que acontece se a premissa mais frágil falhar.
- [x] Pelo menos uma premissa justificada com dado do grupo.
- [x] KPIs, ponto de reavaliação e métricas de acompanhamento.
- [x] Planilha com as fórmulas abertas, só com agregados.

### 6. Entregas
- [x] `notebooks/05_campanha_e_roi.ipynb`, rodando do início ao fim.
- [x] `relatorios/figuras/fase5_*.png`
- [x] `relatorios/fase5_roi_resumo.md`
- [x] Decisões em `decisoes.md`, com alternativas descartadas, quem defendeu e a evidência.
- [x] Registro de uso de IA (ferramenta, para quê, o que foi mantido ou descartado).

## Cuidados

- Nada posterior a 30/09/2026 entra na análise.
- A previsão cobre 01/10 a 29/11 e o plano é de novembro e dezembro: parte da fila de recuperação expira antes da ação.
- Nenhum efeito de campanha é assumido sem evidência, e nenhuma conversão é de 100%.
- Nada linha a linha nem dado bruto vai para o Git.

## Decisões em aberto (do grupo)

- [x] Threshold, caminho recomendado e premissas do ROI (aprovados pelo grupo; 10% sem mensagem).
- [x] Base dos "três clientes reais": base da Vitaliza.
- [ ] Frase de precisão ou recall de 24/11 e threshold defendido antes da calibração (o grupo vai buscar).

## O que mudou

- **Notebook novo** `notebooks/05_campanha_e_roi.ipynb`: campanha de agosto, threshold no grupo B, apostas A x B e ROI.
- **Campanha:** no grupo B, a saída foi de 11,4% no controle, 6,4% com cupom, 7,6% com desafio e 8,9% com conteúdo.
  Quem estava sem treino na janela desligou muito mais a renovação ao receber mensagem (9% para 32% a 36%).
- **Plano:** desafio para o grupo B elegível (6.517, com 652 sem mensagem como controle); CS em teste no top 10% de risco (326 tratados, 326 em controle);
  pausa em teste para quem desliga a renovação. Cupom não entra, porque somado ao desafio não se paga.
- **ROI de novembro e dezembro:** realista, R$ 53,9 mil preservados e R$ 7,1 mil de custo; só com o efeito medido,
  ganho de R$ 32,7 mil. Planilha com fórmulas em `relatorios/fase5_roi.xlsx`.
- **Também:** `relatorios/fase5_roi_resumo.md`, `relatorios/fase5_uso_de_ia.md`, figuras `fase5_*`, seção Fase 5 em
  `decisoes.md` e `openpyxl` no `requirements.txt`.

## Como os números foram conferidos

**Base de partida (notebooks 01 a 04, Python 3.14.7):** `saidas/scores_20260930.parquet` com 14.753 assinantes,
1.618 saídas previstas, filas de 6.928 (prevenir), 702 (recuperar já), 1.548 (antes do aniversário) e 5.575
(sem ação), e os mesmos riscos por segmento do resumo da Fase 4. As figuras regeradas saíram idênticas às versionadas.

**Notebook 05:** roda do zero depois dos notebooks 01 a 04; a planilha, recalculada no Excel, dá os mesmos valores
do notebook, sem células com erro. Reprodução, na pasta `notebooks/`:

```bash
for n in 01 02 03 04 05; do ../.venv/Scripts/python -m nbconvert --to notebook --execute --output-dir ../dados/execucao $n*.ipynb; done
```
