"""XGBoost · probabilidade de churn em 60 dias dos Entusiastas Oscilantes (Vitaliza · Grupo 04).

Entrada: dados/processados/base_modelo_churn.parquet (gerada por src/base_modelo_churn.py).
Treino: retratos de 31/01 a 31/07/2026 (rótulo = saiu em até 60 dias).
Aplicação: Oscilantes ativos em 30/09/2026 (horizonte até 29/11/2026).
Saída: saidas/xgboost_churn_oscilantes.csv
"""
from pathlib import Path
import pandas as pd
import xgboost as xgb

RAIZ = Path(__file__).resolve().parents[1]
df = pd.read_parquet(RAIZ / "dados" / "processados" / "base_modelo_churn.parquet")
X = pd.get_dummies(df.drop(columns=["user_id", "retrato", "churn_60d"]),
                   columns=["plano", "canal_cobranca", "canal_aquisicao", "sistema", "segmento"], dtype=float)

treino = df.churn_60d.notna()
corte = (df.retrato == "2026-09-30") & (df.segmento == "oscilante")
print(f"treino: {treino.sum():,} linhas | Oscilantes em 30/09: {corte.sum():,}")

modelo = xgb.XGBClassifier(n_estimators=850, learning_rate=0.03, max_depth=4, min_child_weight=20,
                           subsample=0.8, colsample_bytree=0.8, reg_lambda=5, random_state=42, n_jobs=4)
modelo.fit(X[treino], df.churn_60d[treino].astype(int))

out = df.loc[corte, ["user_id", "plano", "canal_cobranca"]].copy()
out["prob_churn_60d"] = modelo.predict_proba(X[corte])[:, 1]
out = out.sort_values("prob_churn_60d", ascending=False)
out.to_csv(RAIZ / "saidas" / "xgboost_churn_oscilantes.csv", index=False, float_format="%.4f")
print(out.head(10).to_string(index=False))
print(f"probabilidade média: {out.prob_churn_60d.mean():.1%}")
