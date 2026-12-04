"""Rede neural (MLP) no lugar do XGBoost: risco out-of-time, persona e uplift (T-learner).

Uso:
    .venv/Scripts/python src/11_rede_neural_persona.py

Reaproveita a montagem dos scripts 08 (retratos 31/03 e 30/06/2026) e 09 (teste A/B de agosto/2026),
para que a única diferença seja o modelo. Nada posterior a 30/09/2026 entra.

Rede: MLPClassifier (scikit-learn), camadas ocultas 64 e 32, ReLU, Adam, regularização L2 (alpha=1e-3),
early stopping com 15% do treino separado para validação. Pré-processamento ajustado SÓ no treino:
mediana para ausentes + coluna indicadora de ausência, padronização (média 0, desvio 1).
Para estabilidade, o score de risco é a média de 5 redes com sementes diferentes.
Explicação: importância por permutação (queda de AUC no teste ao embaralhar cada variável; dummies de uma categoria juntas).

Saída: relatorios/rede_neural_persona.json (só agregados).
"""

from __future__ import annotations

import importlib.util
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import xgboost as xgb

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent


def carregar_modulo(nome, arquivo):
    spec = importlib.util.spec_from_file_location(nome, ROOT / "src" / arquivo)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


m08 = carregar_modulo("m08", "08_xgboost_persona_oscilante.py")
m09 = carregar_modulo("m09", "09_xgboost_uplift_campanha.py")
SEMENTES = [1, 2, 3, 4, 5]


def rede(seed):
    return make_pipeline(
        SimpleImputer(strategy="median", add_indicator=True),
        StandardScaler(),
        MLPClassifier(hidden_layer_sizes=(64, 32), activation="relu", solver="adam", alpha=1e-3,
                      learning_rate_init=1e-3, batch_size=256, max_iter=300, early_stopping=True,
                      validation_fraction=0.15, n_iter_no_change=15, random_state=seed))


class Conjunto:
    """Média de várias redes com sementes diferentes (reduz a variação entre treinos)."""

    def __init__(self, sementes=SEMENTES):
        self.sementes = sementes

    def fit(self, X, y):
        self.redes = [rede(s).fit(X, y) for s in self.sementes]
        self.classes_ = np.array([0, 1])
        self.epocas = [r[-1].n_iter_ for r in self.redes]
        return self

    def predict_proba(self, X):
        p = np.mean([r.predict_proba(X)[:, 1] for r in self.redes], axis=0)
        return np.column_stack([1 - p, p])


def importancia_permutacao(modelo, X, y, auc_base, repeticoes=3, seed=0):
    """Queda média de AUC ao embaralhar cada coluna (as dummies de uma categoria são embaralhadas juntas)."""
    rng = np.random.default_rng(seed)
    grupos = {}
    for c in X.columns:
        chave = next((cat for cat in m08.CAT if c.startswith(cat + "_")), c)
        grupos.setdefault(chave, []).append(c)
    queda = {}
    for nome, cols in grupos.items():
        q = []
        for _ in range(repeticoes):
            Xp = X.copy()
            perm = rng.permutation(len(X))
            Xp[cols] = X[cols].values[perm]
            q.append(auc_base - roc_auc_score(y, modelo.predict_proba(Xp)[:, 1]))
        queda[nome] = float(np.mean(q))
    return pd.Series(queda).sort_values(ascending=False)


def limiar_f1_treino(X, y):
    oof = np.zeros(len(y))
    for tr, va in StratifiedKFold(5, shuffle=True, random_state=42).split(X, y):
        oof[va] = Conjunto([1, 2]).fit(X.iloc[tr], y[tr]).predict_proba(X.iloc[va])[:, 1]
    from sklearn.metrics import f1_score
    grade = np.arange(0.05, 0.60, 0.01)
    f1s = [f1_score(y, (oof >= l).astype(int)) for l in grade]
    return float(grade[int(np.argmax(f1s))]), float(max(f1s))


def risco():
    ass, ev, uso, usr, tk = m08.carregar()
    tr = m08.retrato("TREINO", "2026-03-31", ass, ev, uso, usr, tk)
    te = m08.retrato("TESTE", "2026-06-30", ass, ev, uso, usr, tk)
    Xtr = m08.matriz(tr)
    Xte = m08.matriz(te, Xtr.columns)
    ytr, yte = tr["saiu"].values, te["saiu"].values

    print("\nTreinando 5 redes (risco)...")
    nn = Conjunto().fit(Xtr, ytr)
    p_nn = nn.predict_proba(Xte)[:, 1]
    print("  épocas até o early stopping:", nn.epocas)

    xg = xgb.XGBClassifier(n_estimators=400, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8,
                           min_child_weight=5, eval_metric="auc", random_state=42).fit(Xtr, ytr)
    p_xg = xg.predict_proba(Xte)[:, 1]
    lr = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=2000)).fit(Xtr, ytr)
    p_lr = lr.predict_proba(Xte)[:, 1]

    lim, f1_tr = limiar_f1_treino(Xtr, ytr)
    k = int(len(yte) * 0.10)

    def topk(p):
        z = np.zeros(len(p), dtype=int)
        z[np.argsort(-p)[:k]] = 1
        return z

    tabela = [
        m08.metricas_classe(yte, (p_nn >= 0.5).astype(int), p_nn, "Rede neural | limiar 0,50 (padrão)"),
        m08.metricas_classe(yte, (p_nn >= lim).astype(int), p_nn, f"Rede neural | limiar {lim:.2f} (máx. F1 no treino)"),
        m08.metricas_classe(yte, topk(p_nn), p_nn, "Rede neural | 10% de maior risco"),
        m08.metricas_classe(yte, topk(p_xg), p_xg, "XGBoost | 10% de maior risco"),
        m08.metricas_classe(yte, topk(p_lr), p_lr, "Logística | 10% de maior risco"),
    ]
    te = te.assign(score=p_nn)
    sel = te.iloc[np.argsort(-p_nn)[:k]]
    top10 = {"n": k, "taxa_saida_top10": float(sel["saiu"].mean()), "taxa_saida_base": float(yte.mean()),
             "lift": float(sel["saiu"].mean() / yte.mean()),
             "pct_das_saidas_capturadas": float(sel["saiu"].sum() / yte.sum()),
             "composicao_persona": sel["persona"].value_counts(normalize=True).round(4).to_dict(),
             "composicao_plano": sel["plano"].value_counts(normalize=True).round(4).to_dict(),
             "sobreposicao_com_top10_xgboost": float((topk(p_nn) & topk(p_xg)).sum() / k)}

    g = te.groupby("persona", observed=True).agg(n=("saiu", "size"), taxa_real=("saiu", "mean"),
                                                 risco_previsto=("score", "mean"))
    top20 = te[te["score"] >= np.quantile(p_nn, 0.8)]
    g["pct_do_top20_risco"] = top20["persona"].value_counts(normalize=True).reindex(g.index)
    m = (te["persona"] == "Entusiasta Oscilante (1-4)").values
    k_o = int(m.sum() * 0.10)
    idx_o = np.where(m)[0][np.argsort(-p_nn[m])[:k_o]]
    dentro = {"auc_dentro_oscilante": float(roc_auc_score(yte[m], p_nn[m])),
              "taxa_saida_oscilante": float(yte[m].mean()),
              "taxa_saida_top10_dentro_oscilante": float(yte[idx_o].mean()),
              "lift_top10_dentro_oscilante": float(yte[idx_o].mean() / yte[m].mean())}

    faixa = pd.cut(te["atividades_ult_mes"], [-1, 0, 2, 4, 8, 15, np.inf], labels=["0", "1-2", "3-4", "5-8", "9-15", "16+"])
    efeito = (te.assign(faixa=faixa).groupby("faixa", observed=True)
              .agg(n=("saiu", "size"), taxa_real=("saiu", "mean"), risco_previsto_rede=("score", "mean"))
              .reset_index())

    print("Importância por permutação (pode levar alguns minutos)...")
    imp = importancia_permutacao(nn, Xte, yte, auc_base=roc_auc_score(yte, p_nn))

    return {"metricas_auc": {"rede_neural": roc_auc_score(yte, p_nn), "xgboost": roc_auc_score(yte, p_xg),
                             "logistica": roc_auc_score(yte, p_lr)},
            "epocas_early_stopping": nn.epocas, "limiar_escolhido_no_treino": lim, "f1_oof_treino": f1_tr,
            "tabela": tabela, "top10_rede": top10, "persona": g.reset_index().to_dict(orient="records"),
            "dentro_da_persona": dentro, "efeito_treinos_ult_mes": efeito.to_dict(orient="records"),
            "importancia_permutacao_top10": imp.head(10).round(4).to_dict()}


def uplift():
    m09.LOG.clear()
    print("\nMontagem da campanha")
    d = m09.montar()
    X = pd.get_dummies(d[m09.NUM + m09.CAT], columns=m09.CAT, dtype=float)
    y, t = d["perdido"].values, d["tratado"].values
    up = np.zeros(len(y))
    print("Treinando T-learner com redes (5 dobras x 2 grupos)...")
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=42).split(X, y * 2 + t):
        Xtr, ytr, ttr = X.iloc[tr], y[tr], t[tr]
        mc = Conjunto([1, 2, 3]).fit(Xtr[ttr == 0], ytr[ttr == 0])
        mt = Conjunto([1, 2, 3]).fit(Xtr[ttr == 1], ytr[ttr == 1])
        up[te] = mc.predict_proba(X.iloc[te])[:, 1] - mt.predict_proba(X.iloc[te])[:, 1]
    d["uplift_prev"] = up

    obs = {p: m09.dif_prop(y[(d["persona"] == p).values], t[(d["persona"] == p).values]) for p in m09.PERSONAS}
    m_sd = ((d["persona"] == "Inerte (0)") & (d["renov_ligada_envio"] == 1)).values
    obs["Inerte (0) | renovação ligada no envio"] = m09.dif_prop(y[m_sd], t[m_sd])
    prev = (100 * d.groupby("persona", observed=True)["uplift_prev"].mean()).round(2).to_dict()
    prev["Inerte (0) | renovação ligada no envio"] = round(100 * float(d.loc[m_sd, "uplift_prev"].mean()), 2)

    d["decil"] = pd.qcut(d["uplift_prev"].rank(method="first", ascending=False), 10, labels=range(1, 11)).astype(int)
    dec = []
    for kk, g in d.groupby("decil"):
        r = m09.dif_prop(g["perdido"].values, g["tratado"].values)
        r.update({"decil": int(kk), "uplift_previsto_pp": 100 * g["uplift_prev"].mean(),
                  "pct_oscilante": float((g["persona"] == m09.PERSONAS[1]).mean()),
                  "pct_inerte": float((g["persona"] == m09.PERSONAS[0]).mean())})
        dec.append(r)
    top, bot = d[d["decil"] <= 3], d[d["decil"] == 10]
    return {"uplift_observado": obs, "uplift_previsto_rede_pp": prev, "decis": dec,
            "top30_contatar": {"composicao": top["persona"].value_counts(normalize=True).round(4).to_dict(),
                               **m09.dif_prop(top["perdido"].values, top["tratado"].values)},
            "bottom10_nao_contatar": {"composicao": bot["persona"].value_counts(normalize=True).round(4).to_dict(),
                                      **m09.dif_prop(bot["perdido"].values, bot["tratado"].values)}}


def main():
    res = {"modelo": "MLP 64-32 ReLU, Adam, alpha=1e-3, early stopping; média de sementes",
           "risco": risco(), "uplift": uplift()}
    (ROOT / "relatorios" / "rede_neural_persona.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=2, default=float), encoding="utf-8")

    pd.set_option("display.width", 220)
    r = res["risco"]
    print("\n=== RISCO (teste 30/06 -> jul-set) ===")
    print("AUC:", {k: round(v, 3) for k, v in r["metricas_auc"].items()}, "| épocas:", r["epocas_early_stopping"])
    tab = pd.DataFrame([{**{k: v for k, v in x.items() if k != "matriz"}, **x["matriz"]} for x in r["tabela"]])
    print(tab.drop(columns=["acuracia"]).round(3).to_string(index=False))
    print("Top 10% rede:", json.dumps(r["top10_rede"], ensure_ascii=False))
    print("Por persona:\n", pd.DataFrame(r["persona"]).round(4).to_string(index=False))
    print("Dentro da persona:", {k: round(v, 3) for k, v in r["dentro_da_persona"].items()})
    print("Efeito treinos último mês:\n", pd.DataFrame(r["efeito_treinos_ult_mes"]).round(3).to_string(index=False))
    print("Permutação (queda de AUC):", r["importancia_permutacao_top10"])
    u = res["uplift"]
    print("\n=== UPLIFT (A/B agosto) ===")
    print("Previsto pela rede (pp):", u["uplift_previsto_rede_pp"])
    print(pd.DataFrame(u["decis"])[["decil", "uplift_previsto_pp", "uplift_pp", "pct_oscilante", "pct_inerte"]]
          .round(3).to_string(index=False))
    for kk in ["top30_contatar", "bottom10_nao_contatar"]:
        x = u[kk]
        print(kk, x["composicao"], f"uplift real {x['uplift_pp']:+.2f} pp IC95 [{x['ic95_pp'][0]:+.1f}; {x['ic95_pp'][1]:+.1f}]")


if __name__ == "__main__":
    main()
