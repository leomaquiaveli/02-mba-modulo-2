"""Jev (TypeSafe) sobre mapas de calor: teste com uma imagem e amostra estratificada.

Uso:
    .venv/Scripts/python src/07_jev.py                     # simulação, não envia nada
    .venv/Scripts/python src/07_jev.py --enviar            # envia 1 imagem de teste
    .venv/Scripts/python src/07_jev.py --amostra --enviar  # amostra de 300 imagens de 30/09 e relatório

A chave é lida de JEV_API_KEY no .env, vai só no cabeçalho Authorization e nunca é impressa.
Para a API vai apenas a imagem (sem user_id nem nome de arquivo).
As respostas ficam em dados_tratados/jev_respostas.jsonl (local); uma nova execução não reenvia
o que já foi respondido. O relatório relatorios/jev.json tem só agregados.
Documentação: https://docs.typesafe.ai/api e https://docs.typesafe.ai/images.md
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd
from PIL import Image
from sklearn.ensemble import RandomForestClassifier

ROOT = Path(__file__).resolve().parent.parent
ZIP = ROOT / "documentos" / "exhibits-m2" / "heatmaps" / "heatmaps_2026-09-30.zip"
OUT = ROOT / "dados_tratados"
FEATURES = OUT / "heatmaps_features.parquet"
RESPOSTAS = OUT / "jev_respostas.jsonl"
RELATORIO = ROOT / "relatorios" / "jev.json"
URL = "https://api.typesafe.ai/v1/systemone"
MODELO = "jev-1.14.0"
USD_POR_MTOK = 0.042  # entrada; a documentação diz que a saída não é cobrada
TETO_USD = 0.10
TAMANHO = 300
ESCALA = 3  # 192 -> 576 px; a API exige de 280 a 1568 px por lado
FEATURES_MODELO = [
    "rota_frac", "pct_rua", "pct_parque", "pct_agua", "pct_avenida", "pct_praia", "pct_intenso", "extensao",
    "area_caixa", "densidade_caixa", "linearidade", "componentes", "maior_componente", "voltas",
    "maior_volta_area", "circularidade_max", "borda_frac", "espessura",
]

LEGENDA = (
    "The image {mapa} is a stylized map. Background: light gray with white lines = streets; green = park; "
    "blue = water; sand strip = beach; pale yellow stripes = avenues. The orange/bright yellow lines are the "
    "route of outdoor workouts over 90 days."
)
PERGUNTAS = {
    "ambiente": {
        "type": "choice",
        "instructions": LEGENDA + " Where does most of the route (orange lines) run?",
        "criteria": {
            "rua": "at least half of the route is on streets",
            "parque": "at least half of the route is inside green park areas",
            "orla": "at least half of the route is on the beach strip or water",
            "avenida": "at least half of the route is along pale yellow avenues",
            "misto": "no single environment holds half of the route",
            "sem_rota": "there is no orange route in the image",
        },
    },
    "atividade": {
        "type": "choice",
        "instructions": LEGENDA + " Judging only by the shape of the route, which outdoor activity most likely produced it?",
        "criteria": {"corrida": "running", "caminhada": "walking", "pedal": "cycling"},
    },
}


class SemRedirecionamento(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):  # não repassa a chave para outro endereço
        return None


def ler_chave() -> str:
    for linha in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
        nome, sep, valor = linha.partition("=")
        if sep and nome.strip() == "JEV_API_KEY":
            return valor.strip().strip("\"'")
    return ""


def montar_pedido(png: bytes) -> bytes:
    img = Image.open(io.BytesIO(png)).convert("RGB")
    img = img.resize((img.width * ESCALA, img.height * ESCALA), Image.NEAREST)  # mantém as cores exatas
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return json.dumps({
        "model": MODELO,
        "state": {"mapa": "mapa"},
        "assets": {"mapa": {"type": "image", "format": "png", "data_base64": base64.b64encode(buf.getvalue()).decode()}},
        "questions": {k: {**v, "instructions": v["instructions"].format(mapa="mapa")} for k, v in PERGUNTAS.items()},
    }).encode()


def chamar(corpo: bytes, chave: str) -> dict[str, Any]:
    """Envia um pedido; repete em limite de taxa ou erro do servidor, para nos demais erros."""
    req = urllib.request.Request(URL, data=corpo, method="POST", headers={
        "Authorization": f"Bearer {chave}",
        "Content-Type": "application/json",
        "TypeSafe-Danger-Zone-Images": "true",
        "User-Agent": "vitaliza-mba/0.1",
    })
    abridor = urllib.request.build_opener(SemRedirecionamento)
    for tentativa in range(5):
        try:
            with abridor.open(req, timeout=60) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            if (e.code == 429 or e.code >= 500) and tentativa < 4:
                time.sleep(2 ** (tentativa + 1))
                continue
            raise SystemExit(f"HTTP {e.code}: {e.read().decode(errors='replace').replace(chave, '***')[:600]}")
        except (urllib.error.URLError, TimeoutError) as e:
            if tentativa < 4:
                time.sleep(2 ** (tentativa + 1))
                continue
            raise SystemExit(f"Falha de conexão: {e}")
    raise SystemExit("Sem resposta da API.")


def custo(tokens: int) -> float:
    return tokens * USD_POR_MTOK / 1e6


def sortear() -> tuple[pd.DataFrame, dict[str, int]]:
    """Amostra fixa (ordem por md5) de 30/09: todos os estratos raros e o resto dividido entre os principais."""
    df = duckdb.connect().execute(f"""
      SELECT *, coalesce(ambiente_predominante, 'sem_rota') AS estrato
      FROM read_parquet('{FEATURES.as_posix()}') WHERE data = '2026-09-30' ORDER BY md5(user_id)""").fetchdf()
    populacao = df["estrato"].value_counts().to_dict()
    raros = [e for e in ("sem_rota", "avenida") if e in populacao]
    cotas = {e: min(populacao[e], 20) for e in raros}
    principais = [e for e in ("orla", "misto", "parque", "rua") if e in populacao]
    resto = TAMANHO - sum(cotas.values())
    for i, e in enumerate(principais):
        cotas[e] = min(populacao[e], resto // (len(principais) - i))
        resto -= cotas[e]
    amostra = pd.concat([df[df["estrato"] == e].head(n) for e, n in cotas.items()])
    return amostra, {k: int(v) for k, v in populacao.items()}


def coletar(amostra: pd.DataFrame, chave: str) -> pd.DataFrame:
    feitas: dict[str, dict] = {}
    if RESPOSTAS.exists():
        for linha in RESPOSTAS.read_text(encoding="utf-8").splitlines():
            r = json.loads(linha)
            feitas[r["user_id"]] = r
    gasto = sum(custo(r["input_tokens"]) for r in feitas.values())
    with zipfile.ZipFile(ZIP) as zf, RESPOSTAS.open("a", encoding="utf-8") as saida:
        for i, user_id in enumerate(amostra["user_id"], start=1):
            if user_id in feitas:
                continue
            if gasto >= TETO_USD:
                print(f"Teto de US$ {TETO_USD} atingido; parei em {i - 1} imagens.")
                break
            resp = chamar(montar_pedido(zf.read(f"2026-09-30/{user_id}.png")), chave)
            uso = resp.get("usage", {})
            r = {"user_id": user_id, "modelo": resp.get("model"), "input_tokens": uso.get("input_tokens", 0)}
            for q in PERGUNTAS:
                a = resp["answers"][q]
                r[f"jev_{q}"], r[f"jev_{q}_confianca"] = a["choice"], a.get("confidence")
            saida.write(json.dumps(r) + "\n")
            saida.flush()
            feitas[user_id] = r
            gasto += custo(r["input_tokens"])
            if i % 50 == 0:
                print(f"{i}/{len(amostra)} gasto_estimado_usd={gasto:.4f}", flush=True)
    return amostra.merge(pd.DataFrame(feitas.values()), on="user_id", validate="one_to_one")


def relatorio(res: pd.DataFrame, amostra: pd.DataFrame, populacao: dict[str, int]) -> dict[str, Any]:
    total = sum(populacao.values())

    def ponderado(acerto: pd.Series, estratos: pd.Series) -> float:
        """Média por estrato, com o peso do estrato na população (a amostra não é proporcional)."""
        medias = acerto.astype(float).groupby(estratos).mean()
        pesos = pd.Series({e: populacao[e] / total for e in medias.index})
        return round(float((medias * pesos).sum() / pesos.sum()), 3)

    rep: dict[str, Any] = {
        "modelo": MODELO, "data_imagens": "2026-09-30", "ampliacao": ESCALA,
        "amostra": {"planejada": len(amostra), "respondida": len(res),
                    "por_estrato": res["estrato"].value_counts().to_dict(), "populacao_por_estrato": populacao},
    }
    tokens = int(res["input_tokens"].sum())
    rep["custo"] = {
        "tokens_de_entrada": tokens, "usd_estimado": round(custo(tokens), 4),
        "usd_por_imagem": round(custo(tokens) / len(res), 6),
        "usd_estimado_todas_as_imagens_30_09": round(custo(tokens) / len(res) * total, 2),
        "base": f"US$ {USD_POR_MTOK} por milhão de tokens de entrada (documentação), não é fatura",
    }

    igual = res["jev_ambiente"] == res["estrato"]
    rep["ambiente_jev_x_pixels"] = {
        "aviso": "concordância entre dois métodos; não há gabarito",
        "concordancia_na_amostra": round(float(igual.mean()), 3),
        "concordancia_ponderada_pela_populacao": ponderado(igual, res["estrato"]),
        "por_estrato_dos_pixels": igual.groupby(res["estrato"]).mean().round(3).to_dict(),
        "cruzamento_pixels_linha_jev_coluna": pd.crosstab(res["estrato"], res["jev_ambiente"]).to_dict("index"),
    }

    # tipo de treino: gabarito = tipo ao ar livre com >= 80% dos treinos com GPS nos 90 dias
    con = duckdb.connect()
    rot = con.execute(f"""
      WITH c AS (SELECT user_id, tipo, count(*) n FROM read_parquet('{(OUT / 'atividades_limpo.parquet').as_posix()}')
        WHERE grupo = 'ar_livre' AND gps_ok AND CAST(inicio AS DATE) BETWEEN DATE '2026-09-30' - 89 AND DATE '2026-09-30'
        GROUP BY 1, 2),
      t AS (SELECT user_id, arg_max(tipo, n) tipo, max(n) * 1.0 / sum(n) frac FROM c GROUP BY 1)
      SELECT user_id, tipo AS rotulo FROM t WHERE frac >= 0.8""").fetchdf()
    todas = con.execute(
        f"SELECT * FROM read_parquet('{FEATURES.as_posix()}') WHERE data = '2026-09-30' AND rota_px > 0").fetchdf()
    treino = todas[~todas["user_id"].isin(set(amostra["user_id"]))].merge(rot, on="user_id")
    modelo = RandomForestClassifier(n_estimators=200, min_samples_leaf=3, random_state=42, n_jobs=-1)
    modelo.fit(treino[FEATURES_MODELO].fillna(0), treino["rotulo"])

    av = res[res["rota_px"] > 0].merge(rot, on="user_id")
    jev = av["jev_atividade"] == av["rotulo"]
    floresta = pd.Series(modelo.predict(av[FEATURES_MODELO].fillna(0)) == av["rotulo"].to_numpy(), index=av.index)
    comum = treino["rotulo"].mode()[0]
    chute = av["rotulo"] == comum
    rep["atividade_x_registro"] = {
        "n_com_gabarito": int(len(av)),
        "acerto": {nome: {"na_amostra": round(float(s.mean()), 3), "ponderado": ponderado(s, av["estrato"])}
                   for nome, s in (("jev", jev), ("floresta_sobre_pixels", floresta), (f"chutar_{comum}", chute))},
        "recall_jev_por_tipo": jev.groupby(av["rotulo"]).mean().round(3).to_dict(),
        "respostas_jev": av["jev_atividade"].value_counts().to_dict(),
        "cruzamento_real_linha_jev_coluna": pd.crosstab(av["rotulo"], av["jev_atividade"]).to_dict("index"),
        "confianca_mediana_jev": round(float(av["jev_atividade_confianca"].median()), 3),
    }
    rep["ressalvas"] = [
        "Suporte a imagem do Jev é declarado como não pronto para produção.",
        "Ambiente não tem gabarito humano; a concordância não diz qual método acerta.",
        "Os rótulos dos pixels usam inferência do terreno sob a rota.",
        "Amostra estratificada de uma única data; a ponderação corrige a proporção dos ambientes, não a incerteza.",
    ]
    return rep


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--enviar", action="store_true")
    ap.add_argument("--amostra", action="store_true")
    args = ap.parse_args()
    chave = ler_chave()
    print("JEV_API_KEY:", "preenchida" if chave else "vazia")

    amostra, populacao = sortear()
    if not args.amostra:
        amostra = amostra[amostra["estrato"] == "parque"].head(1)
    print(f"modelo={MODELO} imagens={len(amostra)} estratos={amostra['estrato'].value_counts().to_dict()}")
    if not args.enviar:
        print("Simulação: nada foi enviado.")
        return 0
    if not chave:
        return 1

    if not args.amostra:
        with zipfile.ZipFile(ZIP) as zf:
            resp = chamar(montar_pedido(zf.read(f"2026-09-30/{amostra['user_id'].iloc[0]}.png")), chave)
        print(json.dumps(resp.get("answers"), ensure_ascii=False, indent=2), resp.get("usage"))
        return 0

    res = coletar(amostra, chave)
    res.to_parquet(OUT / "jev_amostra.parquet", index=False)
    rep = relatorio(res, amostra, populacao)
    RELATORIO.write_text(json.dumps(rep, ensure_ascii=False, indent=2, default=int) + "\n", encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("amostra", "custo", "ambiente_jev_x_pixels", "atividade_x_registro")},
                     ensure_ascii=False, default=int))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
