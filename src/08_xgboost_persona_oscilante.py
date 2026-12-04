"""XGBoost out-of-time para validar a persona "Entusiasta Frustrado / Oscilante".

Uso:
    .venv/Scripts/python src/08_xgboost_persona_oscilante.py

Desenho (nada posterior a 30/09/2026):
    Treino  -> retrato em 31/03/2026; features de jan-mar (e out-dez); rótulo = saiu em abr-jun/2026
    Teste   -> retrato em 30/06/2026; features de abr-jun (e jan-mar); rótulo = saiu em jul-set/2026
População de cada retrato: assinatura pagante (sem cortesia) ativa na data E com renovação automática
ligada na data (quem já desligou é perda já contratada, não uma decisão a prever).
"Saiu" = desligou a renovação automática, cancelou na web ou teve a assinatura expirada na janela de 3 meses.
Persona (regra do artefato): treinos no último mês antes do retrato
    0 -> Inerte | 1 a 4 -> Entusiasta Oscilante | >= 5 -> Engajado (Garantido)
A persona NÃO entra como feature: o modelo recebe só o comportamento bruto.

Saída: relatorios/xgboost_persona.json (só agregados).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "documentos" / "exhibits-m2"
REL = ROOT / "relatorios"
CORTE = pd.Timestamp("2026-09-30 23:59:59")
SAIDA = {"renovacao_automatica_desligada", "cancelamento_web", "assinatura_expirada"}
LOG: list[dict] = []


def log(etapa: str, n: int, detalhe: str = "") -> None:
    LOG.append({"etapa": etapa, "linhas": int(n), "detalhe": detalhe})
    print(f"  {etapa:<52} {n:>8,}  {detalhe}")


def ts_brt(s: pd.Series) -> pd.Series:
    """Lojas gravam em UTC (terminam em Z); site grava em Brasília."""
    utc = s.str.endswith("Z")
    out = pd.to_datetime(s.str.replace("Z", "", regex=False).str.replace("T", " ", regex=False))
    out[utc] = out[utc] - pd.Timedelta(hours=3)
    return out


def carregar():
    ass = pd.read_csv(RAW / "assinaturas.csv", parse_dates=["inicio", "data_fim"])
    ev = pd.read_csv(RAW / "eventos_assinatura.csv")
    ev["ts"] = ts_brt(ev["data_hora"])
    n0 = len(ev)
    ev = ev[ev["ts"] <= CORTE]
    print("Leitura")
    log("eventos_assinatura (todas)", n0)
    log("eventos_assinatura até o corte", len(ev), f"removidos {n0 - len(ev)} posteriores a 30/09")
    uso = pd.read_csv(RAW / "uso_mensal.csv")
    log("uso_mensal", len(uso))
    usr = pd.read_csv(RAW / "usuarios.csv", usecols=["user_id", "data_cadastro", "data_nascimento",
                                                     "sistema", "relogio_conectado", "canal_aquisicao"])
    tk = pd.read_csv(RAW / "tickets_suporte.csv", usecols=["user_id", "aberto_em", "categoria_atendente"],
                     parse_dates=["aberto_em"])
    return ass, ev, uso, usr, tk


def meses_antes(data: pd.Timestamp, k: int) -> list[str]:
    """Os k meses (AAAA-MM) imediatamente anteriores ou iguais ao mês do retrato."""
    return [(data.to_period("M") - i).strftime("%Y-%m") for i in range(k)]


def retrato(nome, data, ass, ev, uso, usr, tk):
    data = pd.Timestamp(data) + pd.Timedelta(hours=23, minutes=59, seconds=59)
    fim_janela = data + pd.DateOffset(months=3)
    assert fim_janela <= CORTE + pd.Timedelta(seconds=1), "janela do rótulo passaria do corte"
    print(f"\nRetrato {nome}: {data.date()} | rótulo em ({data.date()}, {fim_janela.date()}]")

    # 1. população ativa na data
    p = ass[ass["plano_atual"] != "cortesia"]
    log("assinaturas sem cortesia", len(p))
    p = p[(p["inicio"] <= data) & (p["data_fim"].isna() | (p["data_fim"] > data))]
    log("ativas na data do retrato", len(p))

    ev_ant = ev[ev["ts"] <= data]
    # plano/canal na data: último evento com plano até a data (senão, o do retrato de out/26)
    ult_plano = (ev_ant.dropna(subset=["plano"]).sort_values("ts").groupby("user_id")[["plano", "canal_cobranca"]].last())
    p = p.merge(ult_plano, on="user_id", how="left", suffixes=("", "_ev"))
    p["plano"] = p["plano"].fillna(p["plano_atual"])
    p["canal"] = p["canal_cobranca_ev"].fillna(p["canal_cobranca"])
    p = p[p["plano"].isin(["mensal", "anual"])]

    # 2. renovação ligada na data
    tog = ev_ant[ev_ant["evento"].isin(["renovacao_automatica_desligada", "renovacao_automatica_religada"])]
    ult_tog = tog.sort_values("ts").groupby("user_id")["evento"].last()
    desligada = p["user_id"].map(ult_tog).eq("renovacao_automatica_desligada")
    log("  (perda já contratada: renovação desligada na data)", desligada.sum(), "excluídos")
    p = p[~desligada].copy()
    log("população: ativas com renovação ligada", len(p))

    # 3. rótulo
    jan = ev[(ev["ts"] > data) & (ev["ts"] <= fim_janela) & ev["evento"].isin(SAIDA)]
    p["saiu"] = p["user_id"].isin(jan["user_id"]).astype(int)
    log("  saíram na janela (rótulo = 1)", p["saiu"].sum(), f"taxa {p['saiu'].mean():.2%}")

    # 4. features de contrato até a data
    cont = ev_ant.groupby("user_id")["evento"].agg(
        n_renovacoes=lambda s: (s == "renovacao").sum(),
        n_desligou_antes=lambda s: (s == "renovacao_automatica_desligada").sum(),
        n_carencias=lambda s: (s == "periodo_carencia").sum())
    p = p.merge(cont, on="user_id", how="left")
    p["tempo_de_casa_dias"] = (data - p["inicio"]).dt.days

    # 5. uso mensal: 3 meses até a data e 3 meses anteriores; mês sem linha conta 0
    m3, m6 = meses_antes(data, 3), meses_antes(data, 6)[3:]
    u = uso[uso["user_id"].isin(p["user_id"])]
    cols = ["atividades", "atividades_ar_livre", "atividades_video", "minutos", "dias_ativos", "sessoes_app"]
    a3 = u[u["mes"].isin(m3)].groupby("user_id")[cols].sum().add_suffix("_3m")
    a6 = u[u["mes"].isin(m6)].groupby("user_id")[["atividades", "minutos"]].sum().add_suffix("_3m_ant")
    m1 = u[u["mes"] == m3[0]].set_index("user_id")[["atividades", "sessoes_app"]].add_suffix("_ult_mes")
    for t in (a3, a6, m1):
        p = p.merge(t, on="user_id", how="left")
    num_uso = list(a3.columns) + list(a6.columns) + list(m1.columns)
    p[num_uso] = p[num_uso].fillna(0)
    p["tendencia_atividades"] = p["atividades_3m"] - p["atividades_3m_ant"]
    p["pct_ar_livre_3m"] = p["atividades_ar_livre_3m"] / p["atividades_3m"].replace(0, np.nan)

    # 6. cadastro e suporte
    uu = usr.copy()
    uu["idade"] = (data - pd.to_datetime(uu["data_nascimento"], errors="coerce")).dt.days / 365.25
    p = p.merge(uu[["user_id", "idade", "sistema", "relogio_conectado", "canal_aquisicao"]], on="user_id", how="left")
    t90 = tk[(tk["aberto_em"] <= data) & (tk["aberto_em"] > data - pd.Timedelta(days=90))]
    p["tickets_90d"] = p["user_id"].map(t90.groupby("user_id").size()).fillna(0)
    p["tickets_tecnicos_90d"] = p["user_id"].map(
        t90[t90["categoria_atendente"].astype(str).str.contains("tecn|bug|gps|app", case=False)]
        .groupby("user_id").size()).fillna(0)
    log("base final do retrato (após junções)", len(p), "1 linha por assinante")

    # 7. persona pela regra do artefato
    p["persona"] = pd.cut(p["atividades_ult_mes"], [-1, 0, 4, np.inf],
                          labels=["Inerte (0)", "Entusiasta Oscilante (1-4)", "Engajado (>=5)"])
    return p


NUM = ["tempo_de_casa_dias", "n_renovacoes", "n_desligou_antes", "n_carencias", "atividades_3m",
       "atividades_ar_livre_3m", "atividades_video_3m", "minutos_3m", "dias_ativos_3m", "sessoes_app_3m",
       "atividades_3m_ant", "minutos_3m_ant", "atividades_ult_mes", "sessoes_app_ult_mes",
       "tendencia_atividades", "pct_ar_livre_3m", "idade", "tickets_90d", "tickets_tecnicos_90d"]
CAT = ["plano", "canal", "sistema", "relogio_conectado", "canal_aquisicao"]


def matriz(df, colunas=None):
    X = pd.get_dummies(df[NUM + CAT], columns=CAT, dtype=float)
    if colunas is not None:
        X = X.reindex(columns=colunas, fill_value=0.0)
    return X


def lift_top(y, score, frac=0.10):
    k = int(len(y) * frac)
    top = np.argsort(-score)[:k]
    return float(np.mean(np.asarray(y)[top]) / np.mean(y))


def metricas_classe(y, pred, score=None, nome=""):
    """AUC, precisão, recall, F1 e matriz de confusão para uma regra de corte já aplicada."""
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    out = {"regra": nome, "auc": float(roc_auc_score(y, score)) if score is not None else None,
           "precisao": float(precision_score(y, pred, zero_division=0)),
           "recall": float(recall_score(y, pred)), "f1": float(f1_score(y, pred)),
           "previstos_saida": int(tp + fp), "matriz": {"VN": int(tn), "FP": int(fp), "FN": int(fn), "VP": int(tp)},
           "acuracia": float((tp + tn) / len(y))}
    return out


def limiar_f1_no_treino(modelo_params, Xtr, ytr):
    """Escolhe o limiar que maximiza F1 em previsões out-of-fold DO TREINO (o teste não é usado)."""
    oof = cross_val_predict(xgb.XGBClassifier(**modelo_params), Xtr, ytr, method="predict_proba",
                            cv=StratifiedKFold(5, shuffle=True, random_state=42))[:, 1]
    grade = np.arange(0.05, 0.60, 0.01)
    f1s = [f1_score(ytr, (oof >= l).astype(int)) for l in grade]
    return float(grade[int(np.argmax(f1s))]), float(max(f1s))


def avaliar_classificacao(modelo_params, Xtr, ytr, te, p_te, p_lr):
    yte = te["saiu"].values
    lim, f1_tr = limiar_f1_no_treino(modelo_params, Xtr, ytr)
    k = int(len(yte) * 0.10)
    top10 = np.zeros(len(yte), dtype=int)
    top10[np.argsort(-p_te)[:k]] = 1
    top10_lr = np.zeros(len(yte), dtype=int)
    top10_lr[np.argsort(-p_lr)[:k]] = 1
    regra_persona = (te["persona"] == "Entusiasta Oscilante (1-4)").astype(int).values
    regra_ate4 = (te["atividades_ult_mes"] <= 4).astype(int).values  # Oscilante + Inerte
    linhas = [
        metricas_classe(yte, (p_te >= 0.5).astype(int), p_te, "XGBoost | limiar 0,50 (padrão)"),
        metricas_classe(yte, (p_te >= lim).astype(int), p_te, f"XGBoost | limiar {lim:.2f} (máx. F1 no treino)"),
        metricas_classe(yte, top10, p_te, "XGBoost | 10% de maior risco"),
        metricas_classe(yte, top10_lr, p_lr, "Logística | 10% de maior risco"),
        metricas_classe(yte, regra_persona, None, "Regra persona: Oscilante (1-4) = sai"),
        metricas_classe(yte, regra_ate4, None, "Regra: 0 a 4 treinos = sai"),
    ]
    # top 10% detalhado: composição por persona e taxa de saída vs. base
    sel = te.iloc[np.argsort(-p_te)[:k]]
    top_info = {"n": k, "score_minimo": float(np.sort(p_te)[::-1][k - 1]), "taxa_saida_top10": float(sel["saiu"].mean()),
                "taxa_saida_base": float(yte.mean()), "lift": float(sel["saiu"].mean() / yte.mean()),
                "pct_das_saidas_capturadas": float(sel["saiu"].sum() / yte.sum()),
                "composicao_persona": sel["persona"].value_counts(normalize=True).round(4).to_dict(),
                "composicao_plano": sel["plano"].value_counts(normalize=True).round(4).to_dict()}
    # métricas dentro da persona Oscilante (o modelo ordena bem dentro dela?)
    m = regra_persona == 1
    k_o = int(m.sum() * 0.10)
    idx_o = np.where(m)[0][np.argsort(-p_te[m])[:k_o]]
    dentro = {"auc_dentro_oscilante": float(roc_auc_score(yte[m], p_te[m])),
              "taxa_saida_oscilante": float(yte[m].mean()),
              "taxa_saida_top10_dentro_oscilante": float(yte[idx_o].mean()),
              "lift_top10_dentro_oscilante": float(yte[idx_o].mean() / yte[m].mean())}
    return {"limiar_escolhido_no_treino": lim, "f1_oof_treino": f1_tr, "tabela": linhas,
            "top10_xgboost": top_info, "dentro_da_persona": dentro}


def main():
    ass, ev, uso, usr, tk = carregar()
    tr = retrato("TREINO", "2026-03-31", ass, ev, uso, usr, tk)
    te = retrato("TESTE", "2026-06-30", ass, ev, uso, usr, tk)

    Xtr = matriz(tr)
    Xte = matriz(te, Xtr.columns)
    ytr, yte = tr["saiu"].values, te["saiu"].values

    params = dict(n_estimators=400, max_depth=4, learning_rate=0.05, subsample=0.8,
                  colsample_bytree=0.8, min_child_weight=5, eval_metric="auc", random_state=42)
    modelo = xgb.XGBClassifier(**params)
    modelo.fit(Xtr, ytr)
    p_te = modelo.predict_proba(Xte)[:, 1]
    te["score"] = p_te

    base = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
    base.fit(Xtr.fillna(0), ytr)
    p_lr = base.predict_proba(Xte.fillna(0))[:, 1]

    res = {
        "desenho": "treino 31/03/2026 (rótulo abr-jun) -> teste 30/06/2026 (rótulo jul-set)",
        "linhas": LOG,
        "metricas_teste": {
            "xgboost_auc": roc_auc_score(yte, p_te), "xgboost_lift10": lift_top(yte, p_te),
            "logistica_auc": roc_auc_score(yte, p_lr), "logistica_lift10": lift_top(yte, p_lr),
            "taxa_base_teste": float(yte.mean())},
    }

    # validação 1: taxa real e risco previsto por persona
    g = te.groupby("persona", observed=True).agg(n=("saiu", "size"), saiu=("saiu", "sum"),
                                                 taxa_real=("saiu", "mean"), risco_medio_previsto=("score", "mean"))
    g["pct_base"] = g["n"] / g["n"].sum()
    corte_top = np.quantile(p_te, 0.80)
    top = te[te["score"] >= corte_top]
    g["pct_do_top20_risco"] = top["persona"].value_counts(normalize=True).reindex(g.index)
    g["pct_das_saidas"] = g["saiu"] / g["saiu"].sum()
    res["persona_teste"] = g.reset_index().to_dict(orient="records")

    # validação 2: importância (ganho) e contribuições SHAP nativas do XGBoost
    imp = pd.Series(modelo.get_booster().get_score(importance_type="gain")).sort_values(ascending=False)
    res["importancia_gain_top10"] = imp.head(10).round(2).to_dict()
    contrib = modelo.get_booster().predict(xgb.DMatrix(Xte), pred_contribs=True)
    shap = pd.DataFrame(contrib[:, :-1], columns=Xte.columns)
    res["shap_medio_abs_top10"] = shap.abs().mean().sort_values(ascending=False).head(10).round(4).to_dict()

    # validação 3: efeito do nº de treinos no último mês (SHAP médio por faixa)
    faixa = pd.cut(te["atividades_ult_mes"], [-1, 0, 2, 4, 8, 15, np.inf],
                   labels=["0", "1-2", "3-4", "5-8", "9-15", "16+"])
    ef = pd.DataFrame({"faixa": faixa.values, "shap_ult_mes": shap["atividades_ult_mes"].values,
                       "shap_uso_total": shap[[c for c in shap.columns if c in NUM[4:16]]].sum(axis=1).values,
                       "saiu": yte, "score": p_te})
    res["efeito_treinos_ult_mes"] = (ef.groupby("faixa", observed=True)
                                     .agg(n=("saiu", "size"), taxa_real=("saiu", "mean"),
                                          risco_previsto=("score", "mean"),
                                          shap_treinos_ult_mes=("shap_ult_mes", "mean"),
                                          shap_bloco_uso=("shap_uso_total", "mean"))
                                     .reset_index().to_dict(orient="records"))

    # dentro da persona: o que diferencia quem sai (comparação de médias)
    osc = te[te["persona"] == "Entusiasta Oscilante (1-4)"]
    res["oscilante_quem_sai_vs_fica"] = (osc.groupby("saiu")[["atividades_ult_mes", "atividades_3m",
                                                              "tendencia_atividades", "sessoes_app_3m",
                                                              "tickets_90d", "tempo_de_casa_dias"]]
                                         .mean().round(2).to_dict(orient="index"))
    res["oscilante_taxa_por_plano"] = osc.groupby("plano")["saiu"].agg(["size", "mean"]).round(4).to_dict(orient="index")

    res["classificacao_teste"] = avaliar_classificacao(params, Xtr, ytr, te, p_te, p_lr)
    cl = res["classificacao_teste"]
    print(f"\nLimiar escolhido no treino (máx. F1 out-of-fold): {cl['limiar_escolhido_no_treino']:.2f}")
    tab = pd.DataFrame([{**{k: v for k, v in r.items() if k != "matriz"}, **r["matriz"]} for r in cl["tabela"]])
    print(tab.round(3).to_string(index=False))
    print("\nTop 10% XGBoost:", json.dumps(cl["top10_xgboost"], ensure_ascii=False))
    print("Dentro da persona:", cl["dentro_da_persona"])

    REL.mkdir(exist_ok=True)
    (REL / "xgboost_persona.json").write_text(json.dumps(res, ensure_ascii=False, indent=2, default=float),
                                             encoding="utf-8")
    pd.set_option("display.width", 200)
    print("\nMétricas no teste:", json.dumps(res["metricas_teste"], indent=1))
    print("\nPor persona (teste):\n", g.round(4))
    print("\nEfeito treinos último mês:\n", pd.DataFrame(res["efeito_treinos_ult_mes"]).round(4))
    print("\nImportância (gain):", res["importancia_gain_top10"])
    print("\nSHAP |médio|:", res["shap_medio_abs_top10"])
    print("\nOscilante quem sai x fica:", res["oscilante_quem_sai_vs_fica"])
    print("\nOscilante por plano:", res["oscilante_taxa_por_plano"])


if __name__ == "__main__":
    main()
