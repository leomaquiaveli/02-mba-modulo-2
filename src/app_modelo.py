"""Modelo de churn usado pelo app web (mesma especificação do notebook 04).

Treina a partir de dados/processados/retratos_churn.parquet, gravado pelo notebook 04.
Nenhum arquivo por usuário sai daqui: tudo fica em memória, na máquina de quem roda o app.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit, logit
from sklearn.compose import ColumnTransformer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

RAIZ = Path(__file__).resolve().parents[1]
NUM_LOG = ["tempo_casa_meses", "treinos_mes_media", "duracao_media_min", "regularidade_cv",
           "dias_desde_ult_treino", "sessoes_app_90d", "seguidores", "posts_90d", "recusas_90d"]
NUM_LIN = ["anual", "loja", "dias_ate_renov_anual", "mensal_pre_reajuste", "religou_90d",
           "carencia_90d", "cupom_influenciador", "tendencia", "pct_ar_livre", "pct_relogio",
           "sem_treino_90d", "meses_ativos", "cumprimento", "cumpr_falta", "dias_semana_declarado"]
CAT = ["canal", "segmento", "motivacao", "nivel"]
X_COLS = NUM_LOG + NUM_LIN + CAT
TREINO, VALIDACAO, CORTE = ["2026-03-31", "2026-04-30", "2026-05-31"], "2026-07-31", "2026-09-30"
FINAL = TREINO + ["2026-06-30", "2026-07-31"]
TRATADOS = ["desafio", "cupom", "conteudo"]

# Nomes que uma pessoa de negócio entende. O que não está aqui aparece com o nome da coluna.
NOMES = {
    "tempo_casa_meses": "Tempo de casa", "treinos_mes_media": "Treinos por mês",
    "duracao_media_min": "Duração dos treinos", "regularidade_cv": "Irregularidade da rotina",
    "dias_desde_ult_treino": "Dias sem treinar", "sessoes_app_90d": "Aberturas do app (90 dias)",
    "seguidores": "Seguidores", "posts_90d": "Publicações (90 dias)",
    "recusas_90d": "Cobranças recusadas", "anual": "Plano anual", "loja": "Paga pela loja",
    "dias_ate_renov_anual": "Dias até renovar", "mensal_pre_reajuste": "Mensal antes do reajuste",
    "religou_90d": "Religou a renovação", "carencia_90d": "Cobrança em carência",
    "cupom_influenciador": "Entrou por cupom", "tendencia": "Tendência de treino",
    "pct_ar_livre": "Treino ao ar livre", "pct_relogio": "Treino com relógio",
    "sem_treino_90d": "Sem treino em 90 dias", "meses_ativos": "Meses com treino",
    "cumprimento": "Cumpre a meta declarada", "cumpr_falta": "Sem meta declarada",
    "dias_semana_declarado": "Meta de dias por semana", "canal": "Canal de pagamento",
    "segmento": "Segmento", "motivacao": "Motivação declarada", "nivel": "Nível declarado",
}


def grupo(df):
    """A: desligou e vence na janela. B: renovação ligada e vence. C: vence depois."""
    return pd.Series(np.select([df.vence_na_janela == 0, df.renov_desligada == 1], ["C", "A"], "B"),
                     index=df.index)


def logistica():
    ct = ColumnTransformer([
        ("log", make_pipeline(FunctionTransformer(np.log1p, feature_names_out="one-to-one"),
                              StandardScaler()), NUM_LOG),
        ("lin", StandardScaler(), NUM_LIN),
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CAT)])
    return make_pipeline(ct, LogisticRegression(C=0.1, max_iter=5000))


def carregar(raiz=RAIZ):
    arquivo = raiz / "dados/processados/retratos_churn.parquet"
    if not arquivo.exists():
        raise FileNotFoundError(f"Falta {arquivo.name}. Rode os notebooks 01 a 05 antes do app.")
    p = pd.read_parquet(arquivo)
    p["grupo"] = grupo(p)
    return p


def treinar(p):
    """Modelo final: retira quem recebeu mensagem em agosto e calibra pelo controle."""
    afetado = p.retrato.isin(["2026-06-30", "2026-07-31"]) & p.campanha.isin(TRATADOS)
    f = p[p.retrato.isin(FINAL) & ~afetado]
    fb = f[f.grupo == "B"]
    modelo = logistica().fit(fb[X_COLS], fb.churn_60d,
                             logisticregression__sample_weight=fb.peso.to_numpy())
    taxas = {g: np.average(d.churn_60d, weights=d.peso) for g, d in f.groupby("grupo")}
    ref = fb[fb.retrato == VALIDACAO]
    z = logit(np.clip(modelo.predict_proba(ref[X_COLS])[:, 1], 1e-6, 1 - 1e-6))
    alvo = np.average(ref.churn_60d, weights=ref.peso)
    ajuste = brentq(lambda d: np.average(expit(z + d), weights=ref.peso) - alvo, -5, 5)
    return {"modelo": modelo, "taxas": taxas, "ajuste": ajuste}


def pontuar(m, clientes):
    """Probabilidade de saída em 60 dias: modelo no grupo B, taxa histórica em A e C."""
    prob = clientes.grupo.map(m["taxas"]).astype(float)
    b = clientes.grupo == "B"
    if b.any():
        z = logit(np.clip(m["modelo"].predict_proba(clientes.loc[b, X_COLS])[:, 1], 1e-6, 1 - 1e-6))
        prob.loc[b] = expit(z + m["ajuste"])
    return prob


def explicar(m, cliente, referencia, n=5):
    """Fatores que mais afastam um cliente do grupo B da média do grupo (em log-chance)."""
    ct, reg = m["modelo"][0], m["modelo"][-1]
    nomes = [x.split("__", 1)[1] for x in ct.get_feature_names_out()]

    def matriz(df):
        x = ct.transform(df[X_COLS])
        return np.asarray(x.todense() if hasattr(x, "todense") else x)

    efeito = pd.Series(reg.coef_[0] * (matriz(cliente)[0] - matriz(referencia).mean(axis=0)), index=nomes)
    origem = [next(c for c in sorted(X_COLS, key=len, reverse=True) if i == c or i.startswith(c + "_"))
              for i in efeito.index]
    efeito = efeito.groupby(origem).sum()
    efeito = efeito.loc[efeito.abs().sort_values(ascending=False).index].head(n)
    return pd.DataFrame({
        "Fator": [NOMES.get(c, c) for c in efeito.index],
        "Valor deste cliente": [_formatar(c, cliente.iloc[0][c]) for c in efeito.index],
        "Efeito no risco": ["aumenta" if v > 0 else "reduz" for v in efeito],
    })


def _formatar(coluna, v):
    if coluna in ("anual", "loja", "religou_90d", "carencia_90d", "cupom_influenciador",
                  "sem_treino_90d", "mensal_pre_reajuste", "cumpr_falta"):
        return "sim" if v else "não"
    if coluna in ("pct_ar_livre", "pct_relogio"):
        return f"{v:.0%}" if v <= 1 else f"{v:.0f}%"
    if isinstance(v, (float, np.floating)):
        return f"{v:.1f}".replace(".", ",")
    return str(v)


def validar_modelo(p):
    """Treina em mar–mai e testa em 31/07 (grupo B), sem usar o retrato de teste no treino."""
    tr = p[p.retrato.isin(TREINO) & (p.grupo == "B")]
    va = p[(p.retrato == VALIDACAO) & (p.grupo == "B")]
    mod = logistica().fit(tr[X_COLS], tr.churn_60d)
    prob = mod.predict_proba(va[X_COLS])[:, 1]
    imp = permutation_importance(mod, va[X_COLS], va.churn_60d, scoring="roc_auc",
                                 n_repeats=5, random_state=42)
    importancia = pd.Series(imp.importances_mean, index=X_COLS).sort_values(ascending=False).head(10)
    return {"y": va.churn_60d.to_numpy().astype(int), "prob": prob, "segmento": va.segmento.to_numpy(),
            "auc": roc_auc_score(va.churn_60d, prob),
            "importancia": pd.DataFrame({"Fator": [NOMES.get(c, c) for c in importancia.index],
                                         "Queda da AUC ao embaralhar": importancia.round(4).to_numpy()})}


def matriz_de_confusao(v, fracao):
    """Contata a fração de maior risco e compara com quem de fato saiu."""
    k = int(round(len(v["prob"]) * fracao))
    previsto = np.zeros(len(v["prob"]), dtype=int)
    previsto[np.argsort(-v["prob"], kind="stable")[:k]] = 1
    vn, fp, fn, vp = confusion_matrix(v["y"], previsto, labels=[0, 1]).ravel()
    erros = pd.DataFrame({"Segmento": v["segmento"], "saiu": v["y"], "contatado": previsto})
    erros = erros.groupby("Segmento").apply(lambda d: pd.Series({
        "Pessoas": len(d), "Saíram": int(d.saiu.sum()),
        "Perdidas": int(((d.saiu == 1) & (d.contatado == 0)).sum()),
        "À toa": int(((d.saiu == 0) & (d.contatado == 1)).sum()),
    }), include_groups=False).reset_index()
    return {"vn": int(vn), "fp": int(fp), "fn": int(fn), "vp": int(vp),
            "precisao": vp / (vp + fp) if vp + fp else 0.0,
            "recall": vp / (vp + fn) if vp + fn else 0.0,
            "corte": float(np.sort(v["prob"])[::-1][k - 1]) if k else 1.0, "erros": erros}
