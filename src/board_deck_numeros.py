"""Frente 4 · Números do Board Deck e do relatório final, cada um com a sua origem.

Lê os dados brutos, as tabelas dos notebooks 01 a 05 e as saídas já gravadas nos notebooks, e grava
relatorios/board_deck/numeros.json e numeros.md (só agregados). Rodar depois dos notebooks 01 a 05:

    .venv/Scripts/python.exe src/board_deck_numeros.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
sys.stdout.reconfigure(encoding="utf-8")
import retratos_churn as rc  # noqa: E402

BR, PROC, SAIDAS = RAIZ / "dados" / "brutos", RAIZ / "dados" / "processados", RAIZ / "saidas"
DESTINO = RAIZ / "relatorios" / "board_deck"
CORTE = pd.Timestamp("2026-09-30")
NUM = {}


def reg(secao, chave, rotulo, valor, origem, unidade=""):
    if isinstance(valor, np.integer):
        valor = int(valor)
    elif isinstance(valor, np.floating):
        valor = float(valor)
    NUM[f"{secao}.{chave}"] = {"secao": secao, "rotulo": rotulo, "valor": valor,
                               "unidade": unidade, "origem": origem}


# ---------- 1. premissas do case (cada valor é conferido no texto de premissas.md)
PREM = (RAIZ / "documentos" / "enunciado_e_guias" / "premissas.md").read_text(encoding="utf-8")


def case(chave, rotulo, valor, trecho, unidade=""):
    assert trecho in PREM, f"premissas.md não contém: {trecho!r}"
    reg("case", chave, rotulo, valor, f"documentos/enunciado_e_guias/premissas.md: \"{trecho}\"", unidade)


case("cac", "CAC médio em 2026", 118, "**CAC médio em 2026:** R$ 118", "R$")
case("custo_servir", "Custo de servir por assinante por mês", 4.20, "R$ 4,20 por assinante por mês", "R$")
case("orcamento", "Orçamento de CRM por mês (inclui IA e descontos)", 40000, "R$ 40.000 por mês", "R$")
case("preco_mensal", "Plano mensal", 39.90, "R$ 39,90", "R$")
case("preco_anual", "Plano anual", 299.90, "R$ 299,90", "R$")
case("liquido_loja", "Mensalidade líquida na loja", 33.92, "R$ 33,92", "R$")
case("teto_whatsapp", "Teto de WhatsApp por mês", 1500, "1.500 mensagens/mês", "mensagens")
case("pesquisa_respostas", "Respostas à pesquisa de saída, junho a setembro", 353, "Só 353 responderam à pesquisa de saída", "pessoas")
case("teto_cs", "Teto de atendimentos do CS por mês", 300, "300 atendimentos/mês", "atendimentos")

# ---------- 2. base, churn mensal e saídas (dados brutos, sem contas de teste)
D = rc.carrega(RAIZ)
ass = D["ass"]
FONTE_ASS = "dados/brutos/assinaturas.csv (sem contas @vitaliza.com.br), src/board_deck_numeros.py"

linhas = []
for mes in pd.period_range("2025-01", "2026-09", freq="M"):
    ini = mes.start_time - pd.Timedelta(days=1)          # último dia do mês anterior
    fim = mes.end_time.normalize()
    ativos = ((ass.inicio <= ini) & (ass.data_fim.isna() | (ass.data_fim > ini))).sum()
    perdas = ((ass.inicio <= ini) & (ass.data_fim > ini) & (ass.data_fim <= fim)).sum()  # regra do case
    linhas.append((str(mes), int(ativos), int(perdas), perdas / ativos * 100))
mensal = pd.DataFrame(linhas, columns=["mes", "ativos_inicio", "perdas", "churn_pct"])
# conferência com o enunciado: abril e setembro de 2026
assert mensal.set_index("mes").loc["2026-04", ["ativos_inicio", "perdas"]].tolist() == [14237, 1154]
assert mensal.set_index("mes").loc["2026-09", ["ativos_inicio", "perdas"]].tolist() == [14319, 714]
ativos_corte = int(((ass.inicio <= CORTE) & (ass.data_fim.isna() | (ass.data_fim > CORTE))).sum())
assert ativos_corte == 14753, ativos_corte
reg("base", "ativos", "Assinantes pagantes ativos em 30/09/2026", ativos_corte, FONTE_ASS, "pessoas")
for ano in ("2025", "2026"):
    m = mensal[mensal.mes.str.startswith(ano)]
    reg("base", f"churn_{ano}", f"Churn mensal médio {ano}" + (" (jan a set)" if ano == "2026" else ""),
        round(m.churn_pct.mean(), 1), FONTE_ASS, "%")
    reg("base", f"perdas_mes_{ano}", f"Assinaturas perdidas por mês, média {ano}",
        round(m.perdas.mean()), FONTE_ASS, "pessoas")
pior = mensal.loc[mensal.churn_pct.idxmax()]
reg("base", "pior_mes", f"Pior mês de churn ({pior.mes})", round(pior.churn_pct, 1), FONTE_ASS, "%")
reg("base", "churn_set", "Churn de setembro de 2026",
    round(mensal.churn_pct.iloc[-1], 1), FONTE_ASS, "%")

q = ass[(ass.data_fim >= "2026-06-01") & (ass.data_fim <= CORTE)]
loja = q.canal_cobranca.isin(["app_store", "google_play"])
reg("base", "saidas_jun_set", "Assinaturas terminadas de junho a setembro", len(q), FONTE_ASS, "pessoas")
reg("base", "saidas_loja", "  das quais pela loja", int(loja.sum()), FONTE_ASS, "pessoas")
reg("base", "saidas_site", "  das quais pelo site", int((~loja).sum()), FONTE_ASS, "pessoas")
ativos = ass[(ass.inicio <= CORTE) & (ass.data_fim.isna() | (ass.data_fim > CORTE))]
reg("base", "pct_loja", "Pagantes ativos cobrados pela loja",
    round(ativos.canal_cobranca.isin(["app_store", "google_play"]).mean() * 100, 1), FONTE_ASS, "%")
reg("base", "pct_anual", "Pagantes ativos no plano anual",
    round((ativos.plano_atual == "anual").mean() * 100, 1), FONTE_ASS, "%")

# ---------- 3. segmentos descritos como pessoas
seg = pd.read_parquet(PROC / "segmentos_20260930.parquet")
sc = pd.read_parquet(SAIDAS / "scores_20260930.parquet")
s31 = pd.read_parquet(PROC / "segmentos_20260731.parquet")
assert len(seg) == len(sc) == 14753
margem = {"app_store": 33.92, "google_play": 33.92, "web_cartao": 38.50, "web_pix": 39.50}
canais_site = sorted(set(seg.canal_cobranca) - {"app_store", "google_play"})
assert len(canais_site) == 2, canais_site
x = seg.merge(sc[["user_id", "prob_churn_60d", "grupo"]], on="user_id", validate="1:1")
assert len(x) == 14753
x["loja"] = x.canal_cobranca.isin(["app_store", "google_play"])
# margem mensal líquida por pagante: mensalidade líquida (premissas.md) ou anuidade/12 sem a taxa do canal
TAXA = {"app_store": 0.15, "google_play": 0.15, "web_cartao": 0.035, "web_pix": 0.0099}
x["margem_mes"] = np.where(x.plano_atual == "anual", 299.90 * (1 - x.canal_cobranca.map(TAXA)) / 12,
                           x.canal_cobranca.map(margem)) - 4.20
segmentos = []
for nome, g in x.groupby("segmento"):
    real = s31[s31.segmento == nome].churn_60d
    segmentos.append({
        "segmento": nome,
        "pagantes": len(g),
        "pct_base": round(len(g) / len(x) * 100, 1),
        "pct_anual": round((g.plano_atual == "anual").mean() * 100),
        "pct_loja": round(g.loja.mean() * 100),
        "tempo_casa_mediano_meses": round(float(g.tempo_casa_meses.median()), 1),
        "idade_mediana": round(float(g.idade.median())),
        "canal_aquisicao_principal": g.canal_aquisicao.value_counts().index[0],
        "canal_aquisicao_pct": round(g.canal_aquisicao.value_counts(normalize=True).iloc[0] * 100),
        "motivacao_principal": g.motivacao[~g.motivacao.str.startswith("sem_resposta")].value_counts().index[0],
        "treinos_mes_mediana": round(float(g.treinos_mes_media.fillna(0).median()), 1),
        "dias_desde_ult_treino_mediana": round(float(g.dias_desde_ult_treino.fillna(92).median())),
        "pct_ar_livre": None if g.pct_ar_livre.isna().all() else round(float(g.pct_ar_livre.mean()) * 100),
        "pct_relogio": None if g.pct_relogio.isna().all() else round(float(g.pct_relogio.mean()) * 100),
        "churn_real_60d_pct": round(float(real.mean()) * 100, 1),
        "prob_media_60d_pct": round(float(g.prob_churn_60d.mean()) * 100, 1),
        "saidas_esperadas_60d": round(float(g.prob_churn_60d.sum())),
        "margem_mensal_em_risco": round(float((g.prob_churn_60d * g.margem_mes).sum())),
    })
segmentos.sort(key=lambda s: -s["pagantes"])
assert sum(s["pagantes"] for s in segmentos) == 14753
reg("modelo", "saidas_esperadas", "Saídas esperadas em 60 dias (01/10 a 29/11)",
    round(float(sc.prob_churn_60d.sum())), "saidas/scores_20260930.parquet (notebook 04)", "pessoas")
for fila, n in sc.fila.value_counts().items():
    reg("modelo", "fila_" + re.sub(r"\W+", "_", fila.lower()), f"Fila: {fila}", int(n),
        "saidas/scores_20260930.parquet, coluna fila (notebook 04)", "pessoas")

# ---------- 4. fila de contato de 30/09 (notebook 05)
fila = pd.read_parquet(SAIDAS / "fila_retencao_20260930.parquet")
F = "saidas/fila_retencao_20260930.parquet (notebook 05)"
reg("fila", "grupo_b", "Grupo B (renovação ligada, vence em 60 dias)", len(fila), F, "pessoas")
reg("fila", "elegiveis", "Elegíveis do grupo B", int(fila.elegivel.sum()), F, "pessoas")
for t, n in fila.trilha.value_counts().items():
    reg("fila", "trilha_" + re.sub(r"\W+", "_", t), f"Trilha: {t}", int(n), F, "pessoas")
for t, n in fila.teste_alto_toque.value_counts().items():
    if t and str(t) not in ("nan", "None", ""):
        reg("fila", f"teste_{t}", f"Teste de alto toque: {t}", int(n), F, "pessoas")

# ---------- 5. campanha de 10/08 (notebook 05)
C = "dados/processados/campanha_efeito_{}.parquet (notebook 05)"
geral = pd.read_parquet(PROC / "campanha_efeito_geral.parquet")
rec = pd.read_parquet(PROC / "campanha_efeito_recortes.parquet")
campanha = {"geral": geral.to_dict("records"),
            "recortes_segmento": rec[rec.recorte == "segmento"].to_dict("records"),
            "grupo_b": rec[(rec.recorte == "situação") & rec.valor.astype(str).str.startswith("B")]
            .to_dict("records"),
            "origem": [C.format("geral"), C.format("recortes")]}

b_desafio = [r for r in campanha["grupo_b"] if r["desfecho"] == "saiu" and r["braço"] == "desafio"]
assert len(b_desafio) == 1
b_desafio = b_desafio[0]
for chave, col, rot, un in [("controle", "controle %", "Grupo B: saída no controle", "%"),
                            ("desafio", "tratado %", "Grupo B: saída com desafio", "%"),
                            ("reducao", "redução p.p.", "Grupo B: redução com desafio", "pontos"),
                            ("ic_inf", "IC inf", "Grupo B: redução, IC 95% inferior", "pontos"),
                            ("ic_sup", "IC sup", "Grupo B: redução, IC 95% superior", "pontos")]:
    reg("campanha_b", chave, rot, round(float(b_desafio[col]), 1), C.format("recortes"), un)

# ---------- 6. saídas versionadas dos notebooks (threshold, ROI e alternativas)
NB = json.loads((RAIZ / "notebooks" / "05_campanha_e_roi.ipynb").read_text(encoding="utf-8"))


def saida(cel):
    c = NB["cells"][cel]
    return "\n".join("".join(o.get("text", "")) or "".join(o.get("data", {}).get("text/plain", ""))
                     for o in c.get("outputs", []))


def linha(cel, inicio, n):
    """Os n últimos números da primeira linha da saída que começa com o rótulo."""
    for ln in saida(cel).splitlines():
        if ln.strip().startswith(inicio):
            resto = ln.strip()[len(inicio):]
            v = [float(t.replace(",", "")) for t in re.findall(r"-?\d[\d,]*(?:\.\d+)?", resto)]
            assert len(v) >= n, f"célula {cel}, linha {inicio!r}: {ln!r}"
            return v[-n:]
    raise KeyError(f"célula {cel}: linha {inicio!r} não encontrada")


def nb(cel):
    return f"notebooks/05_campanha_e_roi.ipynb, saída da célula {cel}"


CENARIOS = ("pessimista", "realista", "otimista")
for chave, inicio, unidade in [
        ("saidas_evitadas", "saídas evitadas", "pessoas"),
        ("receita", "receita preservada R$", "R$"),
        ("receita_desafio", "do desafio", "R$"),
        ("receita_cs", "do CS", "R$"),
        ("receita_pausa", "da pausa", "R$"),
        ("custo_envios", "canais R$", "R$"),
        ("custo_cs", "CS R$", "R$"),
        ("custo_ia", "IA R$", "R$"),
        ("custo_infra", "infraestrutura R$", "R$"),
        ("custo_total", "custo total R$", "R$"),
        ("ganho", "ganho líquido R$", "R$"),
        ("roi", "ROI (vezes)", "vezes"),
        ("payback", "payback (meses)", "meses"),
        ("custo_mes", "custo por mês R$", "R$")]:
    for cen, v in zip(CENARIOS, linha(49, inicio, 3)):
        reg("roi", f"{chave}_{cen}", f"{inicio.strip()} · {cen}", v, nb(49), unidade)

for pct in (10, 20, 30):
    corte, precisao, recall, n = linha(29, str(pct), 4)
    reg("threshold", f"top{pct}_corte", f"Probabilidade de corte no top {pct}%", round(corte * 100, 1), nb(29), "%")
    reg("threshold", f"top{pct}_precisao", f"Precisão no top {pct}% (controle de 31/07)", round(precisao, 1), nb(29), "%")
    reg("threshold", f"top{pct}_recall", f"Recall no top {pct}% (controle de 31/07)", round(recall, 1), nb(29), "%")
    reg("threshold", f"top{pct}_pessoas", f"Contatados no top {pct}% em 30/09", int(n), nb(29), "pessoas")

a5 = linha(43, "A · reversão a mais de 5%", 4)
reg("apostas", "a_alcance", "Caminho A: alcance em 60 dias", int(a5[0]), nb(43), "pessoas")
for pct in (5, 10, 15):
    v = linha(43, f"A · reversão a mais de {pct}%", 4)
    reg("apostas", f"a_receita_{pct}", f"Caminho A: receita preservada com reversão a mais de {pct}%", v[2], nb(43), "R$")
b = linha(43, "B · desafio para o grupo B (efeito medido)", 4)
reg("apostas", "b_alcance", "Caminho B: alcance", int(b[0]), nb(43), "pessoas")
reg("apostas", "b_receita", "Caminho B: receita preservada com o efeito medido", b[2], nb(43), "R$")
site = re.search(r"com tela própria \(site\): ([\d,]+)", saida(43))
reg("apostas", "a_alcance_site", "Caminho A: alcance com tela própria (site)", int(site[1].replace(",", "")), nb(43), "pessoas")

for chave, pad, rot, unidade in [
        ("so_desafio", r"CS e pausa sem efeito / otimista\s+([\d.]+)", "Ganho realista só com o efeito medido", "R$"),
        ("break_even", r"redução relativa de ([\d.]+)%", "Redução mínima do desafio para o plano se pagar", "%")]:
    m = re.search(pad, saida(51))
    reg("roi", chave, rot, float(m[1]), nb(51), unidade)

for chave, inicio, rot in [
        ("ganho_desafio_todos", "desafio para todos os elegíveis", "Ganho com desafio para todos os elegíveis (6 meses)"),
        ("ganho_cupom_top10", "cupom no top 10%, desafio no resto", "Ganho com cupom no top 10% e desafio no resto (6 meses)")]:
    reg("apostas", chave, rot, linha(25, inicio, 1)[0], nb(25), "R$")

# sensibilidade do ganho realista (cada premissa em um extremo)
for chave, inicio, col, rot in [
        ("desafio_ic_inferior", "efeito do desafio: limite inferior / superior do IC", 0, "Ganho com o efeito do desafio no limite inferior do IC"),
        ("desafio_metade", "efeito do desafio: metade / medido", 0, "Ganho com metade do efeito do desafio"),
        ("metade_fila", "execução: metade da fila / toda", 0, "Ganho executando metade da fila"),
        ("saida_11", "nível de saída do grupo B: 11% / 16% (base 13,7%)", 0, "Ganho com saída do grupo B em 11%"),
        ("saida_16", "nível de saída do grupo B: 11% / 16% (base 13,7%)", 1, "Ganho com saída do grupo B em 16%")]:
    v = linha(51, inicio, 3)          # extremo 1, extremo 2, amplitude
    reg("sensibilidade", chave, rot, v[col], nb(51), "R$")

m = re.search(r"LTV em risco no grupo B elegível[^\n]*R\$ ([\d,]+)", saida(49))
assert m, "célula 49: LTV em risco não encontrado"
reg("roi", "ltv_em_risco", "LTV em risco no grupo B elegível", int(m[1].replace(",", "")), nb(49), "R$")

# ---------- 7. Fase 6 (GenAI)
custos = pd.read_csv(RAIZ / "relatorios" / "exemplos_genai" / "custos_geracao.csv")
FASE6 = pd.read_parquet(SAIDAS / "fila_retencao_20260930.parquet")
md6 = (RAIZ / "relatorios" / "fase6_genai_comunicacao.md").read_text(encoding="utf-8")


def fase6(chave, rotulo, padrao, unidade="pessoas"):
    m = re.search(padrao, md6)
    assert m, f"fase6: {padrao!r}"
    reg("genai", chave, rotulo, int(m[1].replace(".", "")), "relatorios/fase6_genai_comunicacao.md (notebook 06)", unidade)


fase6("ab_padrao", "Teste A/B de texto: braço padrão", r"\*\*Total\*\* \| \*\*([\d.]+)\*\*")
fase6("ab_adaptado", "Teste A/B de texto: braço adaptado", r"\*\*Total\*\* \| \*\*[\d.]+\*\* \| \*\*([\d.]+)\*\*")
fase6("pausa_elegiveis", "Pausa: elegíveis na simulação de 30/09", r"Nenhum dos ([\d.]+) restantes")
fase6("tokens_finais", "Tokens das rodadas finais (desafio e pausa)", r"somam ([\d.]+) tokens nas rodadas finais", "tokens")

# ---------- 8. reconciliação 2.532 (Fase 1) x 2.517 (correção do professor)
atv = pd.read_parquet(BR / "atividades.parquet")
ini = pd.to_datetime(atv.inicio)
limpo = pd.read_parquet(PROC / "atividades_limpas.parquet", columns=["user_id", "inicio_br"])
ids = set(ativos.index)


def faixa(user_ids):
    n = pd.Series(user_ids)
    n = n[n.isin(ids)].value_counts()
    return {"0": len(ids) - len(n), "1 a 4": int((n <= 4).sum()), "5 ou mais": int((n >= 5).sum())}


set26 = lambda s: (s >= "2026-09-01") & (s < "2026-10-01")
fuso = ini - pd.to_timedelta(np.where(atv.origem == "garmin", 3, 0), unit="h")
variantes = {
    "bruto, sem ajuste de fuso": faixa(atv.user_id[set26(ini)].to_numpy()),
    "bruto, com o fuso do Garmin corrigido": faixa(atv.user_id[set26(fuso)].to_numpy()),
    "limpo (fuso + duplicatas), usado pelo grupo": faixa(limpo.user_id[set26(limpo.inicio_br)].to_numpy()),
}

assert variantes["bruto, com o fuso do Garmin corrigido"]["1 a 4"] == 2517
assert variantes["limpo (fuso + duplicatas), usado pelo grupo"]["1 a 4"] == 2532

# ---------- 9. três clientes reais da fila de 30/09 (só linha, score, segmento e decisão)
f = fila.reset_index(drop=True)
assert f.user_id.is_unique
corte = NUM["threshold.top10_corte"]["valor"] / 100


def cliente(linhas, regra, acao):
    i = linhas.index[0]
    r = f.loc[i]
    return {"linha_da_fila": int(i) + 1, "score_60d_pct": round(float(r.prob_churn_60d) * 100, 1),
            "segmento": r.segmento, "corte": "dentro" if (r.elegivel and r.prob_churn_60d >= corte) else
            ("fora (abaixo do corte)" if r.elegivel else "fora (segmento excluído)"),
            "acao": acao, "regra_de_escolha": regra}


ordem = f.sort_values("prob_churn_60d", ascending=False, kind="stable")
meio = f[(f.trilha == "desafio") & (f.teste_alto_toque == "fora")].sort_values("prob_churn_60d", kind="stable")
clientes = [
    cliente(ordem[ordem.teste_alto_toque == "cs"], "maior risco no braço com CS",
            "desafio por push e e-mail, mais contato do CS (teste)"),
    cliente(meio.iloc[[len(meio) // 2]], "risco mediano entre quem recebe só o desafio",
            "desafio por push e e-mail"),
    cliente(ordem[ordem.trilha == "sem contato"], "maior risco entre os que ficam sem contato",
            "nenhuma mensagem"),
]

# ---------- gravaçãoDESTINO.mkdir(parents=True, exist_ok=True)
pacote = {"data_de_corte": "2026-09-30", "numeros": NUM, "segmentos": segmentos,
          "mensal": mensal.round(2).to_dict("records"), "campanha": campanha,
          "reconciliacao_setembro": variantes, "clientes": clientes}
(DESTINO / "numeros.json").write_text(json.dumps(pacote, ensure_ascii=False, indent=1, default=float) + "\n",
                                      encoding="utf-8", newline="\n")


def br(v):
    if isinstance(v, float) and not v.is_integer():
        return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".").rstrip("0").rstrip(",")
    return f"{int(v):,}".replace(",", ".")


md = ["# Números do Board Deck e a origem de cada um", "",
      "Arquivo gerado por `src/board_deck_numeros.py`. Não editar à mão.", ""]
for secao in dict.fromkeys(v["secao"] for v in NUM.values()):
    md += [f"## {secao}", "", "| Chave | Número | Valor | Unidade | Origem |", "|---|---|---:|---|---|"]
    md += [f"| `{k}` | {v['rotulo'].strip()} | {br(v['valor'])} | {v['unidade']} | {v['origem'].replace('|', '/')} |"
           for k, v in NUM.items() if v["secao"] == secao]
    md.append("")
md += ["## Segmentos (30/09/2026)", "",
       "Origem: `dados/processados/segmentos_20260930.parquet`, `segmentos_20260731.parquet` (churn real) e "
       "`saidas/scores_20260930.parquet`.", "",
       "| " + " | ".join(segmentos[0]) + " |", "|" + "---|" * len(segmentos[0])]
md += ["| " + " | ".join("-" if v is None else str(v) for v in s.values()) + " |" for s in segmentos]
md += ["", "## Treinos em setembro por pagante: variantes de contagem", "",
       "A correção do professor cita 2.517 pagantes com 1 a 4 treinos; a Fase 1 registra 2.532. A tabela mostra "
       "a origem da diferença: 2.517 corrige o fuso sem remover duplicatas; 2.532 também remove as cópias do mesmo "
       "treino gravadas pelo app e pelo relógio, e é o valor adotado pelo grupo.", "",
       "| Variante | 0 | 1 a 4 | 5 ou mais |", "|---|---:|---:|---:|"]
md += [f"| {k} | {br(v['0'])} | {br(v['1 a 4'])} | {br(v['5 ou mais'])} |" for k, v in variantes.items()]
md += ["", "## Três clientes reais", "",
       "Origem: `saidas/fila_retencao_20260930.parquet` (linha 1 é a primeira linha do arquivo).", "",
       "| " + " | ".join(clientes[0]) + " |", "|" + "---|" * len(clientes[0])]
md += ["| " + " | ".join(br(v) if not isinstance(v, str) else v for v in c.values()) + " |" for c in clientes]
(DESTINO / "numeros.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")

print(f"{len(NUM)} números gravados em relatorios/board_deck/")
print(mensal.tail(9).to_string(index=False))
print(pd.DataFrame(segmentos).T.to_string())
for k, v in variantes.items():
    print(k, v)
