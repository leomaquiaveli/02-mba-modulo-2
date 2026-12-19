"""Completude de dados/brutos/onboarding.csv.

Só mede: não altera dados/brutos/ nem grava tabelas em dados/processados/.
Gera saidas/completude_onboarding.md e saidas/completude_onboarding.png.

Uso: .venv\\Scripts\\python.exe src\\completude_onboarding.py
"""

import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
BRUTOS = RAIZ / "dados" / "brutos"
SAIDA_MD = RAIZ / "saidas" / "completude_onboarding.md"
SAIDA_PNG = RAIZ / "saidas" / "completude_onboarding.png"

IDS = ["onboarding_id", "user_id"]
CONTEUDO = ["respondido_em", "objetivo_texto", "como_conheceu", "nivel", "dias_por_semana"]
QUESTIONARIO = ["objetivo_texto", "como_conheceu", "nivel", "dias_por_semana"]

# Respostas preenchidas que não dizem nada. Levantadas dos valores mais frequentes de
# objetivo_texto e como_conheceu (os mesmos 10 aparecem nas duas colunas). Comparação sem
# diferenciar maiúsculas e ignorando espaços nas pontas.
NAO_INFORMATIVOS = ["nada", "😂", ".", "x", "sla", "kkkk", "asdf", "nao sei", "ok", "-"]
# Em dias_por_semana, é informativo o que tem número ou "todos" (= 7 dias).
DIAS_INFORMATIVO = re.compile(r"\d|todos", re.IGNORECASE)
CLASSES = ["Nulo", "Em branco", "Não informativo", "Informativo"]
CORES = {"Nulo": "#b8423b", "Em branco": "#e08a5f", "Não informativo": "#e8c468", "Informativo": "#3f7f5f"}


def fmt(n):
    return f"{n:,}".replace(",", ".")


def pct(n, total):
    return f"{100 * n / total:.1f}%".replace(".", ",") if total else "-"


def sem_alfanumerico(v):
    """Só pontuação, símbolos ou emoji (nenhuma letra ou dígito)."""
    return not any(ch.isalnum() for ch in v)


def classifica(serie, coluna):
    """Classe de cada célula: Nulo, Em branco, Não informativo ou Informativo."""
    texto = serie.astype("string").str.strip()
    classe = pd.Series("Informativo", index=serie.index)
    classe[serie.isna()] = "Nulo"
    branco = serie.notna() & (texto == "")
    classe[branco] = "Em branco"
    preenchido = serie.notna() & ~branco
    if coluna in ("objetivo_texto", "como_conheceu"):
        minusculo = texto.str.lower()
        nao_info = preenchido & (minusculo.isin(NAO_INFORMATIVOS) | texto.map(
            lambda v: sem_alfanumerico(v) if isinstance(v, str) else False).astype(bool))
        classe[nao_info] = "Não informativo"
    elif coluna == "dias_por_semana":
        nao_info = preenchido & ~texto.str.contains(DIAS_INFORMATIVO, na=False)
        classe[nao_info] = "Não informativo"
    return classe


def tabela_md(cabecalho, linhas):
    out = ["| " + " | ".join(cabecalho) + " |", "|" + "---|" * len(cabecalho)]
    out += ["| " + " | ".join(str(c) for c in l) + " |" for l in linhas]
    return "\n".join(out)


def main():
    df = pd.read_csv(BRUTOS / "onboarding.csv")
    n = len(df)
    print(f"onboarding.csv: {fmt(n)} linhas x {df.shape[1]} colunas")
    md = ["# Completude de onboarding.csv", "",
          "Gerado por `src/completude_onboarding.py`. Só medição: nenhum dado foi alterado ou removido.", "",
          f"Base: `dados/brutos/onboarding.csv`, **{fmt(n)} linhas × {df.shape[1]} colunas**, "
          "uma linha por conta (seção 10 do dicionário).", "",
          "Classes de cada célula:", "",
          "- **Nulo**: célula vazia no arquivo (`NaN`).",
          "- **Em branco**: texto vazio ou só espaços.",
          "- **Não informativo**: preenchido, mas sem conteúdo. Em `objetivo_texto` e `como_conheceu`: "
          "um dos 10 valores da lista abaixo, ou só pontuação/símbolos/emoji. Em `dias_por_semana`: "
          "valor sem número e diferente de `todos`.",
          "- **Informativo**: o resto.", "",
          "O dicionário diz que `objetivo_texto` e `como_conheceu` são **opcionais**. Para `nivel`, "
          "`dias_por_semana` e `respondido_em`, o dicionário não diz se eram obrigatórios.", ""]

    # 1. Identificadores
    md += ["## 1. Identificadores", ""]
    linhas = [(f"`{c}`", fmt(int(df[c].isna().sum())), fmt(int(df[c].nunique())),
               "sim" if df[c].nunique() == n else "não") for c in IDS]
    md.append(tabela_md(["Coluna", "Nulos", "Distintos", "Único por linha"], linhas))

    # 2. Por coluna
    classes = pd.DataFrame({c: classifica(df[c], c) for c in CONTEUDO})
    md += ["", "## 2. Completude por coluna", ""]
    linhas = []
    for c in CONTEUDO:
        cont = classes[c].value_counts()
        linhas.append([f"`{c}`"] + [f"{fmt(int(cont.get(k, 0)))} ({pct(int(cont.get(k, 0)), n)})" for k in CLASSES])
        print(f"  {c}: informativo {pct(int(cont.get('Informativo', 0)), n)}")
    md.append(tabela_md(["Coluna"] + CLASSES, linhas))
    md += ["", "![Completude por coluna](completude_onboarding.png)"]

    # Lista de não informativos para revisão
    md += ["", "### Valores classificados como não informativos (para revisão)", ""]
    for c in ["objetivo_texto", "como_conheceu", "dias_por_semana"]:
        vals = df.loc[classes[c] == "Não informativo", c].astype(str).value_counts()
        md += [f"**`{c}`** — {fmt(int(vals.sum()))} células, {len(vals)} valores distintos:", ""]
        if len(vals):
            md.append(tabela_md(["Valor", "Ocorrências"], [(f"`{v}`", fmt(int(k))) for v, k in vals.items()]))
        else:
            md.append("Nenhum.")
        md.append("")

    md += ["### Valores mais frequentes (para conferir o critério)", ""]
    for c in ["objetivo_texto", "como_conheceu", "nivel", "dias_por_semana"]:
        vc = df[c].dropna().astype(str).value_counts()
        topo = vc.head(30)
        md += [f"**`{c}`** — {fmt(len(vc))} valores distintos" + (", 30 mais frequentes:" if len(vc) > 30 else ":"), ""]
        md.append(tabela_md(["Valor", "Ocorrências", "Classe"],
                            [(f"`{v}`", fmt(int(k)), classes.loc[df[c] == v, c].iloc[0]) for v, k in topo.items()]))
        md.append("")

    # 3. Por linha
    info = classes[QUESTIONARIO] == "Informativo"
    qtd = info.sum(axis=1)
    md += ["## 3. Completude por linha", "",
           "Quantas das 4 respostas do questionário (`objetivo_texto`, `como_conheceu`, `nivel`, "
           "`dias_por_semana`) cada conta tem com informação.", ""]
    dist = qtd.value_counts().sort_index(ascending=False)
    md.append(tabela_md(["Respostas informativas", "Contas", "%"],
                        [(f"{k} de 4", fmt(int(v)), pct(int(v), n)) for k, v in dist.items()]))
    print(f"  linhas com 4 de 4: {fmt(int((qtd == 4).sum()))} | com 0 de 4: {fmt(int((qtd == 0).sum()))}")

    padrao = info.apply(lambda r: ", ".join(c for c in QUESTIONARIO if not r[c]) or "(nenhuma — completa)", axis=1)
    pad = padrao.value_counts()
    md += ["", "Padrões mais comuns (quais respostas **não** têm informação):", ""]
    md.append(tabela_md(["Sem informação em", "Contas", "%"],
                        [(p, fmt(int(k)), pct(int(k), n)) for p, k in pad.head(12).items()]))
    if len(pad) > 12:
        md.append(f"\nOutros {len(pad) - 12} padrões somam {fmt(int(pad.iloc[12:].sum()))} contas.")

    # 4. Cobertura das contas
    md += ["", "## 4. Cobertura das contas", ""]
    usuarios = set(pd.read_csv(BRUTOS / "usuarios.csv", usecols=["user_id"], dtype=str)["user_id"].dropna())
    assin = set(pd.read_csv(BRUTOS / "assinaturas.csv", usecols=["user_id"], dtype=str)["user_id"].dropna())
    onb = set(df["user_id"].dropna())
    completos = set(df.loc[qtd == 4, "user_id"])
    algum = set(df.loc[qtd > 0, "user_id"])
    linhas = []
    for rotulo, universo in [("Contas em `usuarios.csv`", usuarios),
                             ("Contas que já tiveram assinatura (`assinaturas.csv`)", assin)]:
        com = len(universo & onb)
        linhas.append((rotulo, fmt(len(universo)), f"{fmt(com)} ({pct(com, len(universo))})",
                       f"{fmt(len(universo) - com)} ({pct(len(universo) - com, len(universo))})",
                       f"{fmt(len(universo & algum))} ({pct(len(universo & algum), len(universo))})",
                       f"{fmt(len(universo & completos))} ({pct(len(universo & completos), len(universo))})"))
        print(f"  {rotulo}: {fmt(len(universo))} | com onboarding {fmt(com)}")
    md.append(tabela_md(["Universo", "Contas", "Com onboarding", "Sem onboarding",
                         "Com ≥ 1 resposta informativa", "Com as 4 informativas"], linhas))
    fora = len(onb - usuarios)
    md += ["", f"Contas do onboarding que não existem em `usuarios.csv`: {fmt(fora)}.",
           "",
           "`assinaturas.csv` é usado só pelo `user_id`, para saber quem já foi assinante em algum momento "
           "(o arquivo é um retrato de 01/10/2026; não diz quem estava ativo em cada data)."]

    # 5. No tempo
    ano = df["respondido_em"].astype(str).str[:4]
    md += ["", "## 5. Completude por ano de resposta", "",
           "Percentual de células **informativas** por ano de `respondido_em`.", ""]
    linhas = []
    for a in sorted(ano.dropna().unique()):
        m = ano == a
        linhas.append([a, fmt(int(m.sum()))] + [pct(int((classes.loc[m, c] == "Informativo").sum()), int(m.sum()))
                                                for c in QUESTIONARIO])
    md.append(tabela_md(["Ano", "Respostas"] + [f"`{c}`" for c in QUESTIONARIO], linhas))
    md += ["", "Leitura descritiva: a tabela mostra como as respostas estão no arquivo, ano a ano; "
           "não diz por que mudaram."]

    SAIDA_MD.write_text("\n".join(md) + "\n", encoding="utf-8")

    # Gráfico
    fig, ax = plt.subplots(figsize=(9, 3.6))
    esquerda = pd.Series(0.0, index=CONTEUDO)
    for k in CLASSES:
        vals = pd.Series({c: (classes[c] == k).mean() * 100 for c in CONTEUDO})
        ax.barh(CONTEUDO, vals, left=esquerda, color=CORES[k], label=k, edgecolor="white", linewidth=0.6)
        for c in CONTEUDO:
            if vals[c] >= 4:
                ax.text(esquerda[c] + vals[c] / 2, c, f"{vals[c]:.0f}%", ha="center", va="center",
                        fontsize=8, color="white" if k in ("Nulo", "Informativo") else "#222")
        esquerda += vals
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("% das 63.929 linhas")
    ax.set_title("onboarding.csv — completude por coluna", loc="left", fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(0.5, -0.42), frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(SAIDA_PNG, dpi=150)
    print(f"Gravado em {SAIDA_MD.relative_to(RAIZ)} e {SAIDA_PNG.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
