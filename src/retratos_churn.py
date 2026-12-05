"""Fase 4 · Retratos mensais dos pagantes para o modelo de churn.

retrato(D, t) devolve, para cada pagante ativo no fim do dia t, as variáveis medidas só com dados até t
e o rótulo churn_60d (assinatura terminou entre t+1 e t+60). Usado por notebooks/04_modelo_churn.ipynb.
Regras de limpeza: ver decisoes.md (Fases 1 a 4). As variáveis de uso são as mesmas da Fase 3, e o
segmento vem da régua e dos centróides salvos em saidas/kmeans_fase3.joblib.
"""
import unicodedata, re, difflib, joblib
import numpy as np, pandas as pd
from pathlib import Path

def carrega(RAIZ):
    BR, PROC = RAIZ/"dados"/"brutos", RAIZ/"dados"/"processados"
    D = {}
    u = pd.read_csv(BR/"usuarios.csv", usecols=["user_id","email"])
    D["teste"] = set(u[u.email.str.lower().str.endswith("@vitaliza.com.br")].user_id)
    a = pd.read_csv(BR/"assinaturas.csv", parse_dates=["inicio","data_fim"])
    D["ass"] = a[~a.user_id.isin(D["teste"])].set_index("user_id")
    ev = pd.read_csv(BR/"eventos_assinatura.csv", usecols=["user_id","data_hora","evento"])
    s = ev.data_hora.astype(str); z = s.str.endswith("Z")
    ev["dt"] = pd.to_datetime(s.str.replace("Z","",regex=False).str.replace("T"," ",regex=False), format="mixed")
    ev.loc[z,"dt"] -= pd.Timedelta(hours=3)
    D["ev"] = ev[~ev.user_id.isin(D["teste"])]
    D["pg"] = pd.read_parquet(PROC/"pagamentos_limpos.parquet", columns=["user_id","dt","valor_rs","status"])
    D["atv"] = pd.read_parquet(PROC/"atividades_limpas.parquet", columns=["atividade_id","user_id","inicio_br","duracao_min","ar_livre","relogio","companhia"])
    D["uso"] = pd.read_csv(BR/"uso_mensal.csv", usecols=["user_id","mes","sessoes_app"])
    am = pd.read_csv(BR/"amizades.csv", parse_dates=["desde"]); D["am"] = am
    fp = pd.read_csv(BR/"feed_posts.csv", usecols=["user_id","data_hora"]); fp["dt"] = pd.to_datetime(fp.data_hora); D["fp"] = fp
    D["km"] = joblib.load(RAIZ/"saidas"/"kmeans_fase3.joblib")
    return D

def variaveis_uso(D, t, ids):
    atv, uso = D["atv"], D["uso"]
    fim = t + pd.Timedelta(days=1)
    meses = [(t.to_period("M") - k).strftime("%Y-%m") for k in (2, 1, 0)]
    ini = pd.Timestamp(meses[0] + "-01")
    j = atv[(atv.inicio_br >= ini) & (atv.inicio_br < fim) & atv.user_id.isin(ids)].copy()
    j["mes"] = j.inicio_br.dt.strftime("%Y-%m"); j["dia"] = j.inicio_br.dt.normalize()
    g = j.groupby("user_id")
    f = pd.DataFrame({"treinos_90d": g.size(), "dias_ativos_90d": g.dia.nunique(), "duracao_media_min": g.duracao_min.mean(),
                      "pct_ar_livre": g.ar_livre.mean(), "pct_relogio": g.relogio.mean(),
                      "dias_desde_ult_treino": (fim - g.inicio_br.max()).dt.days})
    mens = j.pivot_table(index="user_id", columns="mes", values="atividade_id", aggfunc="size").reindex(columns=meses).fillna(0)
    f["meses_ativos"] = (mens > 0).sum(axis=1)
    f["treinos_mes_media"] = mens.mean(axis=1)
    f["regularidade_cv"] = mens.std(axis=1, ddof=0) / mens.mean(axis=1)
    f["tendencia"] = mens[meses[2]] - (mens[meses[0]] + mens[meses[1]]) / 2
    f = f.reindex(sorted(ids))
    f["sessoes_app_90d"] = uso[uso.mes.isin(meses)].groupby("user_id").sessoes_app.sum().reindex(f.index).fillna(0)
    return f

def segmento(D, f):
    K = D["km"]; X = f[K["vars"]].copy()
    for c in K["vars"]:
        X[c] = X[c].clip(*K["lim"][c])
        if c in K["log1p"]: X[c] = np.log1p(X[c])
    return pd.Series(K["km"].predict(K["scaler"].transform(X)), index=f.index).map(K["nomes"])

LIGA = ["assinatura_iniciada","renovacao","renovacao_automatica_religada"]
DESL = ["renovacao_automatica_desligada","cancelamento_web"]

def retrato(D, t, H=60):
    t = pd.Timestamp(t); fim = t + pd.Timedelta(days=1); ini90 = fim - pd.Timedelta(days=90)
    a = D["ass"]; a = a[(a.inicio <= t) & (a.data_fim.isna() | (a.data_fim > t))]
    r = pd.DataFrame(index=a.index)
    r["retrato"] = t
    r["churn_60d"] = ((a.data_fim > t) & (a.data_fim <= t + pd.Timedelta(days=H))).astype(int)
    r["anual"] = (a.plano_atual == "anual").astype(int)
    r["canal"] = a.canal_cobranca
    r["loja"] = a.canal_cobranca.isin(["app_store","google_play"]).astype(int)
    r["tempo_casa_meses"] = (t - a.inicio).dt.days / 30.44
    # próxima renovação do anual: aniversário de inicio depois de t
    anos = ((t - a.inicio).dt.days // 365) + 1
    prox = a.inicio + pd.to_timedelta(anos * 365, unit="D")
    for _ in range(2): prox = prox.where(prox > t, prox + pd.Timedelta(days=365))
    r["dias_ate_renovacao"] = np.where(r.anual == 1, (prox - t).dt.days, np.nan)
    r["vence_na_janela"] = ((r.anual == 0) | (r.dias_ate_renovacao <= H)).astype(int)
    r["mensal_pre_reajuste"] = ((r.anual == 0) & (a.inicio < "2026-03-01") & (t >= pd.Timestamp("2026-03-01"))).astype(int)
    e = D["ev"]; e = e[(e.dt < fim) & e.user_id.isin(r.index)]
    st = e[e.evento.isin(LIGA + DESL)].sort_values("dt").groupby("user_id").agg(ult=("evento","last"), dt=("dt","last"))
    r["renov_desligada"] = r.index.map(st.ult).isin(DESL).astype(int)
    r["dias_desde_desligou"] = np.where(r.renov_desligada == 1, (fim - r.index.map(st.dt)).days, np.nan)
    e90 = e[e.dt >= ini90]
    r["religou_90d"] = r.index.isin(e90[e90.evento == "renovacao_automatica_religada"].user_id).astype(int)
    r["carencia_90d"] = r.index.isin(e90[e90.evento == "periodo_carencia"].user_id).astype(int)
    pg = D["pg"]; pg = pg[(pg.dt < fim) & pg.user_id.isin(r.index)]
    r["recusas_90d"] = pg[(pg.dt >= ini90) & (pg.status == "recusado")].groupby("user_id").size().reindex(r.index).fillna(0)
    r["cupom_influenciador"] = r.index.isin(pg[(pg.valor_rs == 239.9) & (pg.status == "aprovado")].user_id).astype(int)
    f = variaveis_uso(D, t, set(r.index))
    r = r.join(f)
    tem = r.treinos_90d.notna()
    r["sem_treino_90d"] = (~tem).astype(int)
    r["segmento"] = D["km"]["sem"]
    r.loc[tem, "segmento"] = segmento(D, r.loc[tem])
    for c, v in {"treinos_90d":0,"dias_ativos_90d":0,"duracao_media_min":0,"pct_ar_livre":0,"pct_relogio":0,"meses_ativos":0,
                 "treinos_mes_media":0,"regularidade_cv":0,"tendencia":0,"dias_desde_ult_treino":92}.items():
        r[c] = r[c].fillna(v)
    am = D["am"]; am = am[am.desde <= t]
    r["seguidores"] = am.groupby("seguido_id").size().reindex(r.index).fillna(0)
    fp = D["fp"]; fp = fp[(fp.dt >= ini90) & (fp.dt < fim)]
    r["posts_90d"] = fp.groupby("user_id").size().reindex(r.index).fillna(0)
    return r

# ---- motivação (mesma regra da Fase 2, aplicada a todos os assinantes)
def norm(t):
    t = unicodedata.normalize("NFKD", str(t).lower()); return "".join(c for c in t if not unicodedata.combining(c))
MOTIVOS = {
    "saude_clinica":  ["colesterol","pressao","medico","dor nas costas","sedentari","cuidar da saude,","stay healthy","diabet"],
    "bem_estar":      ["ansiedade","saude mental","momento so meu","desligar a cabeca","celular","dormir","disposicao","feel better","estresse","stress"],
    "companhia":      ["companhia","pessoal do trabalho","namorad","grupo","galera","amig","junto","esposa","marido","familia"],
    "peso_estetica":  ["perder","emagrec","secar","definir","kg","verao","lose weight","em forma","get fit","barriga","espelho"],
    "desempenho":     ["nivel","evoluir","10k","21k","42k","planilha","pace","rapido","marathon","maratona","prova","tempo nos"],
}
LIXO = {"","nan","x","ok","sla","nada","kkkk","-",".","nao sei","asdf","😂"}
def classifica(t):
    if pd.isna(t) or norm(t).strip() in LIXO: return "sem_resposta_util"
    n = norm(t)
    for cat, ch in MOTIVOS.items():
        if any(k in n for k in ch): return cat
    return "outros"
def dias_num(s):
    if pd.isna(s): return np.nan
    s = str(s).lower()
    if "todos" in s: return 7.0
    m = re.search(r"\d", s); return float(m.group()) if m else np.nan
def onboarding(RAIZ, ids):
    ob = pd.read_csv(RAIZ/"dados"/"brutos"/"onboarding.csv"); ob = ob[ob.user_id.isin(ids)].copy()
    ob["motivacao"] = ob.objetivo_texto.map(classifica)
    freq = ob[ob.motivacao.isin(MOTIVOS)].assign(n=ob.objetivo_texto.map(norm)).groupby("n").motivacao.agg(["first","size"])
    canon = freq[freq["size"] >= 5]["first"].to_dict(); chaves = list(canon)
    def corrige(t):
        m = difflib.get_close_matches(norm(t), chaves, n=1, cutoff=0.85); return canon[m[0]] if m else "outros"
    o = ob.motivacao == "outros"; ob.loc[o, "motivacao"] = ob.loc[o, "objetivo_texto"].map(corrige)
    ob["dias_semana_declarado"] = ob.dias_por_semana.map(dias_num)
    return ob.set_index("user_id")[["motivacao","nivel","dias_semana_declarado"]]
