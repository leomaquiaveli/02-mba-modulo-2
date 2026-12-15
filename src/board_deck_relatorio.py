"""Frente 4 · Gera relatorios/RELATORIO_TECNICO_FINAL.md.

Os números vêm de relatorios/board_deck/numeros.json ou de um trecho de documento do projeto que o
script confere antes de citar (função `doc`). Rodar depois de src/board_deck_numeros.py:

    .venv/Scripts/python.exe src/board_deck_relatorio.py
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
REL = RAIZ / "relatorios"
D = json.loads((REL / "board_deck" / "numeros.json").read_text(encoding="utf-8"))


def n(chave):
    return D["numeros"][chave]["valor"]


def br(v, casas=0):
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mil(v):
    return f"R$ {br(v / 1000, 1)} mil"


def doc(arquivo, trecho):
    """Devolve o trecho, depois de conferir que ele está no documento citado."""
    assert trecho in (RAIZ / arquivo).read_text(encoding="utf-8"), f"{arquivo} não contém {trecho!r}"
    return trecho


def tabela(cab, linhas):
    return "\n".join(["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)] +
                     ["| " + " | ".join(str(c) for c in l) + " |" for l in linhas])


F1, F2 = "relatorios/fase1_preparacao_resumo.md", "relatorios/fase2_exploracao_resumo.md"
F3, F4 = "relatorios/fase3_segmentos_resumo.md", "relatorios/fase4_modelo_resumo.md"
F5, F6 = "relatorios/fase5_roi_resumo.md", "relatorios/fase6_genai_comunicacao.md"
rec = D["reconciliacao_setembro"]
limpo, fuso = rec["limpo (fuso + duplicatas), usado pelo grupo"], rec["bruto, com o fuso do Garmin corrigido"]
segs = D["segmentos"]

geral = [r for r in D["campanha"]["geral"]]
nomes_braco = {"desafio": "Desafio", "cupom": "Cupom", "conteudo": "Conteúdo", "qualquer mensagem": "Qualquer mensagem"}
campanha_linhas = [[r["desfecho"], nomes_braco[r["braço"]], f"{br(r['controle %'], 1)}%", f"{br(r['tratado %'], 1)}%",
                    br(r["redução p.p."], 1), f"{br(r['IC inf'], 1)} a {br(r['IC sup'], 1)}",
                    "-" if r["p (Holm)"] != r["p (Holm)"] or r["p (Holm)"] is None
                    else f"{r['p (Holm)']:.3g}".replace(".", ",")] for r in geral]
linhas_b = [[nomes_braco[r["braço"]], f"{br(r['controle %'], 1)}%", f"{br(r['tratado %'], 1)}%", br(r["redução p.p."], 1),
             f"{br(r['IC inf'], 1)} a {br(r['IC sup'], 1)}"] for r in D["campanha"]["grupo_b"] if r["desfecho"] == "saiu"]
assert len(linhas_b) == 3
CEN = ["pessimista", "realista", "otimista"]
roi = lambda rot, chave, f: [rot] + [f(n(f"roi.{chave}_{c}")) for c in CEN]

TEXTO = f"""# Vitaliza · Relatório técnico final · Grupo 04

Data de corte: 30/09/2026. Dados do case, fictícios. Arquivo gerado por `src/board_deck_relatorio.py`; não editar à mão.

## 1. Pergunta e conclusão

Em quem agir, com qual mensagem e quanto isso rende, dentro de {mil(n('case.orcamento'))} por mês de CRM.

Conclusão proposta pela análise, a confirmar pelo grupo: agir antes do cancelamento com o desafio do app, sem desconto, para {br(n('fila.elegiveis'))} assinantes elegíveis, e testar em grupos pequenos o contato do CS e a pausa da assinatura. No cenário realista, o plano custa {mil(n('roi.custo_total_realista'))} em dois meses e preserva {mil(n('roi.receita_realista'))}.

## 2. Situação

- Pagantes ativos em 30/09: {br(n('base.ativos'))}, {br(n('base.pct_anual'), 1)}% no anual e {br(n('base.pct_loja'), 1)}% cobrados pela loja.
- Churn mensal: {br(n('base.churn_2025'), 1)}% em 2025 e {br(n('base.churn_2026'), 1)}% de janeiro a setembro de 2026, com {br(n('base.pior_mes'), 1)}% em abril e {br(n('base.churn_set'), 1)}% em setembro.
- Perdas médias em 2026: {br(n('base.perdas_mes_2026'))} por mês. CAC: R$ {br(n('case.cac'))}.
- Saídas de junho a setembro: {br(n('base.saidas_jun_set'))}, sendo {br(n('base.saidas_loja'))} pela loja e {br(n('base.saidas_site'))} pelo site.

Origem: [numeros.md](board_deck/numeros.md), calculado de `dados/brutos/assinaturas.csv`.

## 3. Preparação dos dados

Notebook [01](../notebooks/01_preparacao_uso_e_base.ipynb); decisões em [decisoes.md](../decisoes.md).

- O uso vem de `atividades.parquet`, com todas as origens. `uso_mensal` {doc(F1, "Coincide com a origem `app` em 91,5% dos usuário-mês").replace("Coincide", "coincide")}.
- O Garmin grava em UTC e foi convertido para Brasília.
- Removidas {doc(F1, "**9.426**").strip("*")} cópias de treino entre app e relógio e {doc(F1, "**1.941**").strip("*")} cobranças repetidas.
- Treinos de setembro por pagante: {br(limpo['0'])} sem treino, {br(limpo['1 a 4'])} com 1 a 4 e {br(limpo['5 ou mais'])} com 5 ou mais.
- A correção do Artefato 1 cita {br(fuso['1 a 4'])} no grupo de 1 a 4 treinos. Esse número corrige o fuso sem remover duplicatas; o grupo remove as duplicatas e adota {br(limpo['1 a 4'])}.

## 4. Exploração

Notebook [02](../notebooks/02_exploracao_assinantes.ipynb). O churn não entra nesta etapa.

- {doc(F2, "**51,5%** treinam menos da metade dos dias por semana que declararam").replace("**", "")}.
- {doc(F2, "69% treinaram nos três meses")}; {br(737)} pagantes não treinaram de julho a setembro.

## 5. Segmentação

Notebook [03](../notebooks/03_segmentacao_kmeans.ipynb). K-Means sobre oito variáveis de comportamento, com k = 5, mais o grupo sem treino na janela. A silhueta é baixa ({doc(F3, "0,22–0,24")}), então os grupos são perfis típicos, com fronteiras difusas. Estabilidade: {doc(F3, "ARI ≥ 0,99")}. O churn só é lido depois.

{tabela(["Segmento", "Pagantes", "% da base", "% anual", "Treinos/mês (mediana)", "Churn real 60 d", "Saídas esperadas 60 d"],
        [[s["segmento"], br(s["pagantes"]), br(s["pct_base"], 1), s["pct_anual"], br(s["treinos_mes_mediana"], 1),
          f"{br(s['churn_real_60d_pct'], 1)}%", br(s["saidas_esperadas_60d"])] for s in segs])}

## 6. Modelo de churn

Notebook [04](../notebooks/04_modelo_churn.ipynb) e [retratos_churn.py](../src/retratos_churn.py). Separação no tempo: treino nos retratos de março a maio, validação em 31/07, previsão de 30/09 a 29/11.

- Quem desligou a renovação e vence na janela sai em {doc(F4, "**98%**").strip("*")} dos casos. Por isso o modelo atua só no grupo B (renovação ligada e vencimento em 60 dias), com regressão logística.
- Validação no grupo B: {doc(F4, "| AUC | 0,68 |").strip("| ").replace(" | ", " ")}. Capturar 20% de maior risco alcança 41% das saídas. O modelo prioriza; não prevê com certeza quem sai.
- Saídas esperadas em 60 dias: {br(n('modelo.saidas_esperadas'))}.

## 7. Campanha de 10/08

Notebook [05](../notebooks/05_campanha_e_roi.ipynb), seções 1 a 6. Sorteio em quatro braços; intervalos de 95% e correção de Holm para três comparações; observação de 51 dias.

Base sorteada inteira:

{tabela(["Desfecho", "Braço", "Controle", "Tratado", "Redução (p.p.)", "IC 95%", "p (Holm)"], campanha_linhas)}

Na base inteira, o efeito do desafio sobre a saída não é significativo. A política usa o grupo B (renovação ligada e vencimento em 60 dias), que é o público do contato:

{tabela(["Grupo B, saída", "Controle", "Tratado", "Redução (p.p.)", "IC 95%"], linhas_b)}

Esse recorte é exploratório: não entra na correção de Holm. A semana 8 do plano serve para confirmá-lo.

- Em quem estava sem treino na janela (base inteira, renovação ligada), a mensagem aumentou a saída ou o desligamento da renovação, {doc(F5, "de 9% para 32% a 36%")}.
- Em "Afastando-se", o sinal vai na mesma direção, com intervalos que cruzam zero.
- Nenhuma cobrança com desconto aparece no grupo cupom; o custo da oferta foi suposto cheio.

## 8. Política de contato e threshold

- Fila de 30/09: {br(n('fila.grupo_b'))} no grupo B; {br(n('fila.elegiveis'))} elegíveis; {br(n('fila.trilha_desafio'))} recebem o desafio e {br(n('fila.trilha_sem_mensagem_controle_'))} ficam sem mensagem, para medir; {br(n('fila.trilha_sem_contato'))} sem contato e {br(n('fila.trilha_pagamento'))} em recuperação de pagamento.
- Alto toque em teste: risco a partir de {br(n('threshold.top10_corte'), 1)}% (top 10%), com {br(n('fila.teste_cs'))} em CS e {br(n('fila.teste_controle'))} em controle. Precisão de {br(n('threshold.top10_precisao'), 1)}% e recall de {br(n('threshold.top10_recall'), 1)}% no controle de 31/07.
- Cupom descartado: no top 10%, o ganho cai de {mil(n('apostas.ganho_desafio_todos'))} para {mil(n('apostas.ganho_cupom_top10'))}.
- Caminho A (agir no cancelamento): alcance de {br(n('apostas.a_alcance'))} em 60 dias, {br(n('apostas.a_alcance_site'))} pelo site. Caminho B (agir antes): {br(n('apostas.b_alcance'))}. A empata com B se a reversão subir mais de 10 pontos, hipótese não testada.

## 9. Retorno financeiro

Notebook 05, seção 9, e [planilha com fórmulas](fase5_roi.xlsx). Receita preservada contada em 6 meses.

{tabela(["Novembro e dezembro", "Pessimista", "Realista", "Otimista"], [
    roi("Saídas evitadas", "saidas_evitadas", br),
    roi("Receita preservada", "receita", mil),
    roi("Custo total", "custo_total", mil),
    roi("Ganho líquido", "ganho", mil),
    roi("ROI (ganho ÷ custo)", "roi", lambda v: br(v, 1)),
    roi("Payback (meses)", "payback", br)])}

- Custo realista: CS {mil(n('roi.custo_cs_realista'))}, infraestrutura {mil(n('roi.custo_infra_realista'))}, IA R$ {br(n('roi.custo_ia_realista'))} e envios R$ {br(n('roi.custo_envios_realista'))}.
- Só com o efeito medido (desafio), o ganho é {mil(n('roi.so_desafio'))}. O plano se paga com o desafio a partir de {br(n('roi.break_even'), 1)}% de redução relativa da saída.
- Sensibilidade: limite inferior do intervalo do desafio, {mil(n('sensibilidade.desafio_ic_inferior'))}; metade do efeito, {mil(n('sensibilidade.desafio_metade'))}; metade da fila executada, {mil(n('sensibilidade.metade_fila'))}; saída do grupo B entre 11% e 16%, {mil(n('sensibilidade.saida_11'))} a {mil(n('sensibilidade.saida_16'))}.
- Premissas sem medição: efeito do CS e da pausa, preço da IA e infraestrutura.

## 10. Comunicação com IA generativa

Notebook [06](../notebooks/06_genai_briefing_retencao.ipynb) e [relatório da Fase 6](fase6_genai_comunicacao.md).

- Só dados agregados chegam ao modelo, um Qwen2.5 1.5B local. Tarifa de API igual a zero; CPU e revisão ainda sem medição.
- Teste A/B proposto: {br(n('genai.ab_padrao'))} com texto padrão e {br(n('genai.ab_adaptado'))} com texto adaptado.
- Pausa: {br(n('genai.pausa_elegiveis'))} elegíveis na simulação de 30/09, contra a projeção de {br(n('apostas.a_alcance'))} usada no retorno, que inclui fluxo futuro e outro critério. Alinhar antes do lançamento.
- Os textos gerados exigiram revisão editorial. {doc(F6, "Não houve envio, medição de efeito ou projeção de ganho no ROI.")}

## 11. Limites e pendências

- O efeito do desafio vem de uma única campanha, de 51 dias, e não observa a renovação do anual.
- O nível de risco vem de agosto e setembro; não há um ano anterior de treinos para medir sazonalidade.
- As pontuações são de 30/09 e precisam ser refeitas antes de cada envio.
- LGPD e disponibilidade da pausa nas lojas: conferir antes do primeiro envio.
- A confirmar pelo grupo: recomendação e threshold, escolha dos três clientes, critério de valor dos segmentos, critério de exclusão da pausa e autoria das decisões no [Anexo A](board_deck/anexo_a_diario_de_decisoes.md).

## 12. Como reproduzir

Python com as bibliotecas de `requirements.txt` e os dados em `dados/brutos/` (fora do Git). Na ordem:

1. Notebooks 01 a 05.
2. `python src/genai_mensagens_retencao.py` e notebook 06.
3. `python src/board_deck_numeros.py`
4. `python src/board_deck_slides.py`
5. `python src/board_deck_render.py`
6. `python src/board_deck_relatorio.py`
"""

(REL / "RELATORIO_TECNICO_FINAL.md").write_text(TEXTO, encoding="utf-8", newline="\n")
print(f"RELATORIO_TECNICO_FINAL.md: {len(TEXTO.splitlines())} linhas")
