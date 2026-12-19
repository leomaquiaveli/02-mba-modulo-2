"""Inventário de dados/brutos/ comparado com docs/dicionario_dados.md.

Só lê os arquivos brutos (um de cada vez) e grava saidas/inventario.md.
Não converte tipos nem limpa nada: os tipos são os que o pandas atribui na leitura.

Uso: .venv\\Scripts\\python.exe src\\inventario.py
"""

import gc
import re
import struct
from collections import Counter
from datetime import date
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
BRUTOS = RAIZ / "dados" / "brutos"
SAIDA = RAIZ / "saidas" / "inventario.md"
CORTE = date(2026, 9, 30)

# O que o dicionário (docs/dicionario_dados.md) afirma sobre cada arquivo.
# chave: colunas que identificam "uma linha por"; categorias: valores listados;
# periodo: (coluna, início declarado, fim declarado), None quando o dicionário não diz.
ESPEC = {
    "usuarios.csv": dict(
        secao="02", linhas=64948, uma_linha_por="conta",
        colunas=["user_id", "email", "data_cadastro", "data_nascimento", "sexo", "cidade", "uf",
                 "cep_prefixo", "canal_aquisicao", "sistema", "versao_app", "relogio_conectado"],
        chave=["user_id"], datas=["data_cadastro", "data_nascimento"],
        periodo=("data_cadastro", date(2020, 9, 1), CORTE), categorias={},
    ),
    "assinaturas.csv": dict(
        secao="03", linhas=32643, uma_linha_por="assinatura",
        colunas=["assinatura_id", "user_id", "plano_atual", "canal_cobranca", "inicio", "status_atual",
                 "renovacao_automatica", "data_fim", "motivo_fim"],
        chave=["assinatura_id"], datas=["inicio", "data_fim"],
        periodo=("inicio", date(2020, 1, 1), date(2026, 10, 1)),
        categorias={"plano_atual": ["mensal", "anual"],
                    "canal_cobranca": ["app_store", "google_play", "web_cartao", "web_pix"]},
    ),
    "amizades.csv": dict(
        secao="04", linhas=113480, uma_linha_por="relação de seguir",
        colunas=["seguidor_id", "seguido_id", "desde"],
        chave=["seguidor_id", "seguido_id"], datas=["desde"], periodo=("desde", None, CORTE), categorias={},
    ),
    "campanha_ago26.csv": dict(
        secao="05", linhas=14120, uma_linha_por="assinante sorteado",
        colunas=["user_id", "grupo", "enviado_em", "canal", "titulo_mensagem", "oferta",
                 "abriu_push", "abriu_email", "clicou"],
        chave=["user_id"], datas=["enviado_em"],
        periodo=("enviado_em", date(2026, 8, 10), date(2026, 8, 10)),
        categorias={"grupo": ["controle", "desafio", "cupom", "conteudo"], "canal": ["push+email"],
                    "oferta": ["30pct_3_meses", "1_mes_gratis"]},
    ),
    "eventos_assinatura.csv": dict(
        secao="06", linhas=275565, uma_linha_por="evento",
        colunas=["user_id", "data_hora", "evento", "plano", "canal_cobranca", "detalhe"],
        chave=None, datas=["data_hora"], periodo=("data_hora", date(2024, 7, 1), CORTE),
        categorias={"evento": ["trial_iniciado", "trial_expirado", "assinatura_iniciada", "renovacao",
                               "renovacao_automatica_desligada", "renovacao_automatica_religada",
                               "periodo_carencia", "assinatura_expirada", "cancelamento_web",
                               "reembolso", "chargeback"]},
    ),
    "pagamentos.csv": dict(
        secao="07", linhas=165548, uma_linha_por="cobrança",
        colunas=["pagamento_id", "user_id", "data_hora", "valor", "metodo", "status", "tentativa"],
        chave=["pagamento_id"], datas=["data_hora"], periodo=("data_hora", None, CORTE),
        categorias={"metodo": ["app_store", "google_play", "cartao", "pix_automatico"],
                    "status": ["aprovado", "recusado", "estornado", "chargeback"]},
    ),
    "uso_mensal.csv": dict(
        secao="08", linhas=591662, uma_linha_por="usuário e mês",
        colunas=["user_id", "mes", "atividades", "atividades_ar_livre", "atividades_video", "minutos",
                 "dias_ativos", "sessoes_app"],
        chave=["user_id", "mes"], datas=[], periodo=None, categorias={},
    ),
    "atividades.parquet": dict(
        secao="09", linhas=1254475, uma_linha_por="treino",
        colunas=["atividade_id", "user_id", "inicio", "tipo", "duracao_min", "distancia_km",
                 "ritmo_min_km", "fc_media", "origem", "gps_ok", "treino_com"],
        chave=["atividade_id"], datas=["inicio"], periodo=("inicio", date(2026, 1, 1), CORTE),
        categorias={"origem": ["app", "garmin", "apple_health"]},
    ),
    "onboarding.csv": dict(
        secao="10", linhas=63929, uma_linha_por="conta",
        colunas=["onboarding_id", "user_id", "respondido_em", "objetivo_texto", "como_conheceu",
                 "nivel", "dias_por_semana"],
        chave=["user_id"], datas=["respondido_em"], periodo=("respondido_em", date(2020, 9, 1), CORTE),
        categorias={},
    ),
    "pesquisa_saida.csv": dict(
        secao="11", linhas=643, uma_linha_por="resposta",
        colunas=["resposta_id", "user_id", "respondido_em", "motivo_principal", "comentario"],
        chave=["resposta_id"], datas=["respondido_em"], periodo=("respondido_em", date(2026, 6, 1), CORTE),
        categorias={"motivo_principal": ["preco", "nao_uso", "problema_tecnico", "outro_app", "saude", "outro"]},
    ),
    "feed_posts.csv": dict(
        secao="12", linhas=119309, uma_linha_por="post",
        colunas=["post_id", "user_id", "data_hora", "texto", "curtidas"],
        chave=["post_id"], datas=["data_hora"], periodo=("data_hora", date(2025, 7, 1), CORTE),
        categorias={},
    ),
    "tickets_suporte.csv": dict(
        secao="13", linhas=4422, uma_linha_por="chamado",
        colunas=["ticket_id", "user_id", "aberto_em", "canal", "texto_cliente", "categoria_atendente",
                 "status", "resolvido_em"],
        chave=["ticket_id"], datas=["aberto_em", "resolvido_em"], periodo=("aberto_em", date(2025, 7, 1), CORTE),
        categorias={"canal": ["chat", "email", "loja"], "status": ["resolvido", "aberto", "sem_resposta"]},
    ),
}

HEATMAPS = {"2026-07-31": 12426, "2026-09-30": 13047}

# Colunas que guardam uma conta, para conferir se o user_id existe em usuarios.csv.
COLUNAS_CONTA = ["user_id", "seguidor_id", "seguido_id", "treino_com"]

PADROES_DATA = [
    (re.compile(r"^(\d{4})-(\d{2})-(\d{2})"), ("a", "m", "d")),
    (re.compile(r"^(\d{4})/(\d{2})/(\d{2})"), ("a", "m", "d")),
    (re.compile(r"^(\d{2})/(\d{2})/(\d{4})"), ("d", "m", "a")),
    (re.compile(r"^(\d{2})-(\d{2})-(\d{4})"), ("d", "m", "a")),
]


def fmt(n):
    return f"{n:,}".replace(",", ".")


def pct(n, total):
    return f"{100 * n / total:.1f}%".replace(".", ",") if total else "-"


def assinatura(valor):
    """Formato de um texto: dígitos viram 9 e letras viram 'a' (ex.: 2026-09-30T10:00:00Z -> 9999-99-99a99:99:99a)."""
    return re.sub(r"[A-Za-z]", "a", re.sub(r"\d", "9", valor))


def para_data(valor):
    for padrao, ordem in PADROES_DATA:
        m = padrao.match(valor)
        if m:
            partes = dict(zip(ordem, map(int, m.groups())))
            try:
                return date(partes["a"], partes["m"], partes["d"])
            except ValueError:
                return None
    return None


def analisa_datas(serie):
    """Formatos encontrados e faixa de datas.

    Valores terminados em "Z" estão em UTC (lojas) e são levados para horário de Brasília (UTC-3,
    sem horário de verão desde 2019) antes de tirar a data; os demais ficam como vieram.
    """
    if pd.api.types.is_datetime64_any_dtype(serie):
        s = serie.dropna()
        return dict(formatos=[(str(serie.dtype), len(s), str(s.iloc[0]) if len(s) else "")],
                    minimo=s.min().date() if len(s) else None, maximo=s.max().date() if len(s) else None,
                    nao_lidas=0, convertidas_utc=0, datas=s.dt.date)
    s = serie.dropna().astype(str).str.strip()
    s = s[s != ""]
    exemplos = {}
    for v in s.unique():
        exemplos.setdefault(assinatura(v), v)
    formatos = s.map(assinatura).value_counts()
    z = s.str.endswith("Z")
    datas = s[~z].map(para_data)
    if z.any():
        utc = pd.to_datetime(s[z], utc=True, errors="coerce")
        datas_z = (utc - pd.Timedelta(hours=3)).dt.date.where(utc.notna(), None)
        datas = pd.concat([datas, datas_z]).reindex(s.index)
    validas = datas.dropna()
    return dict(formatos=[(a, int(n), exemplos[a]) for a, n in formatos.items()],
                minimo=min(validas) if len(validas) else None, maximo=max(validas) if len(validas) else None,
                nao_lidas=int(datas.isna().sum()), convertidas_utc=int(z.sum()), datas=validas)


def vazios(serie):
    nulos = int(serie.isna().sum())
    brancos = 0
    if pd.api.types.is_string_dtype(serie) or serie.dtype == object:
        nao_nulos = serie.dropna().astype(str)
        brancos = int((nao_nulos.str.strip() == "").sum())
    return nulos, brancos


def le(nome):
    caminho = BRUTOS / nome
    if caminho.suffix == ".parquet":
        return pd.read_parquet(caminho, engine="pyarrow")
    return pd.read_csv(caminho, encoding="utf-8", low_memory=False)


def inventaria_tabela(nome, espec, ids_usuarios):
    df = le(nome)
    n = len(df)
    div = []  # divergências com o dicionário
    obs = []  # o que o dicionário não especifica ou checagens sem divergência

    # Linhas
    if n != espec["linhas"]:
        div.append(f"Linhas: arquivo tem {fmt(n)}, dicionário diz {fmt(espec['linhas'])} "
                   f"(diferença de {fmt(n - espec['linhas'])}).")

    # Colunas
    esperadas, reais = espec["colunas"], list(df.columns)
    faltando = [c for c in esperadas if c not in reais]
    sobrando = [c for c in reais if c not in esperadas]
    if faltando:
        div.append("Colunas do dicionário ausentes no arquivo: " + ", ".join(f"`{c}`" for c in faltando) + ".")
    if sobrando:
        div.append("Colunas no arquivo que o dicionário não descreve: " + ", ".join(f"`{c}`" for c in sobrando) + ".")
    if not faltando and not sobrando and reais != esperadas:
        obs.append("Mesmas colunas do dicionário, em outra ordem.")

    # Tabela de colunas
    linhas_col = []
    for c in df.columns:
        s = df[c]
        nulos, brancos = vazios(s)
        exemplo = s.dropna()
        exemplo = str(exemplo.iloc[0]) if len(exemplo) else ""
        exemplo = exemplo.replace("|", "\\|")[:50]
        linhas_col.append((c, str(s.dtype), nulos, brancos, int(s.nunique(dropna=True)), exemplo))

    # Unicidade de "uma linha por"
    chave = espec["chave"]
    if chave and all(c in df.columns for c in chave):
        dup = int(df.duplicated(subset=chave, keep=False).sum())
        dup_extra = int(df.duplicated(subset=chave).sum())
        rotulo = " + ".join(f"`{c}`" for c in chave)
        if dup:
            div.append(f"Dicionário diz uma linha por {espec['uma_linha_por']}, mas {rotulo} se repete: "
                       f"{fmt(dup)} linhas envolvidas ({fmt(dup_extra)} linhas além da primeira ocorrência).")
        else:
            obs.append(f"{rotulo} é único: uma linha por {espec['uma_linha_por']}, como diz o dicionário.")

    # Categorias
    for col, permitidos in espec["categorias"].items():
        if col not in df.columns:
            continue
        cont = df[col].dropna().astype(str).value_counts()
        fora = cont[~cont.index.isin(permitidos)]
        if len(fora):
            normal = {p.lower() for p in permitidos}
            itens = []
            for v, k in fora.items():
                marca = " (variação de grafia/maiúscula)" if v.strip().lower() in normal else ""
                itens.append(f"`{v}` ({fmt(k)}){marca}")
            div.append(f"`{col}`: valores fora da lista do dicionário ({', '.join(f'`{p}`' for p in permitidos)}): "
                       + ", ".join(itens) + ".")
        else:
            obs.append(f"`{col}`: todos os valores estão na lista do dicionário.")
        ausentes = [p for p in permitidos if p not in cont.index]
        if ausentes:
            obs.append(f"`{col}`: valores listados no dicionário que não aparecem: "
                       + ", ".join(f"`{p}`" for p in ausentes) + ".")

    # Datas
    info_datas = {}
    for col in espec["datas"]:
        if col in df.columns:
            info_datas[col] = analisa_datas(df[col])
    fuso_explica = fuso_por_canal(nome, df, div, obs)
    for col, info in info_datas.items():
        if len(info["formatos"]) > 1 and not (fuso_explica and col == "data_hora"):
            principal = info["formatos"][0]
            outros = sum(k for _, k, _ in info["formatos"][1:])
            div.append(f"`{col}`: {len(info['formatos'])} formatos de data no mesmo arquivo; "
                       f"{fmt(outros)} valores fora do formato mais comum (`{principal[2]}`). Detalhe na tabela de formatos.")
        if info["nao_lidas"]:
            div.append(f"`{col}`: {fmt(info['nao_lidas'])} valores não reconhecidos como data.")
    # Período declarado no dicionário (início) e data de corte (fim) para todas as colunas de data
    periodo = espec["periodo"]
    for col, info in info_datas.items():
        if not info["minimo"]:
            continue
        datas = info["datas"]
        ini = periodo[1] if periodo and periodo[0] == col else None
        fim = periodo[2] if periodo and periodo[0] == col and periodo[2] else CORTE
        if ini and info["minimo"] < ini:
            antes = int((datas < ini).sum())
            div.append(f"`{col}`: {fmt(antes)} datas antes de {ini:%d/%m/%Y}, início declarado no dicionário "
                       f"(mínimo encontrado: {info['minimo']:%d/%m/%Y}).")
        if info["maximo"] > fim:
            depois = int((datas > fim).sum())
            nota = (" Campo digitado pelo usuário, sem validação (dicionário)." if col == "data_nascimento" else "")
            div.append(f"`{col}`: {fmt(depois)} datas depois de {fim:%d/%m/%Y}; o dicionário diz que os dados vão "
                       f"até o corte (máximo encontrado: {info['maximo']:%d/%m/%Y}).{nota}")
        if info["convertidas_utc"]:
            obs.append(f"`{col}`: {fmt(info['convertidas_utc'])} valores em UTC (\"Z\") foram levados para o horário "
                       "de Brasília (UTC-3) antes de comparar datas.")

    # Checagens específicas do dicionário
    if nome == "usuarios.csv":
        cep = pd.read_csv(BRUTOS / nome, usecols=["cep_prefixo"], dtype=str)["cep_prefixo"].dropna().str.strip()
        ruins = cep[~cep.str.fullmatch(r"\d{3}")]
        if len(ruins):
            ex = ", ".join(f"`{v}`" for v in ruins.value_counts().index[:8])
            div.append(f"`cep_prefixo`: {fmt(len(ruins))} valores que não são 3 dígitos (lido como texto). Exemplos: {ex}.")
        else:
            obs.append("`cep_prefixo`: todos os valores preenchidos têm 3 dígitos (lido como texto).")
        if str(df["cep_prefixo"].dtype).startswith(("int", "float")):
            obs.append(f"`cep_prefixo` é lido pelo pandas como número (`{df['cep_prefixo'].dtype}`): "
                       "prefixos com zero à esquerda (ex.: `012`) perdem o zero se não forem lidos como texto.")
    if nome == "uso_mensal.csv":
        mes = df["mes"].dropna().astype(str).str.strip()
        ruins = mes[~mes.str.fullmatch(r"\d{4}-\d{2}")]
        if len(ruins):
            ex = ", ".join(f"`{v}`" for v in ruins.value_counts().index[:8])
            div.append(f"`mes`: {fmt(len(ruins))} valores fora do formato AAAA-MM. Exemplos: {ex}.")
        bons = mes[mes.str.fullmatch(r"\d{4}-\d{2}")]
        if len(bons):
            obs.append(f"`mes`: de {bons.min()} a {bons.max()} ({bons.nunique()} meses distintos).")
            if bons.min() < "2025-01" or bons.max() > "2026-09":
                div.append(f"`mes`: faixa {bons.min()} a {bons.max()}; o dicionário diz janeiro de 2025 a setembro de 2026.")
    if nome == "campanha_ago26.csv":
        if {"grupo", "oferta"} <= set(df.columns):
            com_oferta = df[df["oferta"].notna()]["grupo"].value_counts()
            fora = com_oferta[com_oferta.index != "cupom"]
            if len(fora):
                div.append("`oferta` preenchida fora do grupo cupom: "
                           + ", ".join(f"`{g}` ({fmt(k)})" for g, k in fora.items()) + ".")
            cupom_sem = int(((df["grupo"] == "cupom") & df["oferta"].isna()).sum())
            if cupom_sem:
                div.append(f"`oferta`: {fmt(cupom_sem)} linhas do grupo cupom sem oferta.")
            ctrl_env = int(((df["grupo"] == "controle") & df["enviado_em"].notna()).sum())
            if ctrl_env:
                div.append(f"`enviado_em`: {fmt(ctrl_env)} linhas do grupo controle com data de envio "
                           "(o controle foi sorteado para não receber).")
            obs.append("Tamanho dos grupos: " + ", ".join(
                f"`{g}` {fmt(k)}" for g, k in df["grupo"].value_counts().items()) + ".")
    if nome == "pagamentos.csv" and "valor" in df.columns and not pd.api.types.is_numeric_dtype(df["valor"]):
        cont = df["valor"].astype(str).value_counts()
        nao_num = cont[pd.to_numeric(cont.index.to_series(), errors="coerce").isna().values]
        obs.append(f"`valor` é lido como texto (`{df['valor'].dtype}`), não como número. Valores encontrados: "
                   + ", ".join(f"`{v}` ({fmt(k)})" for v, k in cont.items()) + ".")
        if len(nao_num):
            div.append("`valor`: o dicionário diz \"valor cobrado em R$\", mas há valores que não são número: "
                       + ", ".join(f"`{v}` ({fmt(k)})" for v, k in nao_num.items()) + ".")
    if nome == "pesquisa_saida.csv" and "user_id" in df.columns:
        obs.append(f"{fmt(df['user_id'].nunique())} contas distintas (o dicionário cita 643 respostas de 641 contas).")

    # Contas que não existem em usuarios.csv
    if ids_usuarios is not None:
        for col in COLUNAS_CONTA:
            if col in df.columns and nome != "usuarios.csv":
                vals = df[col].dropna().astype(str).str.strip()
                vals = vals[vals != ""]
                orfas = vals[~vals.isin(ids_usuarios)]
                if len(orfas):
                    div.append(f"`{col}`: {fmt(len(orfas))} linhas ({fmt(orfas.nunique())} contas distintas) "
                               "com conta que não existe em usuarios.csv (dicionário: o user_id liga todos os arquivos).")
                else:
                    obs.append(f"`{col}`: todas as contas existem em usuarios.csv.")

    # Valores das colunas de texto com poucas categorias que o dicionário não lista
    for c in df.columns:
        s = df[c]
        if c in espec["categorias"] or not (pd.api.types.is_string_dtype(s) or s.dtype == object):
            continue
        if c in espec["datas"] or c == "valor":
            continue
        cont = s.dropna().astype(str).value_counts()
        if 0 < len(cont) <= 12:
            obs.append(f"`{c}` (dicionário não lista os valores): "
                       + ", ".join(f"`{v}` ({fmt(k)})" for v, k in cont.items()) + ".")

    resultado = dict(nome=nome, espec=espec, linhas=n, ncols=df.shape[1], colunas=linhas_col,
                     datas={c: {k: v for k, v in i.items() if k != "datas"} for c, i in info_datas.items()},
                     div=div, obs=obs)
    del df
    gc.collect()
    return resultado


CANAIS_FUSO = {
    # arquivo: (coluna do canal, valores de loja, valores de site)
    "eventos_assinatura.csv": ("canal_cobranca", ["app_store", "google_play"], ["web_cartao", "web_pix"]),
    "pagamentos.csv": ("metodo", ["app_store", "google_play"], ["cartao", "pix_automatico"]),
}


def fuso_por_canal(nome, df, div, obs):
    """Confere se "Z" (UTC) aparece só nas lojas e horário sem fuso só no site.

    Devolve True quando os dois formatos de data_hora são explicados por isso.
    """
    if nome not in CANAIS_FUSO or "data_hora" not in df.columns:
        return False
    col, lojas, site = CANAIS_FUSO[nome]
    z = df["data_hora"].astype(str).str.strip().str.endswith("Z")
    tab = pd.crosstab(df[col].fillna("(vazio)"), z.map({True: "termina em Z (UTC)", False: "sem Z"}))
    linhas_tab = [f"  | {col} | " + " | ".join(tab.columns) + " |", "  |---|" + "---|" * len(tab.columns)]
    for canal, row in tab.iterrows():
        linhas_tab.append(f"  | `{canal}` | " + " | ".join(fmt(int(v)) for v in row) + " |")
    fonte = ("dicionário, seção 06" if nome == "eventos_assinatura.csv"
             else "AGENTS.md; a seção 07 do dicionário não fala de fuso")
    obs.append(f"Fuso de `data_hora` por `{col}` (lojas em UTC com \"Z\", site em horário de Brasília — {fonte}):\n\n"
               + "\n".join(linhas_tab) + "\n")
    eh_loja, eh_site = df[col].isin(lojas), df[col].isin(site)
    loja_sem_z, site_com_z = int((eh_loja & ~z).sum()), int((eh_site & z).sum())
    outros = int((~eh_loja & ~eh_site).sum())
    if loja_sem_z:
        div.append(f"`data_hora`: {fmt(loja_sem_z)} linhas de loja sem \"Z\" (esperado UTC com \"Z\").")
    if site_com_z:
        div.append(f"`data_hora`: {fmt(site_com_z)} linhas do site com \"Z\" (esperado horário de Brasília).")
    explicado = not (loja_sem_z or site_com_z or outros)
    if explicado:
        obs.append("`data_hora` tem dois formatos (`AAAA-MM-DDTHH:MM:SSZ` e `AAAA-MM-DD HH:MM:SS`), e a divisão "
                   "coincide exatamente com loja × site. Não é divergência, mas os dois precisam ser "
                   "padronizados para o mesmo fuso antes de comparar horários.")
    return explicado


def le_png(caminho):
    with open(caminho, "rb") as f:
        cab = f.read(26)
    if cab[:8] != b"\x89PNG\r\n\x1a\n" or cab[12:16] != b"IHDR":
        return None
    largura, altura = struct.unpack(">II", cab[16:24])
    return largura, altura, cab[24], cab[25]


TIPOS_COR = {0: "tons de cinza", 2: "RGB", 3: "paleta", 4: "cinza + alfa", 6: "RGBA"}


def inventaria_heatmaps(ids_usuarios):
    base = BRUTOS / "heatmaps_90d"
    pastas = sorted(p for p in base.iterdir() if p.is_dir())
    div, obs, linhas = [], [], []
    for pasta in pastas:
        arquivos = [p for p in pasta.iterdir() if p.is_file()]
        ext = Counter(p.suffix.lower() for p in arquivos)
        formatos = Counter()
        nao_png = 0
        for p in arquivos:
            info = le_png(p)
            if info is None:
                nao_png += 1
            else:
                formatos[(info[0], info[1], info[2], TIPOS_COR.get(info[3], str(info[3])))] += 1
        nomes = [p.stem for p in arquivos]
        fora_padrao = [s for s in nomes if not re.fullmatch(r"u_[0-9a-f]{8}", s)]
        orfas = [s for s in nomes if ids_usuarios is not None and s not in ids_usuarios]
        esperado = HEATMAPS.get(pasta.name)
        linhas.append((pasta.name, len(arquivos), esperado, ext, formatos, nao_png))
        if esperado is None:
            div.append(f"Pasta `{pasta.name}/` não está no dicionário.")
        elif len(arquivos) != esperado:
            div.append(f"`{pasta.name}/`: {fmt(len(arquivos))} arquivos; dicionário diz {fmt(esperado)}.")
        if nao_png:
            div.append(f"`{pasta.name}/`: {fmt(nao_png)} arquivos que não são PNG pelo conteúdo.")
        if set(ext) != {".png"}:
            div.append(f"`{pasta.name}/`: extensões além de .png: {dict(ext)}.")
        if fora_padrao:
            div.append(f"`{pasta.name}/`: {fmt(len(fora_padrao))} nomes fora do padrão `<user_id>.png` "
                       f"(ex.: {', '.join(fora_padrao[:3])}).")
        if orfas:
            div.append(f"`{pasta.name}/`: {fmt(len(orfas))} imagens de contas que não existem em usuarios.csv.")
        elif ids_usuarios is not None:
            obs.append(f"`{pasta.name}/`: todos os nomes correspondem a contas de usuarios.csv.")
    faltando = [d for d in HEATMAPS if d not in {p.name for p in pastas}]
    for d in faltando:
        div.append(f"Pasta `{d}/` citada no dicionário não existe.")
    return dict(linhas=linhas, div=div, obs=obs)


def tabela_md(cabecalho, linhas):
    out = ["| " + " | ".join(cabecalho) + " |", "|" + "---|" * len(cabecalho)]
    out += ["| " + " | ".join(str(c) for c in l) + " |" for l in linhas]
    return "\n".join(out)


def escreve(resultados, heat):
    md = ["# Inventário de dados/brutos/", "",
          "Gerado por `src/inventario.py`. Só leitura: nenhum arquivo de `dados/brutos/` foi alterado.", "",
          "- **Tipos**: os que o pandas 3 atribui na leitura padrão (`read_csv` / `read_parquet` com pyarrow), "
          "sem conversão. Datas lidas de CSV aparecem como texto (`str`).",
          "- **Vazios**: nulos (`NaN`) + textos em branco (`\"\"` ou só espaços), contados à parte.",
          "- **Divergências**: só o que contradiz algo que `docs/dicionario_dados.md` afirma. "
          "O que o dicionário não especifica aparece como observação, não como divergência.",
          "- **Faixa de datas**: considera só a parte da data (AAAA-MM-DD). Valores em UTC (terminados em \"Z\") "
          "são levados para o horário de Brasília (UTC-3) antes; os demais ficam como vieram. "
          "Datas depois do corte (30/09/2026) contam como divergência em qualquer coluna de data, "
          "porque o dicionário diz que os dados vão até o corte.", "",
          "## Resumo", ""]
    resumo = []
    for r in resultados:
        e = r["espec"]
        ok = "✓" if r["linhas"] == e["linhas"] else "✗"
        resumo.append((f"`{r['nome']}`", e["secao"], fmt(r["linhas"]), fmt(e["linhas"]) + " " + ok,
                       r["ncols"], len(e["colunas"]), len(r["div"])))
    total_heat = sum(l[1] for l in heat["linhas"])
    resumo.append(("`heatmaps_90d/`", "14", fmt(total_heat) + " imagens",
                   " + ".join(fmt(v) for v in HEATMAPS.values()) + (" ✓" if not heat["div"] else ""),
                   "-", "-", len(heat["div"])))
    md.append(tabela_md(["Arquivo", "Seção", "Linhas", "Dicionário", "Colunas", "Colunas no dicionário",
                         "Divergências"], resumo))
    md += ["", "### Todas as divergências", ""]
    for r in resultados:
        for d in r["div"]:
            md.append(f"- **{r['nome']}**: {d}")
    for d in heat["div"]:
        md.append(f"- **heatmaps_90d/**: {d}")
    if not any(r["div"] for r in resultados) and not heat["div"]:
        md.append("Nenhuma divergência encontrada.")

    for r in resultados:
        e = r["espec"]
        n = r["linhas"]
        md += ["", f"## {r['nome']}", "",
               f"Seção {e['secao']} do dicionário · uma linha por {e['uma_linha_por']} · "
               f"**{fmt(n)} linhas × {r['ncols']} colunas** (dicionário: {fmt(e['linhas'])} linhas, "
               f"{len(e['colunas'])} colunas)", ""]
        linhas = []
        for c, tipo, nulos, brancos, distintos, ex in r["colunas"]:
            tot = nulos + brancos
            linhas.append((f"`{c}`" + ("" if c in e["colunas"] else " ⚠"), f"`{tipo}`", fmt(nulos), fmt(brancos),
                           f"{fmt(tot)} ({pct(tot, n)})", fmt(distintos), f"`{ex}`" if ex else ""))
        md.append(tabela_md(["Coluna", "Tipo (pandas)", "Nulos", "Em branco", "Vazios (total)", "Distintos",
                             "Exemplo"], linhas))
        if r["datas"]:
            md += ["", "**Formatos de data** (dígitos = 9, letras = a)", ""]
            linhas = []
            for c, info in r["datas"].items():
                for fmt_, k, ex in info["formatos"][:6]:
                    linhas.append((f"`{c}`", f"`{fmt_}`", fmt(k), f"`{ex}`"))
                if len(info["formatos"]) > 6:
                    resto = sum(k for _, k, _ in info["formatos"][6:])
                    linhas.append((f"`{c}`", f"outros {len(info['formatos']) - 6} formatos", fmt(resto), ""))
            md.append(tabela_md(["Coluna", "Formato", "Valores", "Exemplo"], linhas))
            md += [""]
            for c, info in r["datas"].items():
                if info["minimo"]:
                    md.append(f"- `{c}`: de {info['minimo']:%d/%m/%Y} a {info['maximo']:%d/%m/%Y}")
        md += ["", "**Divergências com o dicionário**", ""]
        md += [f"- {d}" for d in r["div"]] or ["- Nenhuma."]
        if r["obs"]:
            md += ["", "**Observações**", ""]
            md += [f"- {o}" for o in r["obs"]]

    md += ["", "## heatmaps_90d/", "",
           "Seção 14 do dicionário · uma imagem por assinante e data · "
           "o formato foi lido do cabeçalho de cada arquivo (assinatura PNG e bloco IHDR), sem abrir as imagens.", ""]
    linhas = []
    for pasta, qtd, esperado, ext, formatos, nao_png in heat["linhas"]:
        desc = "; ".join(f"{w}×{h} px, {bits} bits, {cor} ({fmt(k)})" for (w, h, bits, cor), k in formatos.most_common())
        linhas.append((f"`{pasta}/`", fmt(qtd), fmt(esperado) if esperado else "-",
                       ", ".join(f"{x} ({fmt(k)})" for x, k in ext.items()), desc, fmt(nao_png)))
    md.append(tabela_md(["Pasta", "Arquivos", "Dicionário", "Extensões", "Formato", "Não PNG"], linhas))
    md += ["", "**Divergências com o dicionário**", ""]
    md += [f"- {d}" for d in heat["div"]] or ["- Nenhuma."]
    if heat["obs"]:
        md += ["", "**Observações**", ""]
        md += [f"- {o}" for o in heat["obs"]]
    SAIDA.write_text("\n".join(md) + "\n", encoding="utf-8")


def main():
    ids = set(pd.read_csv(BRUTOS / "usuarios.csv", usecols=["user_id"], dtype=str)["user_id"].dropna())
    print(f"usuarios.csv: {fmt(len(ids))} user_id distintos carregados para checar contas")
    resultados = []
    for nome, espec in ESPEC.items():
        r = inventaria_tabela(nome, espec, ids)
        print(f"{nome}: {fmt(r['linhas'])} linhas x {r['ncols']} colunas | divergências: {len(r['div'])}")
        resultados.append(r)
    heat = inventaria_heatmaps(ids)
    for pasta, qtd, *_ in heat["linhas"]:
        print(f"heatmaps_90d/{pasta}: {fmt(qtd)} arquivos")
    print(f"heatmaps_90d: divergências: {len(heat['div'])}")
    escreve(resultados, heat)
    print(f"Gravado em {SAIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
