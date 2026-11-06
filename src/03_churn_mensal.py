"""Base ativa no corte e churn mensal da Vitaliza (objetivo 1 do case).

Uso:
    .venv/Scripts/python src/03_churn_mensal.py
    .venv/Scripts/python src/03_churn_mensal.py --json relatorios/churn_mensal.json

Regras (conferidas contra o enunciado; ver relatorios/churn_mensal.json):
- Unidade: assinatura (1 por user_id nesta base). Cortesia (plano 'cortesia', canal
  'interno') não paga e fica fora da base pagante.
- Datas de início e fim vêm de assinaturas.csv. Para as 17.830 assinaturas com fim,
  data_fim coincide com a data (horário de Brasília) do evento 'assinatura_expirada' em
  eventos_assinatura.csv; a conferência é refeita a cada execução.
- Ativa em D: inicio <= D e (data_fim vazio ou data_fim > D).
- Churn do mês M = perdas em M entre quem estava ativo no fim do mês anterior,
  dividido pelos ativos no início do mês (fim do mês anterior).
- Horários das lojas (terminados em "Z") são UTC e convertidos para Brasília; os do site
  já estão em Brasília.

Só agregados são impressos ou gravados. Nenhum identificador individual sai do script.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "documentos" / "exhibits-m2"
CUTOFF = "2026-09-30"


def connect() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    path_a = str(DATA_DIR / "assinaturas.csv").replace("'", "''")
    path_e = str(DATA_DIR / "eventos_assinatura.csv").replace("'", "''")
    con.execute(
        f"CREATE VIEW a AS SELECT * FROM read_csv_auto('{path_a}', header=true, sample_size=-1)"
    )
    con.execute(
        f"""
        CREATE VIEW e AS
        SELECT user_id, evento, canal_cobranca,
          CASE WHEN data_hora LIKE '%Z'
               THEN CAST(timezone('America/Sao_Paulo',
                    CAST(replace(replace(data_hora, 'T', ' '), 'Z', '') AS TIMESTAMP)
                    AT TIME ZONE 'UTC') AS TIMESTAMP)
               ELSE CAST(data_hora AS TIMESTAMP) END AS ts_brt,
          data_hora LIKE '%Z' AS veio_utc
        FROM read_csv_auto('{path_e}', header=true, sample_size=-1, all_varchar=true)
        """
    )
    # Base pagante: tira cortesia (decisão registrada em decisoes_limpeza).
    con.execute("CREATE VIEW p AS SELECT * FROM a WHERE plano_atual <> 'cortesia'")
    return con


def df(con: duckdb.DuckDBPyConnection, sql: str) -> list[dict[str, Any]]:
    cur = con.execute(sql)
    names = [c[0] for c in cur.description]
    return [dict(zip(names, r, strict=True)) for r in cur.fetchall()]


def one(con: duckdb.DuckDBPyConnection, sql: str) -> Any:
    return con.execute(sql).fetchone()[0]


def churn_sql(group: str | None) -> str:
    """Churn mensal, opcionalmente aberto por uma coluna de p."""
    g_sel = f"{group} AS grupo," if group else ""
    g_by = ", grupo" if group else ""
    return f"""
    WITH meses AS (
      SELECT CAST(m AS DATE) AS ini, CAST(m + INTERVAL 1 MONTH AS DATE) AS prox
      FROM generate_series(DATE '2025-01-01', DATE '2026-09-01', INTERVAL 1 MONTH) t(m)
    )
    SELECT strftime(ini, '%Y-%m') AS mes, {g_sel}
      count(*) FILTER (WHERE p.inicio < ini AND (p.data_fim IS NULL OR p.data_fim >= ini)) AS ativos_inicio,
      count(*) FILTER (WHERE p.inicio < ini AND p.data_fim >= ini AND p.data_fim < prox) AS perdas
    FROM meses CROSS JOIN p
    GROUP BY mes{g_by}
    ORDER BY mes{g_by}
    """


def audit(con: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    out: dict[str, Any] = {"corte": CUTOFF}

    # Contagens antes/depois de cada filtro.
    out["linhas"] = {
        "assinaturas_total": one(con, "SELECT count(*) FROM a"),
        "cortesia_removida": one(con, "SELECT count(*) FROM a WHERE plano_atual = 'cortesia'"),
        "assinaturas_pagantes": one(con, "SELECT count(*) FROM p"),
        "eventos_total": one(con, "SELECT count(*) FROM e"),
        "eventos_utc_convertidos": one(con, "SELECT count(*) FROM e WHERE veio_utc"),
        "eventos_horario_brasilia": one(con, "SELECT count(*) FROM e WHERE NOT veio_utc"),
        "eventos_apos_corte_em_brasilia": one(
            con, f"SELECT count(*) FROM e WHERE ts_brt >= TIMESTAMP '{CUTOFF} 23:59:59.999' + INTERVAL 1 SECOND"
        ),
    }

    # Conferência data_fim x evento de expiração.
    out["conferencia_eventos"] = {
        "fins_em_assinaturas": one(con, "SELECT count(*) FROM a WHERE data_fim IS NOT NULL"),
        "expiracoes_em_eventos": one(con, "SELECT count(*) FROM e WHERE evento = 'assinatura_expirada'"),
        "data_fim_diferente_do_evento": one(
            con,
            """
            SELECT count(*) FROM a JOIN
              (SELECT user_id, min(CAST(ts_brt AS DATE)) AS d FROM e
               WHERE evento = 'assinatura_expirada' GROUP BY 1) x USING (user_id)
            WHERE a.data_fim <> x.d
            """,
        ),
        "fim_sem_evento": one(
            con,
            """
            SELECT count(*) FROM a WHERE data_fim IS NOT NULL
              AND user_id NOT IN (SELECT user_id FROM e WHERE evento = 'assinatura_expirada')
            """,
        ),
        "inicio_em_assinaturas_antes_de_2024_07": one(
            con, "SELECT count(*) FROM p WHERE inicio < DATE '2024-07-01'"
        ),
    }

    out["base_ativa"] = {
        "ativos_2026_08_31": one(
            con,
            "SELECT count(*) FROM p WHERE inicio <= DATE '2026-08-31' AND (data_fim IS NULL OR data_fim > DATE '2026-08-31')",
        ),
        "ativos_corte_2026_09_30": one(
            con,
            f"SELECT count(*) FROM p WHERE inicio <= DATE '{CUTOFF}' AND (data_fim IS NULL OR data_fim > DATE '{CUTOFF}')",
        ),
        "referencia_enunciado": {"2026_08_31": 14319, "2026_09_30": 14753},
    }

    out["decisoes_limpeza"] = [
        {
            "decisao": "remover da base pagante",
            "alvo": "assinaturas com plano_atual='cortesia' (canal_cobranca='interno')",
            "motivo": "não pagam, não aparecem no dicionário (só mensal/anual) e não têm evento de início; "
            "sem removê-las a base no corte seria 14.813 e não os 14.753 do enunciado",
            "criterio": "plano_atual = 'cortesia'",
            "linhas_afetadas": out["linhas"]["cortesia_removida"],
        },
        {
            "decisao": "corrigir fuso",
            "alvo": "eventos_assinatura.data_hora terminados em 'Z'",
            "motivo": "lojas gravam em UTC, site em horário de Brasília; sem converter, o dia do evento muda",
            "criterio": "data_hora LIKE '%Z' -> converter de UTC para America/Sao_Paulo",
            "linhas_afetadas": out["linhas"]["eventos_utc_convertidos"],
        },
        {
            "decisao": "manter (não remover)",
            "alvo": "eventos com horário UTC posterior a 30/09/2026 00:00",
            "motivo": "em Brasília todos caem até 30/09/2026 22:59, ou seja, antes do corte",
            "criterio": "ts_brt >= 2026-10-01",
            "linhas_afetadas": out["linhas"]["eventos_apos_corte_em_brasilia"],
        },
        {
            "decisao": "manter (não remover)",
            "alvo": "assinaturas com status 'reembolsada'",
            "motivo": "status não descrito no dicionário; têm data_fim e contam como perda, "
            "o que reproduz as 3.362 perdas jun-set/2026 do dicionário",
            "criterio": "status_atual = 'reembolsada'",
            "linhas_afetadas": one(con, "SELECT count(*) FROM p WHERE status_atual = 'reembolsada'"),
        },
    ]
    out["churn_mensal"] = df(con, churn_sql(None))
    out["churn_por_plano"] = df(con, churn_sql("plano_atual"))
    out["churn_por_canal"] = df(con, churn_sql("canal_cobranca"))

    # Fins de assinatura jun-set/2026 (o dicionário cita 3.389: 2.271 loja e 1.118 site).
    out["fins_jun_set_2026"] = df(
        con,
        """
        SELECT CASE WHEN canal_cobranca IN ('app_store', 'google_play') THEN 'loja' ELSE 'site' END AS origem,
               count(*) AS fins
        FROM p WHERE data_fim >= DATE '2026-06-01' AND data_fim <= DATE '2026-09-30'
        GROUP BY 1 ORDER BY 1
        """,
    )
    out["fins_jun_set_2026_por_motivo"] = df(
        con,
        """
        SELECT motivo_fim, count(*) AS fins FROM p
        WHERE data_fim >= DATE '2026-06-01' AND data_fim <= DATE '2026-09-30'
        GROUP BY 1 ORDER BY 2 DESC
        """,
    )
    return out


def resumo(rows: list[dict[str, Any]]) -> dict[str, float]:
    def media(prefix: str) -> float:
        sel = [r for r in rows if r["mes"].startswith(prefix)]
        return sum(r["perdas"] / r["ativos_inicio"] for r in sel) / len(sel)

    return {"media_simples_2025": media("2025"), "media_simples_2026_jan_set": media("2026")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()

    con = connect()
    rep = audit(con)
    rep["resumo_churn"] = resumo(rep["churn_mensal"])

    print("LINHAS (antes/depois dos filtros)")
    for k, v in rep["linhas"].items():
        print(f"  {k}: {v:,}")
    print("\nCONFERÊNCIA assinaturas x eventos")
    for k, v in rep["conferencia_eventos"].items():
        print(f"  {k}: {v:,}")
    print("\nBASE ATIVA")
    for k, v in rep["base_ativa"].items():
        print(f"  {k}: {v}")
    print("\nCHURN MENSAL (perdas / ativos no início)")
    for r in rep["churn_mensal"]:
        print(f"  {r['mes']}  {r['perdas']:>5,} / {r['ativos_inicio']:>6,} = {r['perdas']/r['ativos_inicio']:.1%}")
    print("\nMédias simples dos meses:", {k: f"{v:.2%}" for k, v in rep["resumo_churn"].items()})
    print("\nFINS jun-set/2026:", rep["fins_jun_set_2026"], rep["fins_jun_set_2026_por_motivo"])

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(rep, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
        print(f"\nJSON salvo em: {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
