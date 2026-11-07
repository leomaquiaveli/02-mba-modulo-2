"""Base única de assinantes ativos em 30/09/2026 (uma linha por assinante), pronta para segmentação.

Uso:
    .venv/Scripts/python src/04_limpeza.py        # antes, gera dados_tratados/*_limpo.parquet
    .venv/Scripts/python src/05_base_unica.py

Saídas:
    dados_tratados/base_assinantes.parquet   (local, fora do Git)
    relatorios/base_unica.json               (só agregados; vai ao Git)

População: assinaturas pagantes (sem cortesia) com inicio <= 30/09/2026 e sem data_fim ou
data_fim > 30/09/2026, o que reproduz os 14.753 do enunciado.
Janela de comportamento: últimos 90 dias até o corte (03/07 a 30/09/2026), exceto onde a coluna diz outro período.
Nada posterior a 30/09/2026 entra. Não entram: status/data_fim/motivo_fim (saída), pesquisa_saida,
campanha de agosto, e-mail e textos livres. A base tem identificador de conta e deve ficar fora do Git.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import duckdb

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "documentos" / "exhibits-m2"
OUT = ROOT / "dados_tratados"
REL = ROOT / "relatorios"
CORTE = "2026-09-30"
JANELA_INI = "2026-07-03"  # 90 dias: 03/07 a 30/09 inclusive

PASSOS: list[dict[str, Any]] = []


def sp(p: Path) -> str:
    return str(p).replace("'", "''")


def csv(nome: str) -> str:
    return f"read_csv_auto('{sp(RAW / nome)}', header=true, sample_size=-1, all_varchar=true)"


def pq(nome: str) -> str:
    return f"read_parquet('{sp(OUT / nome)}')"


def one(con: duckdb.DuckDBPyConnection, sql: str) -> Any:
    return con.execute(sql).fetchone()[0]


def passo(con: duckdb.DuckDBPyConnection, nome: str, tabela: str, detalhe: str) -> None:
    linhas = one(con, f"SELECT count(*) FROM {tabela}")
    usuarios = one(con, f"SELECT count(DISTINCT user_id) FROM {tabela}")
    PASSOS.append({"passo": nome, "detalhe": detalhe, "linhas": linhas, "usuarios_distintos": usuarios})
    print(f"{nome:<34} linhas={linhas:>10,} usuarios={usuarios:>8,}  {detalhe}")


def ts_brt(col: str) -> str:
    """Horário das lojas termina em Z (UTC); o do site já está em Brasília."""
    return (
        f"CASE WHEN {col} LIKE '%Z' THEN CAST(timezone('America/Sao_Paulo', "
        f"CAST(replace(replace({col}, 'T', ' '), 'Z', '') AS TIMESTAMP) AT TIME ZONE 'UTC') AS TIMESTAMP) "
        f"ELSE CAST({col} AS TIMESTAMP) END"
    )


def construir(con: duckdb.DuckDBPyConnection) -> None:
    con.execute(f"""
      CREATE TABLE pop AS
      SELECT assinatura_id, user_id, plano_atual AS plano, canal_cobranca, CAST(inicio AS DATE) AS inicio
      FROM {csv('assinaturas.csv')}
      WHERE plano_atual <> 'cortesia' AND CAST(inicio AS DATE) <= DATE '{CORTE}'
        AND (data_fim IS NULL OR data_fim = '' OR CAST(data_fim AS DATE) > DATE '{CORTE}')""")
    passo(con, "população (ativos no corte)", "pop", "assinaturas pagantes ativas em 30/09/2026")

    # --- eventos de assinatura até o corte
    con.execute(f"""
      CREATE TABLE ev AS
      SELECT user_id, evento, {ts_brt('data_hora')} AS ts FROM {csv('eventos_assinatura.csv')}""")
    con.execute(f"DELETE FROM ev WHERE ts >= TIMESTAMP '{CORTE} 23:59:59' + INTERVAL 1 SECOND")
    con.execute("""
      CREATE TABLE f_contrato AS
      WITH cnt AS (
        SELECT user_id,
          count(*) FILTER (WHERE evento = 'renovacao') AS n_renovacoes_obs,
          count(*) FILTER (WHERE evento = 'trial_iniciado') > 0 AS fez_trial,
          count(*) FILTER (WHERE evento = 'periodo_carencia') AS n_carencias,
          count(*) FILTER (WHERE evento = 'renovacao_automatica_desligada') AS n_desligou_renovacao
        FROM ev GROUP BY 1),
      ult AS (
        SELECT user_id, arg_max(evento, ts) AS ult_evento, max(ts) AS ts_ult
        FROM ev WHERE evento IN ('renovacao_automatica_desligada', 'renovacao_automatica_religada') GROUP BY 1)
      SELECT p.user_id,
        coalesce(c.n_renovacoes_obs, 0) AS n_renovacoes_obs,
        CASE WHEN p.inicio >= DATE '2024-07-01' THEN coalesce(c.fez_trial, false) END AS fez_trial,
        coalesce(c.n_carencias, 0) AS n_carencias,
        coalesce(c.n_desligou_renovacao, 0) AS n_desligou_renovacao,
        coalesce(u.ult_evento <> 'renovacao_automatica_desligada', true) AS renovacao_ligada_corte,
        CASE WHEN u.ult_evento = 'renovacao_automatica_desligada'
             THEN date_diff('day', CAST(u.ts_ult AS DATE), DATE '2026-09-30') END AS dias_desde_desligar_renovacao,
        p.inicio >= DATE '2024-07-01' AS eventos_cobrem_historico
      FROM pop p LEFT JOIN cnt c USING (user_id) LEFT JOIN ult u USING (user_id)""")
    passo(con, "contrato (eventos até o corte)", "f_contrato", "renovações, carência, renovação automática no corte")

    # --- pagamentos até o corte
    con.execute(f"""
      CREATE TABLE pg AS
      SELECT user_id, {ts_brt('data_hora')} AS ts,
        CAST(replace(replace(valor, 'R$ ', ''), ',', '.') AS DOUBLE) AS valor, metodo, status
      FROM {csv('pagamentos.csv')}""")
    con.execute(f"DELETE FROM pg WHERE ts >= TIMESTAMP '{CORTE} 23:59:59' + INTERVAL 1 SECOND")
    con.execute("""
      CREATE TABLE f_pag AS
      SELECT p.user_id,
        count(*) FILTER (WHERE g.status = 'aprovado') AS n_cobrancas_aprovadas,
        coalesce(sum(g.valor) FILTER (WHERE g.status = 'aprovado'), 0) AS valor_total_aprovado,
        arg_max(g.valor, g.ts) FILTER (WHERE g.status = 'aprovado') AS valor_ultima_cobranca,
        count(*) FILTER (WHERE g.status = 'recusado') AS n_recusas,
        count(*) FILTER (WHERE g.status IN ('estornado', 'chargeback')) AS n_estornos
      FROM pop p LEFT JOIN pg g USING (user_id) GROUP BY 1""")
    passo(con, "pagamentos (até o corte)", "f_pag", "cobranças aprovadas, recusas, estornos, valores")

    # --- uso mensal: 3 meses (jul-set) e 3 meses anteriores (abr-jun)
    con.execute(f"""
      CREATE TABLE f_uso AS
      SELECT p.user_id,
        count(m.mes) FILTER (WHERE m.mes >= '2026-07') AS meses_com_registro_3m,
        coalesce(sum(CAST(m.atividades AS INT)) FILTER (WHERE m.mes >= '2026-07'), 0) AS uso_atividades_3m,
        coalesce(sum(CAST(m.minutos AS INT)) FILTER (WHERE m.mes >= '2026-07'), 0) AS uso_minutos_3m,
        coalesce(sum(CAST(m.dias_ativos AS INT)) FILTER (WHERE m.mes >= '2026-07'), 0) AS uso_dias_ativos_3m,
        coalesce(sum(CAST(m.sessoes_app AS INT)) FILTER (WHERE m.mes >= '2026-07'), 0) AS uso_sessoes_app_3m,
        coalesce(sum(CAST(m.atividades_ar_livre AS INT)) FILTER (WHERE m.mes >= '2026-07'), 0) AS uso_ar_livre_3m,
        coalesce(sum(CAST(m.atividades_video AS INT)) FILTER (WHERE m.mes >= '2026-07'), 0) AS uso_video_3m,
        coalesce(sum(CAST(m.atividades AS INT)) FILTER (WHERE m.mes BETWEEN '2026-04' AND '2026-06'), 0) AS uso_atividades_3m_anteriores,
        coalesce(sum(CAST(m.minutos AS INT)) FILTER (WHERE m.mes BETWEEN '2026-04' AND '2026-06'), 0) AS uso_minutos_3m_anteriores,
        count(m.mes) AS meses_com_registro_total
      FROM pop p LEFT JOIN {csv('uso_mensal.csv')} m USING (user_id) GROUP BY 1""")
    passo(con, "uso mensal (jul-set e abr-jun)", "f_uso", "treinos, minutos, dias ativos, sessões; meses sem linha contam 0")

    # --- treinos detalhados (janela de 90 dias)
    con.execute(f"""
      CREATE TABLE f_trn AS
      SELECT p.user_id,
        count(a.atividade_id) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_n_90d,
        count(DISTINCT CAST(a.inicio AS DATE)) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_dias_90d,
        count(a.atividade_id) AS trn_n_2026,
        date_diff('day', CAST(max(a.inicio) AS DATE), DATE '{CORTE}') AS dias_desde_ultimo_treino,
        avg(a.duracao_min) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_duracao_media_90d,
        sum(a.distancia_km) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_dist_total_km_90d,
        avg(a.ritmo_min_km) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}' AND a.tipo = 'corrida') AS trn_ritmo_corrida_90d,
        avg(a.fc_media) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_fc_media_90d,
        avg((a.grupo = 'ar_livre')::INT) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_pct_ar_livre,
        avg((a.tipo = 'corrida')::INT) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_pct_corrida,
        avg((a.tipo = 'caminhada')::INT) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_pct_caminhada,
        avg((a.tipo = 'pedal')::INT) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_pct_pedal,
        avg((a.tipo IN ('forca', 'hiit'))::INT) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_pct_forca_hiit,
        avg((a.tipo IN ('funcional', 'yoga'))::INT) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_pct_funcional_yoga,
        avg((hour(a.inicio) < 11)::INT) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_pct_manha,
        avg((hour(a.inicio) >= 17)::INT) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_pct_noite,
        avg((dayofweek(a.inicio) IN (0, 6))::INT) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_pct_fim_de_semana,
        avg((a.treino_com IS NOT NULL)::INT) FILTER (WHERE a.inicio >= TIMESTAMP '{JANELA_INI}') AS trn_pct_com_companhia,
        count(DISTINCT a.treino_com) AS trn_companheiros_distintos_2026,
        mode(a.origem) AS trn_origem_principal
      FROM pop p LEFT JOIN {pq('atividades_limpo.parquet')} a USING (user_id) GROUP BY 1""")
    passo(con, "treinos (atividades limpas)", "f_trn", "perfil de treino nos 90 dias e total de 2026")

    # --- rede de seguidores
    con.execute(f"""
      CREATE TABLE am AS
      SELECT DISTINCT seguidor_id, seguido_id FROM {csv('amizades.csv')}
      WHERE seguidor_id <> seguido_id AND CAST(desde AS DATE) <= DATE '{CORTE}'""")
    con.execute("""
      CREATE TABLE f_rede AS
      SELECT p.user_id,
        (SELECT count(*) FROM am WHERE seguido_id = p.user_id) AS rede_seguidores,
        (SELECT count(*) FROM am WHERE seguidor_id = p.user_id) AS rede_seguindo,
        (SELECT count(*) FROM am a JOIN am b ON a.seguido_id = b.seguidor_id AND a.seguidor_id = b.seguido_id
          WHERE a.seguidor_id = p.user_id) AS rede_reciprocos
      FROM pop p""")
    passo(con, "rede de seguidores", "f_rede", "seguidores, seguindo, relações recíprocas")

    # --- posts e chamados
    con.execute(f"""
      CREATE TABLE fp AS
      SELECT DISTINCT post_id, user_id, CAST(data_hora AS TIMESTAMP) AS ts, CAST(curtidas AS INT) AS curtidas
      FROM {csv('feed_posts.csv')}""")
    con.execute(f"DELETE FROM fp WHERE ts >= TIMESTAMP '{CORTE} 23:59:59' + INTERVAL 1 SECOND")
    con.execute(f"""
      CREATE TABLE f_social AS
      SELECT p.user_id, count(f.post_id) AS posts_total, count(f.post_id) FILTER (WHERE f.ts >= TIMESTAMP '{JANELA_INI}') AS posts_90d,
        avg(f.curtidas) AS posts_curtidas_media
      FROM pop p LEFT JOIN fp f USING (user_id) GROUP BY 1""")
    con.execute(f"""
      CREATE TABLE tk AS
      SELECT DISTINCT ticket_id, user_id, CAST(aberto_em AS TIMESTAMP) AS ts FROM {csv('tickets_suporte.csv')}""")
    con.execute(f"DELETE FROM tk WHERE ts >= TIMESTAMP '{CORTE} 23:59:59' + INTERVAL 1 SECOND")
    con.execute(f"""
      CREATE TABLE f_tk AS
      SELECT p.user_id, count(t.ticket_id) AS tickets_total, count(t.ticket_id) FILTER (WHERE t.ts >= TIMESTAMP '{JANELA_INI}') AS tickets_90d
      FROM pop p LEFT JOIN tk t USING (user_id) GROUP BY 1""")
    passo(con, "posts do feed", "f_social", "posts e curtidas (texto não entra)")
    passo(con, "chamados ao suporte", "f_tk", "contagem de chamados (texto e categoria não entram)")

    # --- junção final
    con.execute(f"""
      CREATE TABLE base AS
      SELECT p.assinatura_id, p.user_id, p.plano, p.canal_cobranca, p.inicio,
        date_diff('day', p.inicio, DATE '{CORTE}') AS tempo_de_casa_dias,
        u.sexo, u.idade_corte, u.nascimento_status, u.cidade, u.uf, u.canal_aquisicao, u.sistema, u.versao_app,
        u.relogio_conectado, u.email_repetido,
        date_diff('day', CAST(u.data_cadastro AS DATE), DATE '{CORTE}') AS dias_desde_cadastro,
        CAST(u.data_cadastro AS DATE) > p.inicio AS cadastro_apos_inicio_assinatura,
        o.nivel AS onb_nivel, o.dias_por_semana AS onb_dias_por_semana, o.objetivo_status AS onb_objetivo_status,
        o.como_conheceu_cat AS onb_como_conheceu,
        c.n_renovacoes_obs, c.fez_trial, c.n_carencias, c.n_desligou_renovacao, c.renovacao_ligada_corte,
        c.dias_desde_desligar_renovacao, c.eventos_cobrem_historico,
        g.n_cobrancas_aprovadas, g.valor_total_aprovado, g.valor_ultima_cobranca, g.n_recusas, g.n_estornos,
        s.meses_com_registro_3m, s.uso_atividades_3m, s.uso_minutos_3m, s.uso_dias_ativos_3m, s.uso_sessoes_app_3m,
        s.uso_ar_livre_3m, s.uso_video_3m, s.uso_atividades_3m_anteriores, s.uso_minutos_3m_anteriores,
        s.meses_com_registro_total,
        t.* EXCLUDE (user_id),
        r.rede_seguidores, r.rede_seguindo, r.rede_reciprocos,
        so.posts_total, so.posts_90d, so.posts_curtidas_media,
        k.tickets_total, k.tickets_90d
      FROM pop p
      LEFT JOIN {pq('usuarios_limpo.parquet')} u USING (user_id)
      LEFT JOIN {pq('onboarding_limpo.parquet')} o USING (user_id)
      LEFT JOIN f_contrato c USING (user_id) LEFT JOIN f_pag g USING (user_id) LEFT JOIN f_uso s USING (user_id)
      LEFT JOIN f_trn t USING (user_id) LEFT JOIN f_rede r USING (user_id)
      LEFT JOIN f_social so USING (user_id) LEFT JOIN f_tk k USING (user_id)""")
    passo(con, "BASE ÚNICA", "base", "uma linha por assinante ativo no corte")


def decisoes_base(con: duckdb.DuckDBPyConnection) -> list[dict[str, Any]]:
    """Decisões de limpeza das tabelas que só são tratadas aqui (contagens feitas nos arquivos brutos)."""
    d = []
    cp = one(con, f"SELECT count(*) FROM {csv('pagamentos.csv')} WHERE valor LIKE 'R$%'")
    d.append({"tabela": "pagamentos", "acao": "corrigir", "alvo": "valor",
              "motivo": "dois formatos no mesmo campo: '34.90' e 'R$ 34,90' (vírgula decimal e prefixo)",
              "criterio": "remove 'R$ ' e troca vírgula por ponto; vira número", "linhas_afetadas": cp})
    d.append({"tabela": "pagamentos", "acao": "manter", "alvo": "valor negativo",
              "motivo": "estornos e chargebacks vêm com valor negativo (368 linhas), coerente com a natureza do evento",
              "criterio": "só cobranças com status 'aprovado' entram nos totais de valor",
              "linhas_afetadas": one(con, f"SELECT count(*) FROM {csv('pagamentos.csv')} WHERE valor LIKE '-%'")})
    d.append({"tabela": "pagamentos", "acao": "corrigir", "alvo": "data_hora (fuso)",
              "motivo": "lojas em UTC (terminadas em Z), site em Brasília", "criterio": "converte as linhas com Z para America/Sao_Paulo",
              "linhas_afetadas": one(con, f"SELECT count(*) FROM {csv('pagamentos.csv')} WHERE data_hora LIKE '%Z'")})
    d.append({"tabela": "amizades", "acao": "remover", "alvo": "relações depois do corte",
              "motivo": "informação posterior a 30/09/2026", "criterio": "desde > 2026-09-30",
              "linhas_afetadas": one(con, f"SELECT count(*) FROM {csv('amizades.csv')} WHERE desde > '{CORTE}'")})
    d.append({"tabela": "feed_posts", "acao": "remover", "alvo": "posts depois do corte",
              "motivo": "informação posterior a 30/09/2026", "criterio": "data_hora >= 2026-10-01",
              "linhas_afetadas": one(con, f"SELECT count(*) FROM {csv('feed_posts.csv')} WHERE data_hora >= '2026-10-01'")})
    d.append({"tabela": "tickets_suporte", "acao": "manter", "alvo": "todas as linhas",
              "motivo": "sem duplicados, sem datas depois do corte e sem resolução antes da abertura; só a contagem entra na base",
              "criterio": "-", "linhas_afetadas": 0})
    return d


def conferencias(con: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    out: dict[str, Any] = {}
    n = one(con, "SELECT count(*) FROM base")
    out["linhas_base"] = n
    out["user_id_unico"] = one(con, "SELECT count(DISTINCT user_id) FROM base") == n
    out["referencia_enunciado_ativos"] = 14753
    out["cadastro_pos_corte_na_base"] = one(con, "SELECT count(*) FROM base b JOIN "
                                            f"{pq('usuarios_limpo.parquet')} u USING (user_id) WHERE u.cadastro_pos_corte")

    # renovação automática: eventos no corte x retrato de 01/10 (diferença esperada pequena)
    out["renovacao_eventos_x_retrato_0110"] = con.execute(f"""
      SELECT count(*) AS assinantes,
        count(*) FILTER (WHERE b.renovacao_ligada_corte = (a.renovacao_automatica = 'sim')) AS iguais,
        count(*) FILTER (WHERE b.renovacao_ligada_corte <> (a.renovacao_automatica = 'sim')) AS diferentes
      FROM base b JOIN {csv('assinaturas.csv')} a USING (assinatura_id)""").fetchdf().to_dict("records")[0]

    # uso_mensal x atividades (jul-set/2026)
    out["uso_mensal_x_atividades_jul_set"] = con.execute(f"""
      WITH a AS (SELECT user_id, strftime(inicio, '%Y-%m') mes, count(*) n, count(*) FILTER (WHERE origem = 'app') n_app
                 FROM {pq('atividades_limpo.parquet')}
                 WHERE strftime(inicio, '%Y-%m') >= '2026-07' GROUP BY 1, 2),
      m AS (SELECT user_id, mes, CAST(atividades AS INT) n FROM {csv('uso_mensal.csv')} WHERE mes >= '2026-07'),
      j AS (SELECT coalesce(m.n, 0) AS nm, coalesce(a.n, 0) AS na, coalesce(a.n_app, 0) AS napp FROM m FULL JOIN a USING (user_id, mes))
      SELECT count(*) FILTER (WHERE nm > 0 OR na > 0) AS pares_com_treino,
             count(*) FILTER (WHERE nm = na AND (nm > 0 OR na > 0)) AS iguais_ao_detalhe_total,
             count(*) FILTER (WHERE nm = napp AND (nm > 0 OR na > 0)) AS iguais_ao_detalhe_so_app,
             count(*) FILTER (WHERE nm > na) AS mensal_maior,
             count(*) FILTER (WHERE nm < na) AS detalhe_maior,
             sum(nm) AS soma_mensal, sum(na) AS soma_detalhe_total, sum(napp) AS soma_detalhe_so_app
      FROM j""").fetchdf().to_dict("records")[0]

    cols = [r[0] for r in con.execute("DESCRIBE base").fetchall()]
    nulos = {}
    for c in cols:
        v = one(con, f'SELECT count(*) FILTER (WHERE "{c}" IS NULL) FROM base')
        if v:
            nulos[c] = {"nulos": v, "pct": round(100 * v / n, 1)}
    out["colunas_com_nulos"] = nulos

    num = [r[0] for r in con.execute("DESCRIBE base").fetchall() if r[1] in ("BIGINT", "INTEGER", "DOUBLE", "HUGEINT", "DECIMAL(38,0)") or r[1].startswith("DECIMAL")]
    resumo = {}
    for c in num:
        r = con.execute(f'SELECT min("{c}"), quantile_cont("{c}", 0.5), avg("{c}"), max("{c}") FROM base').fetchone()
        resumo[c] = {"min": r[0], "mediana": r[1], "media": r[2], "max": r[3]}
    out["resumo_numerico"] = resumo

    for c in ("plano", "canal_cobranca", "sexo", "sistema", "relogio_conectado", "nascimento_status", "onb_nivel",
              "onb_como_conheceu", "trn_origem_principal", "canal_aquisicao"):
        out.setdefault("distribuicoes", {})[c] = {
            str(k): v for k, v in con.execute(f'SELECT "{c}", count(*) FROM base GROUP BY 1 ORDER BY 2 DESC').fetchall()}
    out["colunas"] = cols
    return out


def main() -> int:
    for f in ("usuarios_limpo.parquet", "onboarding_limpo.parquet", "atividades_limpo.parquet"):
        if not (OUT / f).exists():
            print(f"Falta {f}. Rode antes: .venv/Scripts/python src/04_limpeza.py")
            return 1
    con = duckdb.connect()
    construir(con)
    rep = conferencias(con)
    rep["passos"] = PASSOS
    rep["decisoes_limpeza_tabelas_agregadas"] = decisoes_base(con)
    rep["corte"] = CORTE
    rep["janela_comportamento"] = f"{JANELA_INI} a {CORTE} (90 dias)"
    con.execute(f"COPY base TO '{sp(OUT / 'base_assinantes.parquet')}' (FORMAT parquet)")
    REL.mkdir(exist_ok=True)
    (REL / "base_unica.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    print(f"\nBase: {rep['linhas_base']:,} linhas x {len(rep['colunas'])} colunas -> dados_tratados/base_assinantes.parquet")
    print("renovação eventos x retrato:", rep["renovacao_eventos_x_retrato_0110"])
    print("uso_mensal x atividades:", rep["uso_mensal_x_atividades_jul_set"])
    print("colunas com nulos:", {k: v["pct"] for k, v in rep["colunas_com_nulos"].items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
