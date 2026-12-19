"""Causa de saída por segmento: o que as pessoas escreveram, um teste no cadastro e o tamanho do experimento.

Tudo até o corte de 30/09/2026, sem API: os textos são classificados por palavras-chave.
Grava só números agregados em saidas/causas_segmento.json.
"""
import json
import re
import unicodedata
from pathlib import Path

import pandas as pd
from scipy.stats import norm

RAIZ = Path(__file__).resolve().parents[1]
CORTE = pd.Timestamp("2026-10-01")
# Retratos com desfecho de 60 dias completo e sem a campanha de agosto no meio.
RETRATOS = ["2026-03-31", "2026-04-30", "2026-05-31"]
EVENTO = (r"prova|casamento|viagem|formatura|mochil|festa|aniversario|apresentacao|convencao|evento|"
          r"maratona|corrida de|\b[0-9]+ ?km|reveillon|verao|ferias|[0-9]+ anos")
# A ordem importa: a primeira categoria que casar fica.
CATEGORIAS = [
    ("problema com o produto", r"bug|gps|cobranca|suporte|trava|nao funciona|nao sincroniza"),
    ("objetivo com data cumprido", EVENTO + r"|objetivo cumprido|era so ate"),
    ("mesmice", r"enjoei|rotina chata|mesmo treino|mesma coisa|chato"),
    ("mudança de vida ou lesão", r"trabalho|filho|mudei|fora|sem tempo|mudanca|lesao|medic|joelho|machuq|lombar|fascite"),
    ("preço", r"caro|preco|dinheiro|apert|grana|orcamento|reajuste|aumento"),
    ("desânimo ou pausa", r"vontade|dar um tempo|nao estou usando|viro u"),
]


def normalizar(texto):
    sem = unicodedata.normalize("NFKD", str(texto).lower())
    return "".join(c for c in sem if not unicodedata.combining(c))


def categoria(comentario):
    if pd.isna(comentario) or not str(comentario).strip():
        return "sem comentário"
    t = normalizar(comentario)
    return next((nome for nome, padrao in CATEGORIAS if re.search(padrao, t)), "outro texto")


def amostra_por_braco(p, reducao, alfa=0.05, poder=0.8):
    """Pessoas por braço para detectar a redução (em proporção) numa comparação de duas taxas."""
    q = p - reducao
    z = norm.ppf(1 - alfa / 2) + norm.ppf(poder)
    return int(z ** 2 * (p * (1 - p) + q * (1 - q)) / reducao ** 2) + 1


def diferenca(base):
    """Churn de quem citou um evento menos o dos demais, em p.p., com uma linha (a primeira) por pessoa."""
    u = base.sort_values("data").drop_duplicates("user_id")
    a, b = u[u.evento].churn_60d, u[~u.evento].churn_60d
    d = a.mean() - b.mean()
    e = (a.mean() * (1 - a.mean()) / len(a) + b.mean() * (1 - b.mean()) / len(b)) ** 0.5
    return {"com_evento": len(a), "sem_evento": len(b), "com_pct": round(100 * float(a.mean()), 1),
            "sem_pct": round(100 * float(b.mean()), 1), "diferenca_pp": round(100 * float(d), 1),
            "ic95_pp": [round(100 * float(d - 1.96 * e), 1), round(100 * float(d + 1.96 * e), 1)]}


def sem_fuso(coluna):
    return pd.to_datetime(coluna, format="mixed", utc=True).dt.tz_localize(None)


def main():
    r = pd.read_parquet(RAIZ / "dados/processados/retratos_churn.parquet")
    r["data"] = pd.to_datetime(r.retrato.astype(str))

    s = pd.read_csv(RAIZ / "dados/brutos/pesquisa_saida.csv")
    s["quando"] = sem_fuso(s.respondido_em)
    s = s[s.quando < CORTE]
    j = s.merge(r[["user_id", "data", "segmento"]], on="user_id").query("data < quando")
    j = j.sort_values("data").groupby("resposta_id").tail(1).copy()
    j["categoria"] = j.comentario.map(categoria)
    print(f"pesquisa de saída {len(s)} · com segmento anterior à resposta {len(j)}")

    o = pd.read_csv(RAIZ / "dados/brutos/onboarding.csv")
    o["quando"] = sem_fuso(o.respondido_em)
    o = o[o.quando < CORTE].sort_values("quando").groupby("user_id").tail(1)
    o["evento"] = o.objetivo_texto.fillna("").map(lambda t: bool(re.search(EVENTO, normalizar(t))))

    base = r[r.retrato.astype(str).isin(RETRATOS) & (r.renov_desligada == 0) & (r.vence_na_janela == 1)]
    n0 = len(base)
    base = base.merge(o[["user_id", "evento", "quando"]], on="user_id", how="left")
    base = base[base.quando.isna() | (base.quando <= base.data)]
    base["evento"] = base.evento.eq(True)
    print(f"retratos de março a maio, grupo que renova: {n0} → {len(base)} (cadastro anterior ao retrato)")

    f = pd.read_parquet(RAIZ / "saidas/fila_retencao_20260930.parquet")
    atual = r[(r.retrato.astype(str) == "2026-09-30") & r.user_id.isin(f.user_id)].segmento.value_counts()

    saida = {}
    for seg, g in base.groupby("segmento"):
        com = j[(j.segmento == seg) & (j.categoria != "sem comentário")]
        saiu, ficou = g[g.churn_60d == 1], g[g.churn_60d == 0]
        taxa = float(g.churn_60d.mean())
        saida[seg] = {
            "pessoas_retrato": len(g), "churn_pct": round(taxa * 100, 1),
            "comentarios": len(com),
            "categorias_pct": (com.categoria.value_counts(normalize=True) * 100).round().to_dict(),
            "preco_marcado_pct": round(100 * float((j[j.segmento == seg].motivo_principal == "preco").mean())),
            "evento_no_cadastro_pct": round(100 * float(g.evento.mean()), 1),
            "teste_evento": diferenca(g),
            "dias_sem_treino": [round(float(saiu.dias_desde_ult_treino.mean()), 1),
                                round(float(ficou.dias_desde_ult_treino.mean()), 1)],
            "meses_de_casa": [round(float(saiu.tempo_casa_meses.mean()), 1),
                              round(float(ficou.tempo_casa_meses.mean()), 1)],
            "na_fila_setembro": int(atual.get(seg, 0)),
            "por_braco_para_3pp": amostra_por_braco(taxa, 0.03),
        }
    for nome, g in (("todos", base), ("menos de 6 meses", base[base.tempo_casa_meses < 6]),
                    ("6 meses ou mais", base[base.tempo_casa_meses >= 6])):
        saida.setdefault("evento_geral", {})[nome] = diferenca(g)
    (RAIZ / "saidas/causas_segmento.json").write_text(json.dumps(saida, ensure_ascii=False, indent=2) + "\n",
                                                      encoding="utf-8")
    print(json.dumps(saida, ensure_ascii=False, indent=1))
    print("categorias no total", j.categoria.value_counts().to_dict())
    print("outro texto:", j[j.categoria == "outro texto"].comentario.value_counts().head(15).to_dict())


if __name__ == "__main__":
    main()
