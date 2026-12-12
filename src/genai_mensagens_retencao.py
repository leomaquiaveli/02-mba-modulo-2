"""Fase 6. Apenas agregados saem da etapa de preparação. Sem disparo de CRM."""
import argparse
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "relatorios/exemplos_genai"
SCORE = "prob_churn_60d"
EXCLUIR = {"Sem treino na janela", "Afastando-se"}
# Hipóteses editoriais, não inferências causais nem textos de campanha.
HIPOTESES = {
    "Regulares do relógio": ("O valor do app pode passar despercebido no treino com relógio.",
                             "treinar com seu relógio no desafio do app"),
    "Regulares do app · ar livre": ("A rotina ao ar livre pode perder variedade.",
                                    "experimentar uma nova rota de caminhada ao ar livre no desafio"),
    "Regulares do app · indoor": ("A repetição pode reduzir o interesse nos treinos internos.",
                                  "variar a rotina com um treino em casa no desafio"),
    "Recém-chegados em ritmo de subida": ("O hábito pode ainda ser frágil.",
                                           "dar o primeiro passo para criar uma rotina no desafio"),
}
MEDIDAS = ["treinos_mes_media", "dias_desde_ult_treino", "pct_ar_livre",
           "pct_relogio", "sessoes_app_90d"]
MODELO = "Qwen2.5-1.5B-Instruct-Q4_K_M"
CAMPOS = {"push": 140, "assunto": 80, "email": 550}
VERSAO = "v4"
MINIMO = 20


def exigir(ok, motivo):
    if not ok:
        raise ValueError(motivo)


def ler():
    caminhos = ["dados/processados/segmentos_20260930.parquet",
                "saidas/scores_20260930.parquet", "saidas/fila_retencao_20260930.parquet"]
    cols = [MEDIDAS, [SCORE, "grupo"], [SCORE, "trilha", "carencia", "teste_alto_toque"]]
    return [pd.read_parquet(ROOT / p, columns=["user_id", "segmento", *c])
            for p, c in zip(caminhos, cols)]


def preparar(segmentos, scores, fila):
    for df in (segmentos, scores, fila):
        exigir(df.user_id.is_unique and df.user_id.notna().all(), "ID ausente ou duplicado")
        exigir(df.segmento.isin(EXCLUIR | set(HIPOTESES)).all(), "Segmento desconhecido")
    exigir(set(segmentos.segmento) == EXCLUIR | set(HIPOTESES), "Esperados seis segmentos")
    exigir(scores.grupo.notna().all() and scores[SCORE].between(0, 1).fillna(False).all(),
           "Grupo ou score inválido")
    exigir(set(segmentos.user_id) == set(scores.user_id), "Cobertura dos scores")
    base = segmentos.merge(scores, on=["user_id", "segmento"], validate="1:1")
    print(f"Segmentos {len(segmentos)} × scores {len(scores)} → {len(base)}")
    exigir(len(base) == len(scores), "Segmentos divergentes")
    b = base[base.grupo.str.startswith("B")]
    print(f"Grupo B {len(base)} → {len(b)}")
    f = b.merge(fila, on=["user_id", "segmento"], validate="1:1", suffixes=("", "_fila"))
    print(f"Grupo B {len(b)} × fila {len(fila)} → {len(f)}")
    exigir(len(f) == len(b) == len(fila) and np.allclose(f[SCORE], f[SCORE+"_fila"]),
           "Fila incompleta ou scores divergentes")
    exigir(f.carencia.isin([True, False]).all(), "Carência inválida")
    esperado = np.select([f.carencia.astype(bool), f.segmento.isin(EXCLUIR)],
                         ["pagamento", "sem contato"], default="desafio")
    controle = f.trilha.eq("sem mensagem (controle)").fillna(False)
    elegivel = esperado == "desafio"
    exigir((~controle | elegivel).all(), "Controle inelegível")
    esperado = np.where(controle, "sem mensagem (controle)", esperado)
    exigir(f.trilha.notna().all() and (f.trilha == esperado).all(), "Trilha incompatível")
    # Os dois cortes usam a base anterior à exclusão do controle sem mensagem.
    tamanho = round(.10 * elegivel.sum())
    exigir(controle.sum() == tamanho, "Controle sem mensagem incompatível com a fase 5")
    exigir(f.teste_alto_toque.isin(["cs", "controle", "fora"]).all(), "Braço inválido")
    alto = f.teste_alto_toque != "fora"
    exigir((f.loc[alto, "trilha"] == "desafio").all(), "CS fora do desafio")
    e = f[f.trilha == "desafio"].copy()
    exigir(np.isfinite(e[MEDIDAS].to_numpy(dtype=float)).all(), "Perfil incompleto")
    teste = e.teste_alto_toque != "fora"
    exigir(teste.sum() == tamanho and
           f.loc[alto, SCORE].min() >= f.loc[elegivel & ~alto, SCORE].max() and
           abs((e.teste_alto_toque == "cs").sum() - (e.teste_alto_toque == "controle").sum()) <= 1,
           "Corte ou braços de CS incompatíveis com a fase 5")
    print(f"Elegíveis {elegivel.sum()} · controle sem mensagem {controle.sum()}")
    print(f"Desafio {len(f)} → {len(e)} · A/B {len(e)} → {(~teste).sum()}")
    print(pd.crosstab(f.segmento, f.trilha).to_string())
    print("Corte observado de CS", e.loc[teste, SCORE].min())
    return e


def sortear(e, seed=42):
    x = e.sort_values("user_id").copy()
    x["braco"] = "padrao_cs"
    fora = x.teste_alto_toque == "fora"
    x.loc[fora, "faixa"] = pd.qcut(x.loc[fora, SCORE], 2, labels=["menor", "maior"])
    rng = np.random.default_rng(seed)
    for _, bloco in x[fora].groupby(["segmento", "faixa"], observed=True):
        ordem = rng.permutation(bloco.index)
        inicio = int(rng.integers(2))
        x.loc[ordem[inicio::2], "braco"] = "A"
        x.loc[ordem[1-inicio::2], "braco"] = "B"
    return x


def briefings(x):
    exigir((x.trilha == "desafio").all() and x.segmento.isin(HIPOTESES).all(),
           "Público proibido")
    comum = {"oferta": "desafio no app Vitaliza", "canais": ["push", "e-mail"]}
    yield dict(comum, variante="A + padrão CS", foco="participar do desafio no app Vitaliza",
               pessoas=int((x.braco != "B").sum()))
    grupos = x[x.braco == "B"].groupby("segmento", observed=True)
    exigir(set(grupos.groups) == set(HIPOTESES), "Tratamento incompleto")
    for nome, g in sorted(grupos, key=lambda par: -par[1][SCORE].mean()):
        exigir(len(g) >= MINIMO, "Grupo pequeno")
        hipotese, foco = HIPOTESES[nome]
        perfil = {k: round(float(g[k].median()), 2) for k in MEDIDAS}
        risco = float(g[SCORE].mean())
        tom = ("acolhedor, sem pressão, proponha um passo simples" if risco >= x[SCORE].median()
               else "animado, valorize a continuidade")
        yield dict(comum, variante="B", segmento=nome, pessoas=len(g), medianas=perfil,
                   risco_medio_60d=round(risco, 5), hipotese=hipotese, foco=foco, tom=tom)


PAUSA = "pausa_v2"
CANAIS_PAUSA = {"site": "tela do site ao desligar a renovação",
                "push": "push da loja antes de expirar a assinatura"}


def ler_pausa():
    campos = ["user_id", "grupo", "renov_desligada", "vence_na_janela",
              "segmento", "canal", SCORE]
    scores = pd.read_parquet(ROOT / "saidas/scores_20260930.parquet", columns=campos)
    r = pd.read_parquet(ROOT / "dados/processados/retratos_churn.parquet",
                        columns=["user_id", "retrato", "carencia_90d"])
    corte = r[r.retrato == "2026-09-30"]
    print(f"Retratos {len(r)} → setembro {len(corte)}")
    return scores, corte


def simular_pausa(scores, corte, seed=42):
    """Ensaio no retrato do grupo A. Não reconstrói eventos futuros."""
    for df in (scores, corte):
        exigir(df.user_id.is_unique and df.user_id.notna().all(), "ID inválido")
    exigir(scores.grupo.notna().all(), "Grupo ausente")
    a = scores[scores.grupo.str.startswith("A")].copy()
    print(f"Scores {len(scores)} → grupo A {len(a)}")
    exigir(a.renov_desligada.isin([1]).all() and a.vence_na_janela.isin([1]).all(),
           "Grupo A incompatível")
    x = a.merge(corte[["user_id", "carencia_90d"]], validate="1:1")
    print(f"Grupo A {len(a)} × retrato {len(corte)} → {len(x)}")
    exigir(len(x) == len(a) and x.carencia_90d.isin([0, 1]).all(), "Cobertura da carência")
    exigir(x.segmento.isin(EXCLUIR | set(HIPOTESES)).all(), "Segmento desconhecido")
    y = x[~x.segmento.isin(EXCLUIR)]
    z = y[y.carencia_90d == 0].sort_values("user_id").copy()
    print(f"Segmentos {len(x)} → {len(y)} · sem carência {len(y)} → {len(z)}")
    z["meio"] = z.canal.map({"web_pix": "site", "web_cartao": "site",
                             "google_play": "push", "app_store": "push"})
    exigir(z.meio.notna().all() and z[SCORE].between(0, 1).fillna(False).all(),
           "Canal ou score inválido")
    rng = np.random.default_rng(seed)
    z["oferta"] = "controle"
    for _, bloco in z.groupby("meio"):
        ordem = rng.permutation(bloco.index)
        z.loc[ordem[:len(bloco)//2], "oferta"] = "pausa"
    return z


def briefings_pausa(z):
    for meio, contexto in CANAIS_PAUSA.items():
        grupo = z[(z.meio == meio) & (z.oferta == "pausa")]
        exigir(len(grupo) >= MINIMO, "Tratamento pequeno para o briefing")
        exigir(grupo.segmento.isin(HIPOTESES).all() and grupo.carencia_90d.eq(0).all(),
               "Tratamento inelegível")
        yield dict(estrategia="pausa", meio=meio, contexto=contexto, pessoas=len(grupo),
                   risco_medio_60d=round(float(grupo[SCORE].mean()), 5),
                   hipotese="Uma interrupção temporária pode levar a desligar a renovação.")


def validar_pausa(m, meio):
    exigir(isinstance(m, dict) and set(m) == {meio}, "Canal incorreto")
    texto = m[meio]
    exigir(isinstance(texto, str) and 10 <= len(texto.strip()) <= 140, "Extensão inválida")
    exigir(texto.strip().endswith("?") and texto.count("?") == 1, "Esperada uma pergunta")
    exigir(re.search(r"assinatura", texto, re.I), "Falta assinatura")
    exigir(re.search(r"\bpaus(?:a|ar|e)\b", texto, re.I), "Falta pausa")
    exigir(not re.search(r"[@\d<>]|https?|www\.|cpf|risco|churn|cupom|desconto|desafio|"
                         r"ganh|grátis|gratuit|preço|prazo|garant|prêmio|custo|cobrança|"
                         r"segmento|user_id|pagamento|carência|sem perder|automatic|automát|"
                         r"querid|econom|minha|posso|obrigad|meu |nosso |sem pagar|financeir|\beu\b|"
                         r"dia[s]?\b|semanas?|meses|urgente|limitad|comunidade", texto, re.I),
           "Conteúdo não autorizado")


def prompt(b):
    if b.get("estrategia") == "pausa":
        contexto = CANAIS_PAUSA[b["meio"]]
        return (f"Contexto interno: {contexto}. Risco agregado {b['risco_medio_60d']:.5f}. "
                "Você é o app Vitaliza falando com o cliente. Em português brasileiro, faça uma única pergunta ao cliente sobre "
                "a opção de pausar a assinatura. Use as palavras pausar e assinatura. Use segunda pessoa, sem saudações. Respeite a decisão "
                "de cancelar. Não mencione risco, nomes, números, benefícios ou condições. "
                f"Responda em JSON com um único campo {b['meio']}.")
    # Hipóteses ficam no relatório para que o redator não as repita como diagnóstico.
    permitidos = ("oferta", "canais", "foco", "medianas", "risco_medio_60d", "tom")
    dados = {k: b[k] for k in permitidos if k in b}
    return ("Escreva em português do Brasil para o app Vitaliza. "
            "Briefing interno: " + json.dumps(dados, ensure_ascii=False, allow_nan=False)
            + ". Escreva um convite para " + b["foco"] + ". "
            "Crie um JSON com push de uma frase, assunto curto e email de duas frases. "
            "Use a palavra desafio no push e no email. Seja breve e natural. "
            "Não cite dados internos, prêmios, descontos, promessas, datas ou números.")


def validar(m, perfil=None):
    exigir(isinstance(m, dict) and m.keys() == CAMPOS.keys(), "Campos incorretos")
    for k, limite in CAMPOS.items():
        s = m[k]
        exigir(isinstance(s, str) and 4 <= len(s.strip()) <= limite, "Comprimento inválido")
        exigir(not re.search(r"[@\d<>]|https?|www\.|cpf|risco|churn|cupom|desconto|prêmio|"
                             r"ganh|camiseta|brinde|grátis|recompensa|promoção|convide|convidar|garant|assinante|segmento|user_id|pagamento|carência", s, re.I),
               "Revisar conteúdo")
    temas = {
        "Regulares do relógio": "relógio",
        "Regulares do app · ar livre": "rota|caminhada|ar livre",
        "Regulares do app · indoor": "casa|indoor",
        "Recém-chegados em ritmo de subida": "começ|passo|rotina|inici",
    }
    if perfil:
        exigir(re.search(temas[perfil], m["email"], re.I), "Falta tema do segmento")
    exigir(m["email"] != m["push"], "Canais repetidos")
    for k in ("push", "email"):
        exigir("desafio" in m[k].lower(), "Falta convite ao desafio")


def chamar(b, seed):
    campos = [b["meio"]] if b.get("estrategia") == "pausa" else list(CAMPOS)
    schema = {"type": "object", "properties": {k: {"type": "string"} for k in campos},
              "required": campos, "additionalProperties": False}
    req = {"model": MODELO, "messages": [{"role": "user", "content": prompt(b)}],
           "response_format": {"type": "json_object", "schema": schema},
           "seed": seed, "temperature": 0.4, "max_tokens": 300}
    url = "http://127.0.0.1:18087/v1/chat/completions"
    with urlopen(Request(url, json.dumps(req).encode(), {"Content-Type": "application/json"}),
                 timeout=180) as r:
        return json.load(r)


def custo(entrada, saida, tarifa_in, tarifa_out):
    exigir(entrada > 0 and saida > 0 and min(tarifa_in, tarifa_out) >= 0, "Uso inválido")
    return (entrada * tarifa_in + saida * tarifa_out) / 1_000_000


def gerar(briefs, destino, tarifas=(0., 0.), seed=42, versao=VERSAO):
    # O servidor local não cobra por token. Tarifas alternativas são cenários em R$/M.
    destino.mkdir(parents=True, exist_ok=True)
    arquivo = destino / "mensagens_geradas.json"
    exigir(not arquivo.exists(), "Arquive o lote anterior antes de gerar outro")
    registros, pecas = [], []
    for i, b in enumerate(briefs):
        pausa = b.get("estrategia") == "pausa"
        exigir(pausa == (versao == PAUSA), "Versão de prompt incompatível")
        perfil = b["meio"] if pausa else b.get("segmento", "Padrão")
        for tentativa in range(1, 9):
            s = seed + i * 10 + tentativa
            resposta = chamar(b, s)
            uso = resposta["usage"]
            tin, tout = uso["prompt_tokens"], uso["completion_tokens"]
            valor = custo(tin, tout, *tarifas)
            item = resposta["choices"][0]
            try:
                exigir(item["finish_reason"] == "stop", "Geração incompleta")
                m = json.loads(item["message"]["content"])
                if pausa:
                    validar_pausa(m, perfil)
                else:
                    validar(m, b.get("segmento"))
                exigir(all(m != p["mensagens"] for p in pecas), "Peça repetida")
                valido = True
            except ValueError as erro:
                print(i, tentativa, str(erro))
                valido = False
            registros.append(dict(perfil=perfil, tentativa=tentativa,
                                  seed=s, modelo=MODELO, prompt=versao, entrada=tin, saida=tout,
                                  tarifa_entrada_brl_m=tarifas[0], tarifa_saida_brl_m=tarifas[1],
                                  custo_brl=valor, valido=valido))
            pd.DataFrame(registros).to_csv(destino / "custos_geracao.csv", index=False)
            if valido:
                total = sum(r["custo_brl"] for r in registros[-tentativa:])
                pecas.append(dict(briefing=b, mensagens=m, custo_brl=total,
                                  brl_por_peca=total/(1 if pausa else 2), brl_por_destinatario=total/b["pessoas"]))
                print(perfil, m, flush=True)
                break
        else:
            raise ValueError("Limite de tentativas. Revisar prompt antes de repetir.")
    arquivo.write_text(
        json.dumps(dict(modelo=MODELO, prompt=versao, exemplos=pecas), ensure_ascii=False,
                   indent=2) + "\n", encoding="utf-8")


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--gerar", action="store_true", help="requer llama-server local")
    cli.add_argument("--pausa", action="store_true", help="simular a estratégia A")
    args = cli.parse_args()
    if args.pausa:
        z = simular_pausa(*ler_pausa())
        print(pd.crosstab(z.meio, z.oferta))
        briefs = list(briefings_pausa(z))
        print(json.dumps(briefs, ensure_ascii=False, indent=2))
        if args.gerar:
            gerar(briefs, ROOT / "dados/execucao" / PAUSA, versao=PAUSA)
        return
    x = sortear(preparar(*ler()))
    print(pd.crosstab(x.segmento, x.braco))
    briefs = list(briefings(x))
    print(json.dumps(briefs, ensure_ascii=False, indent=2))
    if args.gerar:
        gerar(briefs, ROOT / "dados/execucao" / f"genai_{VERSAO}_fase5")


if __name__ == "__main__":
    main()
