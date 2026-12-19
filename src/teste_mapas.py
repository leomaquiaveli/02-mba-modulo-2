"""Objetivo 5 do case: os mapas de calor melhoram a previsão? Leitura por contagem de pixels, sem custo.

Só há mapas de 31/07 e 30/09, e apenas 31/07 tem o desfecho. Por isso a comparação é uma
validação cruzada dentro de 31/07 (grupo B), e não uma separação no tempo como no modelo principal.
Grava só números agregados em saidas/teste_mapas.json.
"""
import io
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from PIL import Image
from scipy import ndimage
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import app_modelo as md

RAIZ = Path(__file__).resolve().parents[1]
ARQUIVO = RAIZ / "dados/brutos/heatmaps/heatmaps_2026-07-31.zip"
PARQUE, AGUA, AVENIDA = (197, 226, 175), (170, 207, 230), (250, 236, 190)


def medir(imagem):
    """Variáveis de um mapa. A rota vai do laranja (poucas passagens) ao amarelo (muitas)."""
    a = np.asarray(imagem.convert("RGB"), dtype=int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    rota = (r > 200) & (r - b > 70)
    n = int(rota.sum())
    f = {"rota_px": n, "intensa": 0.0, "media": 0.0, "parque": 0.0, "agua": 0.0, "avenida": 0.0,
         "espalhamento": 0.0, "trechos": 0, "celulas": 0, "repeticao": 0.0}
    if not n:
        return f
    f["intensa"] = float((g[rota] >= 190).mean())
    f["media"] = float(((g[rota] >= 140) & (g[rota] < 190)).mean())
    for nome, cor in (("parque", PARQUE), ("agua", AGUA), ("avenida", AVENIDA)):
        fundo = (np.abs(a - cor).sum(axis=2) < 12)
        f[nome] = float(ndimage.binary_dilation(fundo, iterations=3)[rota].mean())
    y, x = np.nonzero(rota)
    f["espalhamento"] = float(np.hypot(x.std(), y.std()))
    f["trechos"] = int(ndimage.label(rota, structure=np.ones((3, 3)))[1])
    f["celulas"] = len(set(zip(y // 16, x // 16)))
    f["repeticao"] = n / f["celulas"]
    return f


def _ler(arquivo, nomes):
    with zipfile.ZipFile(arquivo) as z:
        return [{"user_id": Path(n).stem, **medir(Image.open(io.BytesIO(z.read(n))))} for n in nomes]


def extrair(arquivo=ARQUIVO, processos=4):
    with zipfile.ZipFile(arquivo) as z:
        nomes = [n for n in z.namelist() if n.endswith(".png") and not n.startswith("__MACOSX")]
    partes = Parallel(n_jobs=processos)(delayed(_ler)(arquivo, nomes[i::processos]) for i in range(processos))
    return pd.DataFrame([linha for parte in partes for linha in parte]).sort_values("user_id", ignore_index=True)


def modelo(extras):
    """A mesma logística do app, com as variáveis do mapa padronizadas ao lado."""
    base = md.logistica()
    if extras:
        base[0].transformers.append(("mapa", StandardScaler(), extras))
    return base


def estimador(tipo, extras):
    if tipo == "boosting":
        return HistGradientBoostingClassifier(max_depth=3, learning_rate=0.03, max_iter=250,
                                              min_samples_leaf=50, random_state=42)
    if tipo == "só mapas":
        return make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
    return modelo(extras)


def _dobra(tipo, extras, x, y, treino, teste):
    m = estimador(tipo, extras)
    m.fit(x.iloc[treino], y[treino])
    return teste, m.predict_proba(x.iloc[teste])[:, 1]


def prever(tipo, extras, x, y, repeticoes=3):
    """Probabilidade fora da amostra: média de validações cruzadas de 5 partes, nas mesmas divisões."""
    tarefas = [delayed(_dobra)(tipo, extras, x, y, tr, te) for s in range(repeticoes)
               for tr, te in StratifiedKFold(5, shuffle=True, random_state=s).split(x, y)]
    prob = np.zeros(len(y))
    for teste, p in Parallel(n_jobs=4)(tarefas):
        prob[teste] += p / repeticoes
    return prob


def main():
    p = md.carregar()
    b = p[(p.retrato == md.VALIDACAO) & (p.grupo == "B")]
    mapas = extrair()
    cols = [c for c in mapas.columns if c != "user_id"]
    n0 = len(b)
    b = b.merge(mapas, on="user_id", how="inner", validate="1:1").reset_index(drop=True)
    y = b.churn_60d.to_numpy().astype(int)
    print(f"mapas lidos {len(mapas):,} · grupo B de 31/07: {n0:,} → {len(b):,} com mapa · saídas {y.sum():,}")

    tudo = pd.get_dummies(b[md.X_COLS + cols], columns=md.CAT, dtype=float)
    versoes = {
        "logística": (b[md.X_COLS], [], b[md.X_COLS + cols], cols),
        "boosting": (tudo.drop(columns=cols), [], tudo, cols),
    }
    rng = np.random.default_rng(42)
    amostras = [rng.integers(0, len(y), len(y)) for _ in range(1000)]
    resultado = {}
    for tipo, (x_sem, e_sem, x_com, e_com) in versoes.items():
        sem, com = prever(tipo, e_sem, x_sem, y), prever(tipo, e_com, x_com, y)
        difs = [roc_auc_score(y[i], com[i]) - roc_auc_score(y[i], sem[i]) for i in amostras]
        resultado[tipo] = {
            "auc_sem": round(float(roc_auc_score(y, sem)), 4), "auc_com": round(float(roc_auc_score(y, com)), 4),
            "pr_auc_sem": round(float(average_precision_score(y, sem)), 4),
            "pr_auc_com": round(float(average_precision_score(y, com)), 4),
            "ganho_auc": round(float(np.mean(difs)), 4),
            "ganho_auc_ic95": np.percentile(difs, [2.5, 97.5]).round(4).tolist()}
    so_mapas = round(float(roc_auc_score(y, prever("só mapas", cols, b[cols], y))), 4)

    saida = {"pessoas": len(b), "saidas": int(y.sum()), "mapas_lidos": len(mapas), "modelos": resultado,
             "auc_so_mapas": so_mapas}
    (RAIZ / "saidas/teste_mapas.json").write_text(json.dumps(saida, ensure_ascii=False, indent=2) + "\n",
                                                  encoding="utf-8")
    print(json.dumps(saida, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
