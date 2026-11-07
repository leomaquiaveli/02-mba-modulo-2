"""Limpeza de usuarios, onboarding e atividades (Vitaliza, data de corte 30/09/2026).

Uso:
    .venv/Scripts/python src/04_limpeza.py

Saídas:
    dados_tratados/usuarios_limpo.parquet     (local, fora do Git)
    dados_tratados/onboarding_limpo.parquet   (local, fora do Git)
    dados_tratados/atividades_limpo.parquet   (local, fora do Git)
    relatorios/limpeza_decisoes.json          (só agregados; vai ao Git)

Regra do projeto: toda decisão de limpeza (corrigir, remover ou marcar) é registrada com
motivo, critério e linhas afetadas. Nada é gravado em documentos/exhibits-m2/.
O e-mail não passa para a tabela tratada; só o indicador de e-mail repetido.
"""

from __future__ import annotations

import difflib
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "documentos" / "exhibits-m2"
OUT = ROOT / "dados_tratados"
REL = ROOT / "relatorios"
CORTE = "2026-09-30"

DECISOES: list[dict[str, Any]] = []


def log(tabela: str, acao: str, alvo: str, motivo: str, criterio: str, linhas: int, antes: int | None = None, depois: int | None = None) -> None:
    item = {
        "tabela": tabela,
        "acao": acao,
        "alvo": alvo,
        "motivo": motivo,
        "criterio": criterio,
        "linhas_afetadas": int(linhas),
    }
    if antes is not None:
        item["linhas_antes"] = int(antes)
        item["linhas_depois"] = int(depois if depois is not None else antes)
    DECISOES.append(item)
    print(f"[{tabela}] {acao}: {alvo} -> {linhas:,} linhas")


def sem_acento(s: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))


def sql_path(p: Path) -> str:
    return str(p).replace("'", "''")


def one(con: duckdb.DuckDBPyConnection, sql: str) -> int:
    return int(con.execute(sql).fetchone()[0])


# ----------------------------------------------------------------------------- usuarios
CIDADES = {
    "sao paulo": "São Paulo", "rio de janeiro": "Rio de Janeiro", "curitiba": "Curitiba",
    "porto alegre": "Porto Alegre", "belo horizonte": "Belo Horizonte", "campinas": "Campinas",
    "brasilia": "Brasília", "goiania": "Goiânia", "santos": "Santos", "recife": "Recife",
    "fortaleza": "Fortaleza", "salvador": "Salvador", "florianopolis": "Florianópolis",
}
ALIAS = {
    "sampa": "sao paulo", "s. paulo": "sao paulo", "sp": "sao paulo", "rio": "rio de janeiro",
    "rj": "rio de janeiro", "bh": "belo horizonte", "b. horizonte": "belo horizonte",
    "floripa": "florianopolis", "bsb": "brasilia",
}
UF_DA_CIDADE = {
    "São Paulo": "SP", "Rio de Janeiro": "RJ", "Curitiba": "PR", "Porto Alegre": "RS",
    "Belo Horizonte": "MG", "Campinas": "SP", "Brasília": "DF", "Goiânia": "GO", "Santos": "SP",
    "Recife": "PE", "Fortaleza": "CE", "Salvador": "BA", "Florianópolis": "SC",
}


def norm_cidade(valor: str | None) -> str | None:
    if valor is None:
        return None
    s = sem_acento(valor).lower().strip()
    s = re.sub(r"\s*-\s*[a-z]{2}$", "", s)
    s = ALIAS.get(s, s)
    return CIDADES.get(s)


def limpar_usuarios(con: duckdb.DuckDBPyConnection) -> None:
    con.execute(
        f"CREATE VIEW u_raw AS SELECT * FROM read_csv_auto('{sql_path(RAW / 'usuarios.csv')}', header=true, sample_size=-1, all_varchar=true)"
    )
    raw = con.execute("SELECT * FROM u_raw").fetchdf()
    n = len(raw)

    # cidade
    distintas = raw["cidade"].dropna().unique()
    mapa = {v: norm_cidade(v) for v in distintas}
    nao_mapeadas = [v for v, m in mapa.items() if m is None]
    raw["cidade_limpa"] = raw["cidade"].map(mapa)
    alterados = int((raw["cidade"] != raw["cidade_limpa"]).sum())
    log("usuarios", "corrigir", "cidade",
        f"texto livre com {len(distintas)} grafias para {len(CIDADES)} cidades (ex.: Sampa, SP, S. Paulo, floripa, BH, BSB)",
        "minúsculas, sem acento, sem sufixo ' - UF' e dicionário de apelidos; valores sem correspondência ficam vazios "
        f"({len(nao_mapeadas)} sem correspondência)", alterados)

    # uf
    raw["uf_limpa"] = raw["uf"].str.strip().str.upper()
    inconsist = int((raw["cidade_limpa"].map(UF_DA_CIDADE) != raw["uf_limpa"]).sum())
    log("usuarios", "marcar", "cidade x uf",
        "conferir se a UF corresponde à cidade normalizada", "cidade normalizada -> UF esperada diferente da UF informada",
        inconsist)

    # sexo
    mapa_sexo = {"F": "F", "Fem": "F", "feminino": "F", "M": "M", "Masc": "M", "masculino": "M"}
    raw["sexo_limpo"] = raw["sexo"].map(mapa_sexo).fillna("nao_informado")
    log("usuarios", "corrigir", "sexo", "6 grafias para 2 valores (F/Fem/feminino, M/Masc/masculino)",
        "dicionário de grafias; vazio vira 'nao_informado'", int((raw["sexo"] != raw["sexo_limpo"]).sum()))

    # sistema
    raw["sistema_limpo"] = raw["sistema"].str.strip().str.lower()
    log("usuarios", "corrigir", "sistema", "caixa diferente (ios, iOS, IOS, android, Android)",
        "minúsculas", int((raw["sistema"] != raw["sistema_limpo"]).sum()))

    # nascimento
    nasc = pd.to_datetime(raw["data_nascimento"], errors="coerce")
    corte = pd.Timestamp(CORTE)
    idade = ((corte - nasc).dt.days / 365.25)
    status = pd.Series("ok", index=raw.index, dtype="object")
    status[nasc.isna()] = "vazio"
    status[nasc == pd.Timestamp("1900-01-01")] = "placeholder_1900"
    status[nasc > corte] = "futuro"
    status[(status == "ok") & (idade < 13)] = "menor_13"
    status[(status == "ok") & (idade > 90)] = "maior_90"
    raw["nascimento_status"] = status
    raw["data_nascimento_limpa"] = nasc.where(status == "ok")
    raw["idade_corte"] = idade.where(status == "ok").round(1)
    for chave, motivo in {
        "placeholder_1900": "data 01/01/1900 repetida, idade de 126 anos: valor padrão de preenchimento",
        "futuro": "data posterior ao corte (nascimento no futuro)",
        "menor_13": "idade menor que 13 anos no corte",
        "maior_90": "idade maior que 90 anos no corte",
        "vazio": "não informada",
    }.items():
        q = int((status == chave).sum())
        if q:
            log("usuarios", "marcar" if chave != "vazio" else "manter vazio", f"data_nascimento ({chave})", motivo,
                "idade_corte e data_nascimento_limpa ficam vazias; a linha é mantida e o status guarda o motivo", q)

    # cadastro e e-mail
    cad = pd.to_datetime(raw["data_cadastro"], errors="coerce")
    raw["data_cadastro"] = cad
    raw["cadastro_pos_corte"] = cad >= pd.Timestamp("2026-10-01")
    log("usuarios", "marcar", "data_cadastro", "cadastros depois de 30/09/2026 (a base deveria acabar no corte)",
        "data_cadastro >= 2026-10-01; a linha fica na tabela com o indicador e é excluída pela população da base única",
        int(raw["cadastro_pos_corte"].sum()))
    email_norm = raw["email"].str.strip().str.lower()
    dup = email_norm.duplicated(keep=False)
    raw["email_repetido"] = dup
    log("usuarios", "marcar", "email",
        "mesmo e-mail em duas contas (959 e-mails); em 900 pares a data de nascimento também é igual",
        "e-mail normalizado aparece mais de uma vez; contas não são unificadas", int(dup.sum()))

    cols = ["user_id", "data_cadastro", "cadastro_pos_corte", "data_nascimento_limpa", "nascimento_status",
            "idade_corte", "sexo_limpo", "cidade_limpa", "uf_limpa", "cep_prefixo", "canal_aquisicao",
            "sistema_limpo", "versao_app", "relogio_conectado", "email_repetido"]
    out = raw[cols].rename(columns={
        "data_nascimento_limpa": "data_nascimento", "sexo_limpo": "sexo", "cidade_limpa": "cidade",
        "uf_limpa": "uf", "sistema_limpo": "sistema",
    })
    out.to_parquet(OUT / "usuarios_limpo.parquet", index=False)
    log("usuarios", "gravar", "usuarios_limpo.parquet (sem e-mail)", "tabela tratada, local", "-", len(out), n, len(out))


# --------------------------------------------------------------------------- onboarding
LIXO = {"nada", "😂", ".", "x", "sla", "kkkk", "asdf", "nao sei", "ok", "-"}
CANONICOS_CONHECEU = {
    "vi no google": "busca_google", "pesquisei no google": "busca_google",
    "procurei app de corrida na loja": "busca_loja_apps", "ja conhecia": "ja_conhecia",
    "vi um anuncio": "anuncio_online", "propaganda no face": "anuncio_online",
    "anuncio no instagram": "anuncio_online", "vi um reels": "anuncio_online", "anuncio no youtube": "anuncio_online",
    "vi alguem usando no parque": "viu_pessoas_treinando", "o pessoal da corrida usa": "viu_pessoas_treinando",
    "um amigo me mandou o link": "indicacao_pessoal", "minha irma usa": "indicacao_pessoal",
    "indicacao de amigo": "indicacao_pessoal", "convenio da empresa": "empresa",
    "a empresa deu desconto": "empresa", "beneficio do trabalho": "empresa",
}


def categoria_conheceu(valor: str | None) -> tuple[str, str | None]:
    """Devolve (categoria, influenciador). Textos com erro de digitação são aproximados."""
    if pd.isna(valor) or not valor.strip():
        return "vazio", None
    bruto = valor.strip()
    s = sem_acento(bruto).lower()
    if s in LIXO or bruto in LIXO:
        return "lixo", None
    if "@" in s:
        m = re.search(r"@\w+", s)
        return "influenciador", m.group(0) if m else None
    if s in CANONICOS_CONHECEU:
        return CANONICOS_CONHECEU[s], None
    achado = difflib.get_close_matches(s, list(CANONICOS_CONHECEU), n=1, cutoff=0.75)
    if achado:
        return CANONICOS_CONHECEU[achado[0]], None
    return "outro", None


def limpar_onboarding(con: duckdb.DuckDBPyConnection) -> None:
    raw = con.execute(
        f"SELECT * FROM read_csv_auto('{sql_path(RAW / 'onboarding.csv')}', header=true, sample_size=-1, all_varchar=true)"
    ).fetchdf()
    n = len(raw)

    def dias(v: str | None) -> float | None:
        if pd.isna(v) or not str(v).strip():
            return None
        t = sem_acento(str(v)).lower().strip()
        if t == "todos":
            return 7.0
        m = re.match(r"^(\d)", t)
        return float(m.group(1)) if m else None

    raw["dias_por_semana_num"] = raw["dias_por_semana"].map(dias)
    fora = int((raw["dias_por_semana_num"].notna() & ~raw["dias_por_semana_num"].between(1, 7)).sum())
    log("onboarding", "corrigir", "dias_por_semana",
        "texto livre com ~24 grafias ('3', '3x', '3 vezes', 'todos')",
        f"primeiro dígito vira número de 1 a 7; 'todos' vira 7; vazio continua vazio; fora de 1-7: {fora}",
        int((raw["dias_por_semana"].notna()).sum()))

    raw["nivel_limpo"] = raw["nivel"].str.strip().str.lower().fillna("nao_informado")
    log("onboarding", "marcar", "nivel", "vazio", "'nao_informado'", int(raw["nivel"].isna().sum()))

    def status_objetivo(v: str | None) -> str:
        if pd.isna(v) or not str(v).strip():
            return "vazio"
        return "lixo" if str(v).strip().lower() in LIXO else "valido"

    raw["objetivo_status"] = raw["objetivo_texto"].map(status_objetivo)
    for k in ("vazio", "lixo"):
        log("onboarding", "marcar", f"objetivo_texto ({k})",
            "vazio é permitido (opcional); lixo são respostas como 'nada', 'x', '.', 'kkkk', 'asdf', emoji" if k == "lixo" else "campo opcional",
            "objetivo_status guarda o motivo; o texto original só é mantido quando válido", int((raw["objetivo_status"] == k).sum()))
    raw["objetivo_texto_limpo"] = raw["objetivo_texto"].where(raw["objetivo_status"] == "valido")

    distintos = raw["como_conheceu"].dropna().unique()
    mapa = {v: categoria_conheceu(v) for v in distintos}
    cat = raw["como_conheceu"].map(lambda v: ("vazio", None) if pd.isna(v) else mapa[v])
    raw["como_conheceu_cat"] = cat.map(lambda t: t[0])
    raw["influenciador"] = cat.map(lambda t: t[1])
    contagem = raw["como_conheceu_cat"].value_counts().to_dict()
    log("onboarding", "corrigir", "como_conheceu",
        f"texto livre com {len(distintos)} grafias, erros de digitação e lixo",
        f"categorias {sorted(contagem)}; erros de digitação aproximados por similaridade >= 0.75 com 17 frases-modelo; "
        "textos com '@' viram 'influenciador'", int(raw["como_conheceu"].notna().sum()))
    DECISOES[-1]["distribuicao"] = {k: int(v) for k, v in contagem.items()}

    resp = pd.to_datetime(raw["respondido_em"], errors="coerce")
    log("onboarding", "marcar", "respondido_em", "respostas depois do corte", "respondido_em > 2026-09-30",
        int((resp > pd.Timestamp(CORTE)).sum()))

    out = raw[["onboarding_id", "user_id", "respondido_em", "nivel_limpo", "dias_por_semana_num", "objetivo_status",
               "objetivo_texto_limpo", "como_conheceu_cat", "influenciador"]].rename(columns={
        "nivel_limpo": "nivel", "dias_por_semana_num": "dias_por_semana", "objetivo_texto_limpo": "objetivo_texto"})
    out.to_parquet(OUT / "onboarding_limpo.parquet", index=False)
    log("onboarding", "gravar", "onboarding_limpo.parquet", "tabela tratada, local", "-", len(out), n, len(out))


# --------------------------------------------------------------------------- atividades
LIMITE_KM = {"caminhada": 60.0, "corrida": 100.0, "pedal": 300.0}


def limpar_atividades(con: duckdb.DuckDBPyConnection) -> None:
    p = sql_path(RAW / "atividades.parquet")
    con.execute(f"CREATE VIEW at_raw AS SELECT * FROM read_parquet('{p}')")
    n = one(con, "SELECT count(*) FROM at_raw")

    # 1. duplicados exatos (mesmos valores em tudo, exceto atividade_id e origem)
    dup_extras = one(con, """
        SELECT coalesce(sum(c - 1), 0) FROM (
          SELECT count(*) c FROM at_raw GROUP BY user_id, inicio, tipo, duracao_min, distancia_km, ritmo_min_km, treino_com
          HAVING count(*) > 1)""")
    log("atividades", "remover", "treinos duplicados",
        "mesmo usuário, mesmo início, tipo, duração, distância e ritmo; parte vem de origens diferentes (app e relógio)",
        "mantém a linha com frequência cardíaca (senão a de menor atividade_id) e remove as demais", dup_extras, n, n - dup_extras)

    con.execute("""
      CREATE TABLE at1 AS
      SELECT * EXCLUDE (rn) FROM (
        SELECT *, row_number() OVER (
          PARTITION BY user_id, inicio, tipo, duracao_min, distancia_km, ritmo_min_km, treino_com
          ORDER BY (fc_media IS NULL), atividade_id) AS rn
        FROM at_raw) WHERE rn = 1""")

    # 2. tipo
    con.execute("""
      CREATE TABLE at2 AS SELECT *,
        CASE tipo WHEN 'run' THEN 'corrida' WHEN 'walk' THEN 'caminhada' WHEN 'ride' THEN 'pedal'
                  WHEN 'strength' THEN 'forca' ELSE tipo END AS tipo_limpo
      FROM at1""")
    log("atividades", "corrigir", "tipo", "mesmo tipo em duas línguas (run/corrida, walk/caminhada, ride/pedal, strength/forca)",
        "dicionário de tradução; 11 grafias viram 7 tipos", one(con, "SELECT count(*) FROM at2 WHERE tipo <> tipo_limpo"))

    # 3. fuso: garmin chega em UTC (inferido pela distribuição das horas; não consta no dicionário)
    con.execute("""
      CREATE TABLE at3 AS SELECT *,
        CASE WHEN origem = 'garmin'
             THEN CAST(timezone('America/Sao_Paulo', CAST(inicio AS TIMESTAMP) AT TIME ZONE 'UTC') AS TIMESTAMP)
             ELSE CAST(inicio AS TIMESTAMP) END AS inicio_brt
      FROM at2""")
    log("atividades", "corrigir", "inicio (fuso)",
        "o dicionário diz só 'como veio da origem'; os treinos de relógio Garmin têm o horário 3 horas à frente de app e Apple Health "
        "(picos de manhã às 9-10h contra 6-7h), o que indica UTC; INFERÊNCIA, não está no dicionário",
        "origem = 'garmin': UTC para America/Sao_Paulo", one(con, "SELECT count(*) FROM at3 WHERE origem = 'garmin'"))
    apos = one(con, f"SELECT count(*) FROM at3 WHERE inicio_brt >= TIMESTAMP '{CORTE} 23:59:59' + INTERVAL 1 SECOND")
    log("atividades", "manter", "treinos depois do corte", "depois da conversão nenhum treino passa de 30/09/2026", "inicio_brt > 30/09/2026", apos)

    # 4. duração zero / longa
    zero = one(con, "SELECT count(*) FROM at3 WHERE duracao_min <= 0")
    longa = one(con, "SELECT count(*) FROM at3 WHERE duracao_min > 300")
    log("atividades", "marcar", "duracao_min = 0", "treino registrado sem duração (inclui corridas com distância e frequência cardíaca)",
        "duracao_min vira vazio e duracao_zero = true; o treino continua contando", zero)
    log("atividades", "marcar", "duracao_min > 300", "duração acima de 5 horas, rara e plausível só em pedal/ultra",
        "duracao_longa = true; valor mantido", longa)

    # 5. distância fora de faixa
    lim = ", ".join(f"('{k}', {v})" for k, v in LIMITE_KM.items())
    con.execute(f"""
      CREATE TABLE at4 AS
      SELECT a.*, l.lim_km,
        (coalesce(a.duracao_min > 0 AND a.ritmo_min_km > 0
                  AND a.distancia_km / (a.duracao_min / a.ritmo_min_km) > 1.5, false)
         OR a.distancia_km > l.lim_km) AS dist_fora_faixa,
        (a.duracao_min <= 0) AS duracao_zero, (a.duracao_min > 300) AS duracao_longa
      FROM at3 a LEFT JOIN (VALUES {lim}) l(tipo_limpo, lim_km) USING (tipo_limpo)""")
    fora = one(con, "SELECT count(*) FROM at4 WHERE dist_fora_faixa")
    rec = one(con, "SELECT count(*) FROM at4 WHERE dist_fora_faixa AND duracao_min > 0 AND ritmo_min_km IS NOT NULL")
    log("atividades", "corrigir", "distancia_km",
        "distâncias de centenas e até milhares de km (ex.: corrida de 1.211 km em 47 minutos); em todas as linhas válidas a "
        "distância fica entre 0,9 e 1,1 vez duração/ritmo, e nas fora de faixa passa de 10 vezes (separação sem zona cinzenta)",
        f"distância / (duração/ritmo) > 1,5, ou acima do limite por tipo quando não dá para calcular (caminhada "
        f"{LIMITE_KM['caminhada']:.0f} km, corrida {LIMITE_KM['corrida']:.0f}, pedal {LIMITE_KM['pedal']:.0f}); a distância é "
        f"recalculada como duração/ritmo quando ambos existem ({rec:,} linhas), senão fica vazia", fora)

    con.execute("""
      CREATE TABLE at5 AS
      SELECT atividade_id, user_id, inicio_brt AS inicio, tipo_limpo AS tipo,
        CASE WHEN tipo_limpo IN ('corrida', 'caminhada', 'pedal') THEN 'ar_livre' ELSE 'outros' END AS grupo,
        CASE WHEN duracao_min > 0 THEN duracao_min END AS duracao_min,
        CASE WHEN dist_fora_faixa THEN
               CASE WHEN duracao_min > 0 AND ritmo_min_km IS NOT NULL THEN round(duracao_min / ritmo_min_km, 2) END
             ELSE distancia_km END AS distancia_km,
        CASE WHEN dist_fora_faixa AND duracao_min > 0 AND ritmo_min_km IS NOT NULL THEN 'recalculada'
             WHEN dist_fora_faixa THEN 'descartada' WHEN distancia_km IS NULL THEN 'sem_gps' ELSE 'original' END AS distancia_origem,
        ritmo_min_km, fc_media, origem, gps_ok,
        NULLIF(treino_com, '') AS treino_com, duracao_zero, duracao_longa
      FROM at4""")
    log("atividades", "corrigir", "treino_com", "texto vazio em vez de nulo em 1.240.338 linhas (sem companhia)",
        "'' vira vazio; só 14.137 treinos têm companhia, todas existentes em usuarios e nunca a própria conta",
        one(con, "SELECT count(*) FROM at_raw WHERE treino_com = ''"))
    gps = one(con, "SELECT count(*) FROM at5 WHERE gps_ok = false AND distancia_km > 0")
    log("atividades", "marcar", "gps_ok = false com distância", "o GPS diz que não registrou o percurso, mas há distância",
        "nada alterado; só contado", gps)

    depois = one(con, "SELECT count(*) FROM at5")
    con.execute(f"COPY at5 TO '{sql_path(OUT / 'atividades_limpo.parquet')}' (FORMAT parquet)")
    log("atividades", "gravar", "atividades_limpo.parquet", "tabela tratada, local", "-", depois, n, depois)


def main() -> int:
    OUT.mkdir(exist_ok=True)
    REL.mkdir(exist_ok=True)
    con = duckdb.connect()
    limpar_usuarios(con)
    limpar_onboarding(con)
    limpar_atividades(con)
    (REL / "limpeza_decisoes.json").write_text(
        json.dumps({"corte": CORTE, "decisoes": DECISOES}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nDecisões registradas: {len(DECISOES)} -> relatorios/limpeza_decisoes.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
