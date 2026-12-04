"""Uplift com XGBoost (T-learner) no teste A/B de agosto/2026, por persona.

Uso:
    .venv/Scripts/python src/09_xgboost_uplift_campanha.py

Pergunta: a persona "Entusiasta Oscilante" (1 a 4 treinos no mês) é Persuadível, isto é,
receber a mensagem REDUZ a saída dela mais do que a dos outros grupos?

Desenho:
    População: os 14.120 assinantes sorteados em campanha_ago26.csv (envio em 10/08/2026).
    Tratamento: recebeu qualquer mensagem (desafio, cupom ou conteúdo) x controle; também por braço.
    Features: só o que se sabia ANTES do envio (uso de mai-jul/2026, contrato e cadastro até 09/08).
    Persona: treinos em julho/2026 (último mês fechado antes do envio): 0 / 1-4 / >=5.
    Desfecho: "perdido no corte" = em 30/09/2026 a assinatura já terminou OU está com renovação
              automática desligada. Janela de 51 dias, limitada pelo corte.
    Uplift = taxa de perda do controle - taxa de perda do tratado (positivo = a mensagem salvou).
    T-learner: um XGBoost treinado só no controle e outro só nos tratados; uplift previsto =
              P(perda|controle) - P(perda|tratado). Previsões out-of-fold (5 dobras) para não
              avaliar no mesmo dado em que o modelo aprendeu.

Saída: relatorios/xgboost_uplift_campanha.json (só agregados).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import StratifiedKFold

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "documentos" / "exhibits-m2"
REL = ROOT / "relatorios"
ENVIO = pd.Timestamp("2026-08-10 10:00:00")
ANTES = pd.Timestamp("2026-08-09 23:59:59")
CORTE = pd.Timestamp("2026-09-30 23:59:59")
LOG: list[dict] = []
PERSONAS = ["Inerte (0)", "Entusiasta Oscilante (1-4)", "Engajado (>=5)"]


def log(etapa: str, n: int, detalhe: str = "") -> None:
    LOG.append({"etapa": etapa, "linhas": int(n), "detalhe": detalhe})
    print(f"  {etapa:<55} {n:>8,}  {detalhe}")


def ts_brt(s: pd.Series) -> pd.Series:
    utc = s.str.endswith("Z")
    out = pd.to_datetime(s.str.replace("Z", "", regex=False).str.replace("T", " ", regex=False))
    out[utc] = out[utc] - pd.Timedelta(hours=3)
    return out


def ultimo_toggle(ev: pd.DataFrame, ate: pd.Timestamp) -> pd.Series:
    t = ev[(ev["ts"] <= ate) & ev["evento"].isin(["renovacao_automatica_desligada", "renovacao_automatica_religada"])]
    return t.sort_values("ts").groupby("user_id")["evento"].last()


def montar() -> pd.DataFrame:
    camp = pd.read_csv(RAW / "campanha_ago26.csv", usecols=["user_id", "grupo", "oferta", "clicou"])
    log("campanha_ago26 (sorteados)", len(camp), f"{camp['user_id'].nunique():,} user_id distintos")
    ass = pd.read_csv(RAW / "assinaturas.csv", parse_dates=["inicio", "data_fim"])
    ev = pd.read_csv(RAW / "eventos_assinatura.csv")
    ev["ts"] = ts_brt(ev["data_hora"])
    ev = ev[ev["ts"] <= CORTE]

    d = camp.merge(ass[["user_id", "plano_atual", "canal_cobranca", "inicio", "data_fim"]], on="user_id", how="left")
    log("junção com assinaturas", len(d), f"sem assinatura: {d['plano_atual'].isna().sum()}")

    # plano e canal no envio (último evento com plano antes do envio)
    pl = ev[ev["ts"] <= ANTES].dropna(subset=["plano"]).sort_values("ts").groupby("user_id")[["plano", "canal_cobranca"]].last()
    d = d.merge(pl, on="user_id", how="left", suffixes=("", "_ev"))
    d["plano"] = d["plano"].fillna(d["plano_atual"])
    d["canal"] = d["canal_cobranca_ev"].fillna(d["canal_cobranca"])

    # estado da renovação ANTES do envio (feature) e NO CORTE (desfecho)
    d["renov_ligada_envio"] = d["user_id"].map(ultimo_toggle(ev, ANTES)).ne("renovacao_automatica_desligada").astype(int)
    desl_corte = d["user_id"].map(ultimo_toggle(ev, CORTE)).eq("renovacao_automatica_desligada")
    terminou = d["data_fim"].notna() & (d["data_fim"] <= CORTE)
    d["perdido"] = (desl_corte | terminou).astype(int)
    d["tratado"] = (d["grupo"] != "controle").astype(int)
    log("  com renovação já desligada antes do envio", (d["renov_ligada_envio"] == 0).sum())
    log("  perdidos no corte (desfecho = 1)", d["perdido"].sum(), f"taxa {d['perdido'].mean():.2%}")

    # contrato até a véspera do envio
    ea = ev[ev["ts"] <= ANTES]
    cont = ea.groupby("user_id")["evento"].agg(
        n_renovacoes=lambda s: (s == "renovacao").sum(),
        n_desligou_antes=lambda s: (s == "renovacao_automatica_desligada").sum(),
        n_carencias=lambda s: (s == "periodo_carencia").sum())
    d = d.merge(cont, on="user_id", how="left")
    d["tempo_de_casa_dias"] = (ANTES - d["inicio"]).dt.days

    # uso: julho (último mês fechado), mai-jul e fev-abr; mês sem linha = 0
    uso = pd.read_csv(RAW / "uso_mensal.csv")
    uso = uso[uso["user_id"].isin(d["user_id"])]
    cols = ["atividades", "atividades_ar_livre", "atividades_video", "minutos", "dias_ativos", "sessoes_app"]
    a3 = uso[uso["mes"].isin(["2026-05", "2026-06", "2026-07"])].groupby("user_id")[cols].sum().add_suffix("_3m")
    a6 = uso[uso["mes"].isin(["2026-02", "2026-03", "2026-04"])].groupby("user_id")[["atividades"]].sum().add_suffix("_3m_ant")
    jul = uso[uso["mes"] == "2026-07"].set_index("user_id")[["atividades", "sessoes_app"]].add_suffix("_ult_mes")
    for t in (a3, a6, jul):
        d = d.merge(t, on="user_id", how="left")
    num_uso = list(a3.columns) + list(a6.columns) + list(jul.columns)
    d[num_uso] = d[num_uso].fillna(0)
    d["tendencia_atividades"] = d["atividades_3m"] - d["atividades_3m_ant"]

    usr = pd.read_csv(RAW / "usuarios.csv", usecols=["user_id", "data_nascimento", "sistema", "relogio_conectado", "canal_aquisicao"])
    usr["idade"] = (ANTES - pd.to_datetime(usr["data_nascimento"], errors="coerce")).dt.days / 365.25
    d = d.merge(usr.drop(columns="data_nascimento"), on="user_id", how="left")
    log("base final (após junções)", len(d), "1 linha por sorteado")

    d["persona"] = pd.cut(d["atividades_ult_mes"], [-1, 0, 4, np.inf], labels=PERSONAS)
    return d


NUM = ["tempo_de_casa_dias", "n_renovacoes", "n_desligou_antes", "n_carencias", "renov_ligada_envio",
       "atividades_3m", "atividades_ar_livre_3m", "atividades_video_3m", "minutos_3m", "dias_ativos_3m",
       "sessoes_app_3m", "atividades_3m_ant", "atividades_ult_mes", "sessoes_app_ult_mes",
       "tendencia_atividades", "idade"]
CAT = ["plano", "canal", "sistema", "relogio_conectado", "canal_aquisicao"]


def dif_prop(y, t):
    """Uplift observado (controle - tratado) com IC 95% (aproximação normal)."""
    yc, yt = y[t == 0], y[t == 1]
    pc, pt = yc.mean(), yt.mean()
    se = np.sqrt(pc * (1 - pc) / len(yc) + pt * (1 - pt) / len(yt))
    u = pc - pt
    return {"n_controle": int(len(yc)), "n_tratado": int(len(yt)), "perda_controle": pc, "perda_tratado": pt,
            "uplift_pp": 100 * u, "ic95_pp": [100 * (u - 1.96 * se), 100 * (u + 1.96 * se)]}


def t_learner_oof(X: pd.DataFrame, y: np.ndarray, t: np.ndarray, seed: int = 42) -> np.ndarray:
    params = dict(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8,
                  min_child_weight=10, eval_metric="logloss", random_state=seed)
    up = np.zeros(len(y))
    estrato = y * 2 + t
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=seed).split(X, estrato):
        mc = xgb.XGBClassifier(**params).fit(X.iloc[tr][t[tr] == 0], y[tr][t[tr] == 0])
        mt = xgb.XGBClassifier(**params).fit(X.iloc[tr][t[tr] == 1], y[tr][t[tr] == 1])
        up[te] = mc.predict_proba(X.iloc[te])[:, 1] - mt.predict_proba(X.iloc[te])[:, 1]
    return up


def main():
    print("Montagem")
    d = montar()
    res = {"desenho": __doc__.split("Desenho:")[1].split("Saída:")[0].strip(), "linhas": LOG}

    # 0. checagem do sorteio: persona equilibrada entre grupos?
    bal = pd.crosstab(d["grupo"], d["persona"], normalize="index").round(4)
    res["balanceamento_persona_por_grupo"] = bal.to_dict(orient="index")
    print("\nSorteio — % de cada persona por grupo:\n", bal)

    # 1. uplift observado no experimento (sem modelo), por persona e subgrupo
    y, t = d["perdido"].values, d["tratado"].values
    obs = {"geral": dif_prop(y, t)}
    for p in PERSONAS:
        m = (d["persona"] == p).values
        obs[p] = dif_prop(y[m], t[m])
        for pl in ["mensal", "anual"]:
            mm = m & (d["plano"] == pl).values
            obs[f"{p} | {pl}"] = dif_prop(y[mm], t[mm])
    for rl, nome in [(1, "renovação ligada no envio"), (0, "renovação já desligada no envio")]:
        m = ((d["persona"] == "Inerte (0)") & (d["renov_ligada_envio"] == rl)).values
        obs[f"Inerte (0) | {nome}"] = dif_prop(y[m], t[m])
    res["uplift_observado_qualquer_mensagem"] = obs

    braco = {}
    for g in ["desafio", "cupom", "conteudo"]:
        for p in PERSONAS:
            m = ((d["persona"] == p) & d["grupo"].isin(["controle", g])).values
            braco[f"{g} | {p}"] = dif_prop(y[m], (d["grupo"].values[m] == g).astype(int))
    res["uplift_observado_por_braco"] = braco

    # 2. T-learner XGBoost (out-of-fold): sem a persona como feature
    X = pd.get_dummies(d[NUM + CAT], columns=CAT, dtype=float)
    d["uplift_prev"] = t_learner_oof(X, y, t)

    # 2a. uplift previsto médio por persona
    res["uplift_previsto_por_persona_pp"] = (100 * d.groupby("persona", observed=True)["uplift_prev"].mean()).round(2).to_dict()

    # 2b. o modelo sabe ordenar? decis de uplift previsto -> uplift REAL observado no decil
    d["decil"] = pd.qcut(d["uplift_prev"].rank(method="first", ascending=False), 10, labels=range(1, 11))
    dec = []
    for k, g in d.groupby("decil", observed=True):
        r = dif_prop(g["perdido"].values, g["tratado"].values)
        r.update({"decil": int(k), "uplift_previsto_pp": 100 * g["uplift_prev"].mean(),
                  "pct_oscilante": float((g["persona"] == PERSONAS[1]).mean()),
                  "pct_inerte": float((g["persona"] == PERSONAS[0]).mean())})
        dec.append(r)
    res["decis_uplift"] = dec

    # 2c. quem o modelo manda contatar (top 30%) e quem manda deixar quieto (bottom 10%)
    top = d[d["decil"].astype(int) <= 3]
    bot = d[d["decil"].astype(int) == 10]
    res["composicao_top30_contatar"] = top["persona"].value_counts(normalize=True).round(4).to_dict()
    res["composicao_bottom10_nao_contatar"] = bot["persona"].value_counts(normalize=True).round(4).to_dict()
    res["composicao_base"] = d["persona"].value_counts(normalize=True).round(4).to_dict()
    res["top30_uplift_real"] = dif_prop(top["perdido"].values, top["tratado"].values)
    res["bottom10_uplift_real"] = dif_prop(bot["perdido"].values, bot["tratado"].values)

    REL.mkdir(exist_ok=True)
    (REL / "xgboost_uplift_campanha.json").write_text(json.dumps(res, ensure_ascii=False, indent=2, default=float),
                                                     encoding="utf-8")

    pd.set_option("display.width", 220)
    fmt = lambda r: f"ctrl {r['perda_controle']:.1%} (n={r['n_controle']}) | trat {r['perda_tratado']:.1%} (n={r['n_tratado']}) | uplift {r['uplift_pp']:+.2f} pp IC95 [{r['ic95_pp'][0]:+.1f}; {r['ic95_pp'][1]:+.1f}]"
    print("\nUplift OBSERVADO (qualquer mensagem):")
    for k, r in obs.items():
        print(f"  {k:<52} {fmt(r)}")
    print("\nUplift OBSERVADO por braço:")
    for k, r in braco.items():
        print(f"  {k:<52} {fmt(r)}")
    print("\nUplift PREVISTO médio por persona (pp):", res["uplift_previsto_por_persona_pp"])
    print("\nDecis de uplift previsto:")
    print(pd.DataFrame(dec)[["decil", "uplift_previsto_pp", "uplift_pp", "perda_controle", "perda_tratado",
                             "pct_oscilante", "pct_inerte"]].round(3).to_string(index=False))
    print("\nTop 30% (contatar):", res["composicao_top30_contatar"], "|", fmt(res["top30_uplift_real"]))
    print("Bottom 10% (não contatar):", res["composicao_bottom10_nao_contatar"], "|", fmt(res["bottom10_uplift_real"]))
    print("Base:", res["composicao_base"])


if __name__ == "__main__":
    main()
