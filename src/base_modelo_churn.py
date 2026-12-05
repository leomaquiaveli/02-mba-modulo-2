"""Base do modelo de churn (Vitaliza · Grupo 04).

Um retrato por fim de mês (31/01 a 31/07/2026) + retrato do corte (30/09/2026).
- População do retrato t: pagantes ativos no fim do dia t (inicio <= t e data_fim vazio ou > t), sem cortesias.
  Confere com o enunciado: 14.237 ativos em 01/04, 14.319 em 01/09 e 14.753 em 30/09.
- Rótulo: churn_60d = 1 se data_fim em (t, t+60]. No retrato de 30/09 não há rótulo.
- Variáveis: só informação com data <= t.
Saída: dados/processados/base_modelo_churn.parquet
"""
from pathlib import Path
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
BR = RAIZ / "dados" / "brutos"
OUT = RAIZ / "dados" / "processados" / "base_modelo_churn.parquet"
RETRATOS = [pd.Timestamp(d) for d in
            ["2026-01-31", "2026-02-28", "2026-03-31", "2026-04-30", "2026-05-31",
             "2026-06-30", "2026-07-31", "2026-09-30"]]
CORTE = pd.Timestamp("2026-09-30")


def para_brasilia(s: pd.Series) -> pd.Series:
    """Lojas gravam em UTC (termina em Z); site em Brasília. Leva tudo para Brasília."""
    s = s.astype(str)
    utc = s.str.endswith("Z")
    dt = pd.to_datetime(s.str.replace("Z", "", regex=False).str.replace("T", " ", regex=False))
    dt[utc] = dt[utc] - pd.Timedelta(hours=3)
    return dt


def mes_str(t, k=0):
    return (t.to_period("M") - k).strftime("%Y-%m")


# ---------- leitura ----------
ass = pd.read_csv(BR / "assinaturas.csv", parse_dates=["inicio", "data_fim"])
n0 = len(ass)
ass = ass[ass.plano_atual != "cortesia"].copy()
print(f"assinaturas: {n0:,} -> {len(ass):,} sem cortesias")

ev = pd.read_csv(BR / "eventos_assinatura.csv")
ev["dt"] = para_brasilia(ev.data_hora)
ev = ev[ev.dt <= CORTE + pd.Timedelta(days=1)]  # nada depois do corte entra em variável (filtro <= t abaixo)

pag = pd.read_csv(BR / "pagamentos.csv", low_memory=False)
pag["dt"] = para_brasilia(pag.data_hora)

uso = pd.read_csv(BR / "uso_mensal.csv")
usr = pd.read_csv(BR / "usuarios.csv", parse_dates=["data_cadastro"])
usr["nasc"] = pd.to_datetime(usr.data_nascimento, errors="coerce")
usr.loc[(usr.nasc.dt.year <= 1900) | (usr.nasc > CORTE), "nasc"] = pd.NaT  # placeholder 1900 e datas futuras -> nulo

atv = pd.read_parquet(BR / "atividades.parquet",
                      columns=["user_id", "inicio", "origem", "treino_com", "fc_media", "tipo"])
atv["inicio"] = pd.to_datetime(atv.inicio)
atv["relogio"] = atv.origem.isin(["garmin", "apple_health"])
atv["companhia"] = atv.treino_com.fillna("").astype(str).str.len() > 0

tic = pd.read_csv(BR / "tickets_suporte.csv", parse_dates=["aberto_em"])
ami = pd.read_csv(BR / "amizades.csv", parse_dates=["desde"])
post = pd.read_csv(BR / "feed_posts.csv", usecols=["user_id", "data_hora", "curtidas"])
post["dt"] = para_brasilia(post.data_hora)

linhas = []
for t in RETRATOS:
    fim_dia = t + pd.Timedelta(days=1)  # eventos até 23:59 de t
    base = ass[(ass.inicio <= t) & (ass.data_fim.isna() | (ass.data_fim > t))][
        ["user_id", "plano_atual", "canal_cobranca", "inicio", "data_fim"]].copy()
    base["retrato"] = t
    base["churn_60d"] = np.where(t < CORTE,
                                 (base.data_fim > t) & (base.data_fim <= t + pd.Timedelta(days=60)),
                                 np.nan)
    n = len(base)

    # --- contrato (eventos até t) ---
    e = ev[ev.dt < fim_dia]
    ult_plano = e.dropna(subset=["plano"]).sort_values("dt").groupby("user_id").plano.last()
    base["plano"] = base.user_id.map(ult_plano).fillna(base.plano_atual)
    rv = e[e.evento.isin(["renovacao_automatica_desligada", "renovacao_automatica_religada"])].sort_values("dt")
    ult_rv = rv.groupby("user_id").evento.last()
    base["renov_desligada"] = (base.user_id.map(ult_rv) == "renovacao_automatica_desligada").astype(int)
    base["n_desligou_hist"] = base.user_id.map(
        e[e.evento == "renovacao_automatica_desligada"].groupby("user_id").size()).fillna(0)
    cob = e[e.evento.isin(["assinatura_iniciada", "renovacao"])].groupby("user_id").dt.max()
    ult_cob = base.user_id.map(cob).fillna(base.inicio)
    periodo = np.where(base.plano == "anual", 365, 30)
    base["dias_ate_renovacao"] = (ult_cob + pd.to_timedelta(periodo, "D") - t).dt.days.clip(lower=-30)
    base["renova_em_60d"] = (base.dias_ate_renovacao <= 60).astype(int)
    base["tempo_casa_dias"] = (t - base.inicio).dt.days
    e90 = e[e.dt >= t - pd.Timedelta(days=90)]
    base["carencia_90d"] = base.user_id.map(e90[e90.evento == "periodo_carencia"].groupby("user_id").size()).fillna(0)
    base["mensal_pos_reajuste"] = ((base.plano == "mensal") & (t >= pd.Timestamp("2026-03-01"))).astype(int)

    # --- pagamentos ---
    p = pag[pag.dt < fim_dia]
    p90 = p[p.dt >= t - pd.Timedelta(days=90)]
    base["pag_recusado_90d"] = base.user_id.map(p90[p90.status == "recusado"].groupby("user_id").size()).fillna(0)
    base["chargeback_hist"] = base.user_id.map(p[p.status == "chargeback"].groupby("user_id").size()).fillna(0)
    cupom = p[p.valor.astype(str).str.contains("239")].user_id.unique()
    base["cupom_influenciador"] = base.user_id.isin(cupom).astype(int)

    # --- uso mensal (mês do retrato e 2 anteriores) ---
    cols = ["atividades", "atividades_ar_livre", "atividades_video", "minutos", "dias_ativos", "sessoes_app"]
    for k in range(3):
        um = uso[uso.mes == mes_str(t, k)].set_index("user_id")[cols]
        for c in cols:
            base[f"{c}_m{k}"] = base.user_id.map(um[c]).fillna(0)
    base["atividades_media3"] = base[[f"atividades_m{k}" for k in range(3)]].mean(axis=1)
    base["atividades_tend"] = base.atividades_m0 - (base.atividades_m1 + base.atividades_m2) / 2
    base["sessoes_tend"] = base.sessoes_app_m0 - (base.sessoes_app_m1 + base.sessoes_app_m2) / 2
    base["pct_ar_livre_m0"] = np.where(base.atividades_m0 > 0, base.atividades_ar_livre_m0 / base.atividades_m0.replace(0, 1), np.nan)
    base["segmento"] = np.select([base.atividades_m0 == 0, base.atividades_m0 <= 4],
                                 ["inerte", "oscilante"], "regular")

    # --- treinos dos últimos 30 dias (atividades.parquet, só 2026) ---
    a30 = atv[(atv.inicio < fim_dia) & (atv.inicio >= fim_dia - pd.Timedelta(days=30))]
    g = a30.groupby("user_id")
    base["dias_desde_ult_treino"] = base.user_id.map((fim_dia - g.inicio.max()).dt.days).fillna(31)
    base["pct_relogio_30d"] = base.user_id.map(g.relogio.mean())
    base["pct_companhia_30d"] = base.user_id.map(g.companhia.mean())
    base["fc_media_30d"] = base.user_id.map(g.fc_media.mean())

    # --- suporte, rede e posts ---
    tk = tic[(tic.aberto_em < fim_dia) & (tic.aberto_em >= t - pd.Timedelta(days=90))]
    base["tickets_90d"] = base.user_id.map(tk.groupby("user_id").size()).fillna(0)
    base["tickets_cobranca_90d"] = base.user_id.map(
        tk[tk.categoria_atendente.astype(str).str.contains("cobr")].groupby("user_id").size()).fillna(0)
    am = ami[ami.desde <= t]
    base["seguidores"] = base.user_id.map(am.groupby("seguido_id").size()).fillna(0)
    base["seguindo"] = base.user_id.map(am.groupby("seguidor_id").size()).fillna(0)
    ps = post[(post.dt < fim_dia) & (post.dt >= t - pd.Timedelta(days=30))]
    base["posts_30d"] = base.user_id.map(ps.groupby("user_id").size()).fillna(0)

    # --- cadastro ---
    uu = usr.drop_duplicates("user_id").set_index("user_id")
    base["idade"] = ((t - base.user_id.map(uu.nasc)).dt.days / 365.25).round(1)
    base["canal_aquisicao"] = base.user_id.map(uu.canal_aquisicao)
    base["sistema"] = base.user_id.map(uu.sistema)

    print(f"retrato {t.date()}: {n:,} ativos | churn 60d = "
          + (f"{base.churn_60d.mean():.2%}" if t < CORTE else "sem rótulo")
          + f" | oscilantes {(base.segmento == 'oscilante').sum():,}")
    linhas.append(base.drop(columns=["plano_atual", "data_fim", "inicio"]))

df = pd.concat(linhas, ignore_index=True)
OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_parquet(OUT, index=False)
print(f"base: {len(df):,} linhas x {df.shape[1]} colunas -> {OUT.relative_to(RAIZ)}")
