"""XGBoost de churn em 60 dias (Vitaliza · Grupo 04).

Separação no tempo:
  treino     = retratos 31/01 a 30/04 (rótulos até 29/06)
  ajuste     = retrato 31/05 (parada antecipada e limiar de corte; rótulo até 30/07)
  teste      = retrato 31/07 (rótulo até 29/09) -> métricas reportadas
  final      = retreino com 31/01 a 31/07 e escore em 30/09/2026 (horizonte até 29/11/2026)
Duas versões: COM e SEM a variável renov_desligada (o aviso da loja).
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import (roc_auc_score, average_precision_score, precision_score,
                             recall_score, f1_score, confusion_matrix)

RAIZ = Path(__file__).resolve().parents[1]
df = pd.read_parquet(RAIZ / "dados" / "processados" / "base_modelo_churn.parquet")
CAT = ["plano", "canal_cobranca", "canal_aquisicao", "sistema", "segmento"]
NAO_X = ["user_id", "retrato", "churn_60d"]
X_all = pd.get_dummies(df.drop(columns=NAO_X), columns=CAT, dtype=float)
y_all = df.churn_60d

T = lambda d: df.retrato == pd.Timestamp(d)
m_tr = df.retrato.between("2026-01-31", "2026-04-30")
m_aj, m_te, m_sc = T("2026-05-31"), T("2026-07-31"), T("2026-09-30")
m_final = df.retrato.between("2026-01-31", "2026-07-31")
print(f"treino {m_tr.sum():,} | ajuste {m_aj.sum():,} | teste {m_te.sum():,} | escore {m_sc.sum():,}")

PARAMS = dict(n_estimators=2000, learning_rate=0.03, max_depth=4, min_child_weight=20,
              subsample=0.8, colsample_bytree=0.8, reg_lambda=5, eval_metric="aucpr",
              early_stopping_rounds=100, random_state=42, n_jobs=4)


def metricas(y, p, lim):
    pred = (p >= lim).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    k = int(np.ceil(0.10 * len(p)))
    top = np.argsort(-p)[:k]
    prec_top = y.iloc[top].mean() if hasattr(y, "iloc") else y[top].mean()
    return dict(n=len(y), taxa_churn=float(np.mean(y)), auc=roc_auc_score(y, p),
                pr_auc=average_precision_score(y, p), limiar=lim,
                precisao=precision_score(y, pred, zero_division=0), recall=recall_score(y, pred),
                f1=f1_score(y, pred), vp=int(tp), fp=int(fp), fn=int(fn), vn=int(tn),
                top10_n=k, top10_precisao=float(prec_top),
                top10_recall=float(np.asarray(y)[top].sum() / np.sum(y)),
                top10_lift=float(prec_top / np.mean(y)))


resultado = {}
for versao, drop in [("com_aviso", []), ("sem_aviso", ["renov_desligada", "n_desligou_hist"])]:
    X = X_all.drop(columns=drop)
    mdl = xgb.XGBClassifier(**PARAMS)
    mdl.fit(X[m_tr], y_all[m_tr], eval_set=[(X[m_aj], y_all[m_aj])], verbose=False)
    p_aj = mdl.predict_proba(X[m_aj])[:, 1]
    # limiar: o que maximiza F1 no retrato de ajuste (nunca no teste)
    grade = np.arange(0.05, 0.95, 0.01)
    lim = float(grade[np.argmax([f1_score(y_all[m_aj], p_aj >= g) for g in grade])])
    p_te = mdl.predict_proba(X[m_te])[:, 1]
    y_te = y_all[m_te].astype(int).reset_index(drop=True)
    osc = (df.loc[m_te, "segmento"] == "oscilante").reset_index(drop=True)
    r = {"arvores": int(mdl.best_iteration + 1),
         "base": metricas(y_te, p_te, lim),
         "oscilantes": metricas(y_te[osc].reset_index(drop=True), p_te[osc.values], lim)}
    # só quem tem renovação nos próximos 60 dias (tira o efeito "anual longe da renovação não sai")
    ren = osc & (df.loc[m_te, "renova_em_60d"] == 1).reset_index(drop=True)
    r["oscilantes_renova60"] = metricas(y_te[ren].reset_index(drop=True), p_te[ren.values], lim)
    # calibração por decil nos oscilantes
    d = pd.DataFrame({"p": p_te[osc.values], "y": y_te[osc].values})
    d["decil"] = pd.qcut(d.p.rank(method="first", ascending=False), 10, labels=range(1, 11))
    r["decis_oscilantes"] = d.groupby("decil", observed=True).agg(
        n=("y", "size"), prob_media=("p", "mean"), churn_real=("y", "mean"), churners=("y", "sum")).reset_index().to_dict("records")
    # importância (SHAP nativo do XGBoost) nos oscilantes do teste
    contrib = mdl.get_booster().predict(xgb.DMatrix(X[m_te][osc.values]), pred_contribs=True)[:, :-1]
    imp = pd.Series(np.abs(contrib).mean(0), index=X.columns).sort_values(ascending=False)
    sinal = pd.Series([np.corrcoef(X[m_te][osc.values][c].fillna(-1), contrib[:, i])[0, 1]
                       if X[m_te][osc.values][c].fillna(-1).std() > 0 else 0 for i, c in enumerate(X.columns)], index=X.columns)
    r["shap_oscilantes"] = [{"var": v, "shap_abs": float(imp[v]), "direcao": float(sinal[v])} for v in imp.index[:12]]

    # modelo final: retreina com jan-jul, mesmo nº de árvores, e escora 30/09
    pf = {k: v for k, v in PARAMS.items() if k != "early_stopping_rounds"}
    pf["n_estimators"] = int(r["arvores"] * 1.15)
    fin = xgb.XGBClassifier(**pf).fit(X[m_final], y_all[m_final])
    df.loc[m_sc, f"prob_{versao}"] = fin.predict_proba(X[m_sc])[:, 1]
    r["limiar_f1"] = lim
    resultado[versao] = r
    b, o = r["base"], r["oscilantes"]
    print(f"\n[{versao}] árvores={r['arvores']} limiar={lim:.2f}")
    for nome, m in [("base", b), ("oscilantes", o), ("osc_ren60", r["oscilantes_renova60"])]:
        print(f"  {nome:10s} n={m['n']:,} churn={m['taxa_churn']:.1%} AUC={m['auc']:.3f} PR-AUC={m['pr_auc']:.3f} "
              f"P={m['precisao']:.1%} R={m['recall']:.1%} F1={m['f1']:.3f} | VP={m['vp']} FP={m['fp']} FN={m['fn']} VN={m['vn']} "
              f"| top10%: n={m['top10_n']} prec={m['top10_precisao']:.1%} recall={m['top10_recall']:.1%} lift={m['top10_lift']:.1f}x")

# regra simples para comparar: "renovação desligada = sai"
y_te = y_all[m_te].astype(int).values
osc = (df.loc[m_te, "segmento"] == "oscilante").values
for nome, msk in [("base", np.ones_like(osc)), ("oscilantes", osc)]:
    rr = df.loc[m_te, "renov_desligada"].values[msk]
    resultado.setdefault("regra_aviso", {})[nome] = dict(
        precisao=precision_score(y_te[msk], rr), recall=recall_score(y_te[msk], rr), f1=f1_score(y_te[msk], rr))
print("\nregra 'renovação desligada':", json.dumps(resultado["regra_aviso"], indent=0))

sc = df.loc[m_sc & (df.segmento == "oscilante"),
            ["user_id", "plano", "canal_cobranca", "renov_desligada", "dias_ate_renovacao", "atividades_m0",
             "atividades_tend", "prob_com_aviso", "prob_sem_aviso"]].copy()
taxa = sc.canal_cobranca.map({"app_store": .15, "google_play": .15, "web_cartao": .035, "web_pix": .0099})
sc["receita_liq_mes"] = np.where(sc.plano == "anual", 299.90 / 12, 39.90) * (1 - taxa)
sc["faixa_risco"] = pd.cut(sc.prob_com_aviso, [0, .10, .30, 1.0], labels=["baixo (<10%)", "medio (10-30%)", "alto (>=30%)"], include_lowest=True)
sc = sc.sort_values("prob_com_aviso", ascending=False)
sc.to_csv(RAIZ / "saidas" / "score_churn_oscilantes_20260930.csv", index=False, float_format="%.4f")
resumo = sc.groupby("faixa_risco", observed=False).agg(
    assinantes=("user_id", "size"), prob_media=("prob_com_aviso", "mean"),
    saidas_esperadas=("prob_com_aviso", "sum"), receita_mes=("receita_liq_mes", "sum"),
    receita_esperada_perdida=("receita_liq_mes", lambda s: (s * sc.loc[s.index, "prob_com_aviso"]).sum())).reset_index()
resultado["escore_30set"] = dict(n=len(sc), prob_media=float(sc.prob_com_aviso.mean()),
                                 prob_media_sem_aviso=float(sc.prob_sem_aviso.mean()),
                                 saidas_esperadas=float(sc.prob_com_aviso.sum()),
                                 renov_desligada=int(sc.renov_desligada.sum()),
                                 receita_mes=float(sc.receita_liq_mes.sum()),
                                 faixas=resumo.astype({"faixa_risco": str}).to_dict("records"))
print("\nescore 30/09 · oscilantes:\n", resumo.to_string(index=False))
print(f"prob média {sc.prob_com_aviso.mean():.1%} | saídas esperadas até 29/11: {sc.prob_com_aviso.sum():.0f} | renov desligada {sc.renov_desligada.sum()}")
json.dump(resultado, open(RAIZ / "saidas" / "modelo_churn_metricas.json", "w"), indent=2, default=float, ensure_ascii=False)
