"""Variáveis de comportamento ao ar livre a partir dos mapas de calor (sem API, custo zero).

Uso:
    .venv/Scripts/python src/04_limpeza.py       # antes
    .venv/Scripts/python src/05_base_unica.py    # antes
    .venv/Scripts/python src/06_heatmaps.py

Entradas: os dois ZIPs de documentos/exhibits-m2/heatmaps/ (lidos em memória, nada é extraído),
assinaturas.csv e dados_tratados/{atividades_limpo,base_assinantes}.parquet.

Saídas:
    dados_tratados/heatmaps_features.parquet           uma linha por assinante e data (local, fora do Git)
    dados_tratados/base_assinantes_heatmaps.parquet    base única + variáveis de imagem (local)
    relatorios/heatmaps.json                           só agregados (vai ao Git)

Método: cada imagem é 192x192 com um mapa de fundo estilizado de cores fixas (dicionário: verde parque,
azul água, areia praia, amarelo avenida; o resto é rua). A rota são os pixels em tons quentes
(vermelho - azul > 75). O terreno sob a rota é o do pixel de fundo mais próximo.
A imagem NÃO informa o tipo de treino; a seção de validação mede quanto a forma da rota o prevê.
"""

from __future__ import annotations

import hashlib
import io
import json
import time
import zipfile
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_predict

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "documentos" / "exhibits-m2"
OUT = ROOT / "dados_tratados"
REL = ROOT / "relatorios"
DATAS = ["2026-07-31", "2026-09-30"]
DIC_LINHAS = {"2026-07-31": 12426, "2026-09-30": 13047}

# cores do fundo: rua (quadra), rua (linha), parque, água, avenida, praia
FUNDO = np.array([(236, 233, 226), (252, 252, 250), (197, 226, 175), (170, 207, 230), (250, 236, 190), (240, 228, 196)], int)
CLASSE = np.array([0, 0, 1, 2, 3, 4])  # 0 rua, 1 parque, 2 água, 3 avenida, 4 praia
NOMES = ["rua", "parque", "agua", "avenida", "praia"]
OITO = np.ones((3, 3), int)

FEATURES_MODELO = [
    "rota_frac", "pct_rua", "pct_parque", "pct_agua", "pct_avenida", "pct_praia", "pct_intenso", "extensao",
    "area_caixa", "densidade_caixa", "linearidade", "componentes", "maior_componente", "voltas",
    "maior_volta_area", "circularidade_max", "borda_frac", "espessura",
]


def analisar(png: bytes) -> dict[str, Any]:
    a = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(int)
    h, w, _ = a.shape
    rota = ((a[..., 0] - a[..., 2]) > 75) & (a[..., 0] > 190)
    classe = CLASSE[((a[..., None, :] - FUNDO[None, None]) ** 2).sum(-1).argmin(-1)]
    # preenche o fundo escondido pela rota (1 px de folga para a borda suavizada)
    perto = ndimage.binary_dilation(rota, iterations=1)
    idx = ndimage.distance_transform_edt(perto, return_distances=False, return_indices=True)
    fundo = classe[tuple(idx)]

    r: dict[str, Any] = {f"mapa_{n}": float((fundo == i).mean()) for i, n in enumerate(NOMES)}
    n_rota = int(rota.sum())
    r["rota_px"] = n_rota
    r["rota_frac"] = n_rota / (h * w)
    if n_rota == 0:
        return r

    sob = fundo[rota]
    for i, n in enumerate(NOMES):
        r[f"pct_{n}"] = float((sob == i).mean())
    r["pct_intenso"] = float((a[..., 1][rota] >= 200).mean())  # amarelo = trecho mais repetido

    ys, xs = np.nonzero(rota)
    alt, larg = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
    r["extensao"] = max(alt, larg) / max(h, w)
    r["area_caixa"] = (alt * larg) / (h * w)
    r["densidade_caixa"] = n_rota / (alt * larg)
    if n_rota > 2:
        ev = np.linalg.eigvalsh(np.cov(np.vstack([xs, ys])))
        r["linearidade"] = float(1 - ev[0] / ev[1]) if ev[1] > 0 else 0.0
    rot, n = ndimage.label(rota, structure=OITO)
    tam = np.bincount(rot.ravel())[1:]
    r["componentes"] = int((tam >= 10).sum())
    r["maior_componente"] = float(tam.max() / n_rota)

    # voltas fechadas (buracos cercados pela rota) e o quão redondas são
    fechada = ndimage.binary_closing(rota, structure=OITO)
    buracos = ndimage.binary_fill_holes(fechada) & ~fechada
    brot, bn = ndimage.label(buracos)
    voltas, maior, circ = 0, 0, 0.0
    for i, caixa in enumerate(ndimage.find_objects(brot), start=1):
        m = np.pad(brot[caixa] == i, 1)
        area = int(m.sum())
        if area < 20:
            continue
        # perímetro por arestas, corrigido por pi/4 para não penalizar curvas em grade de pixels
        per = (np.count_nonzero(m[1:] != m[:-1]) + np.count_nonzero(m[:, 1:] != m[:, :-1])) * np.pi / 4
        voltas += 1
        maior = max(maior, area)
        circ = max(circ, min(1.0, 4 * np.pi * area / per**2))
    r["voltas"], r["maior_volta_area"], r["circularidade_max"] = voltas, maior / (h * w), circ
    borda = np.concatenate([rota[0], rota[-1], rota[:, 0], rota[:, -1]])
    r["borda_frac"] = float(borda.mean())
    r["espessura"] = float(ndimage.distance_transform_edt(rota)[rota].mean())

    grupos = {"parque": r["pct_parque"], "orla": r["pct_agua"] + r["pct_praia"], "avenida": r["pct_avenida"], "rua": r["pct_rua"]}
    topo = max(grupos, key=grupos.get)
    r["ambiente_predominante"] = topo if grupos[topo] >= 0.5 else "misto"
    return r


def extrair() -> tuple[pd.DataFrame, dict[str, Any]]:
    linhas, auditoria = [], {}
    for data in DATAS:
        t0 = time.time()
        hashes: dict[str, int] = {}
        falhas = 0
        formatos: set[tuple[int, int]] = set()
        with zipfile.ZipFile(RAW / "heatmaps" / f"heatmaps_{data}.zip") as zf:
            nomes = [n for n in zf.namelist() if n.endswith(".png")]
            for nome in nomes:
                png = zf.read(nome)
                chave = hashlib.sha256(png).hexdigest()
                hashes[chave] = hashes.get(chave, 0) + 1
                try:
                    formatos.add(Image.open(io.BytesIO(png)).size)
                    r = analisar(png)
                except Exception:  # imagem corrompida: contada e descartada
                    falhas += 1
                    continue
                r["user_id"] = Path(nome).stem
                r["data"] = data
                linhas.append(r)
        auditoria[data] = {
            "imagens_no_zip": len(nomes), "linhas_no_dicionario": DIC_LINHAS[data],
            "user_id_repetido": len(nomes) - len({Path(n).stem for n in nomes}),
            "imagens_identicas_extras": sum(c - 1 for c in hashes.values() if c > 1),
            "falhas_de_leitura": falhas, "tamanhos": [list(f) for f in sorted(formatos)],
            "segundos": round(time.time() - t0, 1),
        }
        print(data, auditoria[data])
    df = pd.DataFrame(linhas)
    auditoria["imagens_sem_rota_detectada"] = int((df["rota_px"] == 0).sum())
    return df, auditoria


def cobertura(con: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    """Quem deveria ter imagem (pagante na data e treino ao ar livre nos 90 dias) x quem tem."""
    ass = f"read_csv_auto('{(RAW / 'assinaturas.csv').as_posix()}', header=true, sample_size=-1)"
    ativ = f"read_parquet('{(OUT / 'atividades_limpo.parquet').as_posix()}')"
    out = {}
    for data in DATAS:
        ids = f"(SELECT user_id FROM img WHERE data = '{data}')"
        pagantes = (f"SELECT user_id, plano_atual FROM {ass} WHERE inicio <= DATE '{data}' "
                    f"AND (data_fim IS NULL OR data_fim > DATE '{data}')")
        fora = f"""SELECT DISTINCT user_id FROM {ativ} WHERE grupo = 'ar_livre'
                   AND CAST(inicio AS DATE) BETWEEN DATE '{data}' - 89 AND DATE '{data}'"""
        com_gps = fora + " AND gps_ok"

        def n(sql: str) -> int:
            return int(con.execute(f"SELECT count(*) FROM ({sql})").fetchone()[0])

        pag_sem_cortesia = f"SELECT user_id FROM ({pagantes}) WHERE plano_atual <> 'cortesia'"
        out[data] = {
            "imagens": n(ids[1:-1]),
            "imagens_de_pagante_na_data": n(f"SELECT user_id FROM {ids} WHERE user_id IN ({pag_sem_cortesia})"),
            "imagens_de_cortesia": n(f"SELECT user_id FROM {ids} WHERE user_id IN (SELECT user_id FROM ({pagantes}) WHERE plano_atual = 'cortesia')"),
            "imagens_de_nao_pagante_na_data": n(f"SELECT user_id FROM {ids} WHERE user_id NOT IN (SELECT user_id FROM ({pagantes}))"),
            "imagens_sem_treino_ao_ar_livre_na_janela": n(f"SELECT user_id FROM {ids} WHERE user_id NOT IN ({fora})"),
            "pagantes_com_treino_gps_sem_imagem": n(f"SELECT user_id FROM ({pag_sem_cortesia}) WHERE user_id IN ({com_gps}) AND user_id NOT IN {ids}"),
        }
    return out


def rotulos(con: duckdb.DuckDBPyConnection, data: str) -> pd.DataFrame:
    """Tipo de treino ao ar livre predominante nos 90 dias (>= 80% dos treinos com GPS), senão 'misto'."""
    ativ = f"read_parquet('{(OUT / 'atividades_limpo.parquet').as_posix()}')"
    return con.execute(f"""
      WITH c AS (
        SELECT user_id, tipo, count(*) n FROM {ativ}
        WHERE grupo = 'ar_livre' AND gps_ok AND CAST(inicio AS DATE) BETWEEN DATE '{data}' - 89 AND DATE '{data}'
        GROUP BY 1, 2),
      t AS (SELECT user_id, arg_max(tipo, n) tipo, max(n) * 1.0 / sum(n) frac FROM c GROUP BY 1)
      SELECT user_id, CASE WHEN frac >= 0.8 THEN tipo ELSE 'misto' END AS rotulo FROM t""").fetchdf()


def validar(con: duckdb.DuckDBPyConnection, df: pd.DataFrame) -> tuple[dict[str, Any], RandomForestClassifier]:
    base = {d: df[(df["data"] == d) & (df["rota_px"] > 0)].merge(rotulos(con, d), on="user_id") for d in DATAS}
    treino = base["2026-09-30"]
    out: dict[str, Any] = {"distribuicao_rotulos_30_09": treino["rotulo"].value_counts().to_dict()}
    modelo = RandomForestClassifier(n_estimators=200, min_samples_leaf=3, random_state=42, n_jobs=-1)

    def metricas(y, p, classes) -> dict[str, Any]:
        return {
            "n": int(len(y)),
            "acuracia": round(float(accuracy_score(y, p)), 3),
            "acuracia_balanceada": round(float(balanced_accuracy_score(y, p)), 3),
            "baseline_classe_majoritaria": round(float(pd.Series(y).value_counts(normalize=True).max()), 3),
            "classes": classes,
            "matriz_confusao_linhas_reais": confusion_matrix(y, p, labels=classes).tolist(),
        }

    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    for nome, filtro in (("com_misto", treino["rotulo"].notna()), ("so_tipo_dominante", treino["rotulo"] != "misto")):
        sub = treino[filtro]
        x, y = sub[FEATURES_MODELO].fillna(0), sub["rotulo"]
        pred = cross_val_predict(modelo, x, y, cv=cv)
        out[nome] = metricas(y, pred, sorted(y.unique()))

    # teste fora da amostra: treina em 30/09 e prevê, em 31/07, quem não tem imagem em 30/09
    tr = treino[treino["rotulo"] != "misto"]
    modelo.fit(tr[FEATURES_MODELO].fillna(0), tr["rotulo"])
    jul = base["2026-07-31"]
    jul = jul[(jul["rotulo"] != "misto") & ~jul["user_id"].isin(set(df[df["data"] == "2026-09-30"]["user_id"]))]
    out["fora_da_amostra_31_07"] = metricas(jul["rotulo"], modelo.predict(jul[FEATURES_MODELO].fillna(0)), sorted(tr["rotulo"].unique()))
    imp = sorted(zip(FEATURES_MODELO, modelo.feature_importances_), key=lambda t: -t[1])
    out["importancia_das_variaveis"] = {k: round(float(v), 3) for k, v in imp}
    out["mediana_por_rotulo"] = (
        treino.groupby("rotulo")[["extensao", "borda_frac", "pct_parque", "pct_avenida", "pct_praia", "circularidade_max", "rota_frac"]]
        .median().round(3).to_dict("index"))
    return out, modelo


def juntar(con: duckdb.DuckDBPyConnection, df: pd.DataFrame) -> dict[str, Any]:
    base = con.execute(f"SELECT * FROM read_parquet('{(OUT / 'base_assinantes.parquet').as_posix()}')").fetchdf()
    cols = ["user_id", "ambiente_predominante"] + FEATURES_MODELO + [f"mapa_{n}" for n in NOMES]
    atual = df[df["data"] == "2026-09-30"][cols].rename(columns=lambda c: c if c == "user_id" else f"hm_{c}")
    antes = df[df["data"] == "2026-07-31"][cols].rename(columns=lambda c: c if c == "user_id" else f"hm_jul_{c}")
    j = base.merge(atual, on="user_id", how="left", validate="one_to_one")
    j = j.merge(antes, on="user_id", how="left", validate="one_to_one")
    j["hm_tem_imagem"] = j["hm_rota_frac"].notna()
    j["hm_tinha_imagem_jul"] = j["hm_jul_rota_frac"].notna()
    for c in ("rota_frac", "extensao", "pct_parque"):
        j[f"hm_delta_{c}"] = j[f"hm_{c}"] - j[f"hm_jul_{c}"]
    j.to_parquet(OUT / "base_assinantes_heatmaps.parquet", index=False)
    com = j[j["hm_tem_imagem"]]
    return {
        "linhas_antes": len(base), "linhas_depois": len(j), "colunas": j.shape[1],
        "com_imagem_30_09": int(j["hm_tem_imagem"].sum()),
        "sem_imagem_30_09": int((~j["hm_tem_imagem"]).sum()),
        "imagem_nas_duas_datas": int((j["hm_tem_imagem"] & j["hm_tinha_imagem_jul"]).sum()),
        "tinha_em_jul_e_nao_tem_em_set": int((~j["hm_tem_imagem"] & j["hm_tinha_imagem_jul"]).sum()),
        "ambiente_predominante_30_09": com["hm_ambiente_predominante"].value_counts().to_dict(),
        "media_pct_sob_a_rota_30_09": {n: round(float(com[f"hm_pct_{n}"].mean()), 3) for n in NOMES},
        "pct_assinantes_com_algum_trecho_30_09": {n: round(float((com[f"hm_pct_{n}"] > 0.05).mean()), 3) for n in NOMES},
    }


def main() -> int:
    OUT.mkdir(exist_ok=True)
    REL.mkdir(exist_ok=True)
    df, auditoria = extrair()
    df.to_parquet(OUT / "heatmaps_features.parquet", index=False)
    con = duckdb.connect()
    con.register("img", df[["user_id", "data"]])
    rep: dict[str, Any] = {"corte": "2026-09-30", "auditoria": auditoria, "cobertura": cobertura(con)}
    rep["validacao_tipo_de_treino"], _ = validar(con, df)
    rep["base_unica"] = juntar(con, df)
    rep["decisoes"] = [
        {"decisao": "marcar", "alvo": "assinantes sem imagem", "motivo": "sem treino ao ar livre na janela (regra do dicionário)",
         "criterio": "hm_tem_imagem = false; variáveis hm_* ficam vazias, não zero",
         "linhas_afetadas": rep["base_unica"]["sem_imagem_30_09"]},
        {"decisao": "inferir", "alvo": "terreno sob a rota", "motivo": "a rota cobre o mapa de fundo",
         "criterio": "usa a classe do pixel de fundo mais próximo", "linhas_afetadas": len(df)},
        {"decisao": "agrupar", "alvo": "ambiente_predominante", "motivo": "variável legível para personas",
         "criterio": "parque, orla (água + praia), avenida ou rua com pelo menos 50% da rota; senão 'misto'",
         "linhas_afetadas": len(df)},
    ]
    rep["decisoes"] += [
        {"decisao": "remover", "alvo": "arquivos PNG ilegíveis", "motivo": "falha de leitura; sem eles, 31/07 tem as 12.426 imagens do dicionário",
         "criterio": "exceção ao abrir ou analisar a imagem",
         "linhas_afetadas": sum(auditoria[d]["falhas_de_leitura"] for d in DATAS)},
        {"decisao": "marcar", "alvo": "imagens sem rota", "motivo": "mapa sem nenhum traço quente",
         "criterio": "rota_px = 0; ambiente_predominante e pct_* ficam vazios",
         "linhas_afetadas": auditoria["imagens_sem_rota_detectada"]},
    ]
    rep["ressalvas"] = [
        "A imagem não informa o tipo de treino; use atividades.parquet como fonte do tipo.",
        "Há rotas desenhadas sobre a água; 'orla' soma água e praia (pct_agua e pct_praia ficam separados).",
        "Parte das imagens não tem treino ao ar livre correspondente nos 90 dias em atividades.parquet (ver cobertura); causa não identificada.",
        "Terreno sob a rota é inferido pelo pixel de fundo vizinho; não há gabarito, só conferência visual em amostra.",
    ]
    rep["custo"] = {"metodo_pixels_brl": 0.0, "observacao": "processamento local; nenhuma API chamada"}
    (REL / "heatmaps.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2, default=int) + "\n", encoding="utf-8")
    for k in ("cobertura", "validacao_tipo_de_treino", "base_unica"):
        print(f"\n## {k}")
        print(json.dumps(rep[k], ensure_ascii=False, default=int))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
