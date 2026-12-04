"""Exporta os dados da animação do XGBoost (relatorios/animacao_xgboost.json).

Uso:
    .venv/Scripts/python src/10_animacao_dados.py

Reaproveita o desenho do script 08 (treino 31/03/2026 -> teste 30/06/2026) e grava:
  - amostra aleatória de 240 assinantes do teste, SEM user_id: rótulo real, persona, plano e o
    score depois de 0, 1, 5, 10, 25, 50, 100, 200 e 400 árvores (iteration_range do XGBoost);
  - as primeiras divisões da árvore 1 (texto do próprio modelo);
  - os agregados finais do teste (matriz de confusão do top 10%, métricas).
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import xgboost as xgb

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("m08", ROOT / "src" / "08_xgboost_persona_oscilante.py")
m08 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m08)

ARVORES = [1, 5, 10, 25, 50, 100, 200, 400]


def main():
    ass, ev, uso, usr, tk = m08.carregar()
    tr = m08.retrato("TREINO", "2026-03-31", ass, ev, uso, usr, tk)
    te = m08.retrato("TESTE", "2026-06-30", ass, ev, uso, usr, tk)
    Xtr = m08.matriz(tr)
    Xte = m08.matriz(te, Xtr.columns)
    params = dict(n_estimators=400, max_depth=4, learning_rate=0.05, subsample=0.8,
                  colsample_bytree=0.8, min_child_weight=5, eval_metric="auc", random_state=42)
    modelo = xgb.XGBClassifier(**params).fit(Xtr, tr["saiu"].values)

    base = float(tr["saiu"].mean())
    rng = np.random.default_rng(7)
    idx = np.sort(rng.choice(len(te), 240, replace=False))
    scores = {0: np.full(len(idx), base)}
    for k in ARVORES:
        scores[k] = modelo.predict_proba(Xte.iloc[idx], iteration_range=(0, k))[:, 1]
    amostra = [{"y": int(te["saiu"].iloc[i]), "persona": str(te["persona"].iloc[i]), "plano": te["plano"].iloc[i],
                "s": [round(float(scores[k][j]), 4) for k in [0] + ARVORES]}
               for j, i in enumerate(idx)]

    arvore1 = modelo.get_booster().get_dump(with_stats=False)[0]
    p_full = modelo.predict_proba(Xte)[:, 1]
    k10 = int(len(te) * 0.10)
    out = {"arvores": [0] + ARVORES, "taxa_base_treino": base, "amostra": amostra,
           "arvore1_texto": arvore1.splitlines()[:12],
           "teste": {"n": len(te), "saiu": int(te["saiu"].sum()), "corte_top10": float(np.sort(p_full)[::-1][k10 - 1])}}
    (ROOT / "relatorios" / "animacao_xgboost.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print("árvore 1:\n" + "\n".join(out["arvore1_texto"]))
    print("score médio por nº de árvores (saiu / ficou):")
    y = np.array([a["y"] for a in amostra])
    for t, k in enumerate([0] + ARVORES):
        s = np.array([a["s"][t] for a in amostra])
        print(f"  {k:>3} árvores: saiu {s[y == 1].mean():.3f} | ficou {s[y == 0].mean():.3f}")
    print("corte top10:", out["teste"]["corte_top10"], "| amostra saiu:", y.sum())


if __name__ == "__main__":
    main()
