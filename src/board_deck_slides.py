"""Frente 4 · Conteúdo dos 6 slides, montado a partir de relatorios/board_deck/numeros.json.

É a única fonte do deck: o HTML e o PPTX leem o slides.json gravado aqui.
Rodar depois de src/board_deck_numeros.py:

    .venv/Scripts/python.exe src/board_deck_slides.py
"""
import json
import re
from pathlib import Path

PASTA = Path(__file__).resolve().parents[1] / "relatorios" / "board_deck"
D = json.loads((PASTA / "numeros.json").read_text(encoding="utf-8"))
SEG = {s["segmento"]: s for s in D["segmentos"]}


def n(chave):
    return D["numeros"][chave]["valor"]


def br(v, casas=0):
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def efeito(segmento, desfecho):
    return [r for r in D["campanha"]["recortes_segmento"] if r["valor"] == segmento and r["desfecho"] == desfecho]


NOMES = {"saude_clinica": "saúde clínica", "bem_estar": "bem-estar", "desempenho": "desempenho",
         "peso_estetica": "peso e estética", "companhia": "companhia"}
SLIDES = []


# ---------- slide 2 · quem cancela
def slide2():
    regulares = [s for s in SEG if s.startswith("Regulares")]
    parados = ["Afastando-se", "Sem treino na janela"]
    pct_reg = sum(SEG[s]["pct_base"] for s in regulares)
    pct_par = sum(SEG[s]["pct_base"] for s in parados)
    saidas_par = sum(SEG[s]["saidas_esperadas_60d"] for s in parados) / n("modelo.saidas_esperadas") * 100

    ordem = ["Regulares do relógio", "Regulares do app · ar livre", "Regulares do app · indoor",
             "Recém-chegados em ritmo de subida", "Afastando-se", "Sem treino na janela"]
    como = {
        "Regulares do relógio": "Treinam muito e registram pelo relógio",
        "Regulares do app · ar livre": "Corrida, caminhada e pedal pelo app",
        "Regulares do app · indoor": "Força, funcional e yoga pelo app",
        "Recém-chegados em ritmo de subida": "Começaram há pouco, ritmo subindo",
        "Afastando-se": "Treinavam e estão parando",
        "Sem treino na janela": "Pagam sem treinar há 3 meses",
    }
    linhas = []
    for nome in ordem:
        s = SEG[nome]
        linhas.append([
            nome, f"{br(s['pagantes'])} ({br(s['pct_base'], 1)}%)", como[nome],
            f"{br(s['treinos_mes_mediana'], 1)} / {s['dias_desde_ult_treino_mediana']} d",
            f"{s['pct_anual']}% anual · {br(s['tempo_casa_mediano_meses'], 1)} m",
            f"{s['canal_aquisicao_principal'].replace('organico', 'orgânico')} {s['canal_aquisicao_pct']}% · "
            f"{NOMES[s['motivacao_principal']]}",
            f"{br(s['churn_real_60d_pct'], 1)}%",
            f"R$ {br(s['margem_mensal_em_risco'] / 1000, 1)} mil",
        ])

    fase3 = (PASTA.parent / "fase3_segmentos_resumo.md").read_text(encoding="utf-8")
    m = re.search(r"Entusiastas Oscilantes \(([\d.]+)\)\*\* \| \*\*(\d+)% em Regulares do relógio", fase3)
    assert m, "fase3: comparação com o A1 não encontrada"
    oscilantes_a1, pct_relogio_a1 = m[1], m[2]
    oscilantes = D["reconciliacao_setembro"]["limpo (fuso + duplicatas), usado pelo grupo"]["1 a 4"]

    sem = efeito("Sem treino na janela", "em saída")
    tratados = [r["tratado %"] for r in sem]
    afa = efeito("Afastando-se", "em saída")
    SLIDES.append({
        "n": 2,
        "pergunta": "Quem cancela: o que os dados dizem?",
        "titulo": f"{br(pct_reg)}% treinam com regularidade; o risco se concentra nos "
                  f"{br(pct_par)}% que estão parando ou pararam",
        "blocos": [
            {"tipo": "tabela",
             "cab": ["Segmento", "Pagantes", "Quem são", "Treinos/mês · último", "Plano · tempo de casa",
                     "Aquisição · objetivo*", "Churn 60 d", "Margem/mês em risco"],
             "linhas": linhas},
            {"tipo": "destaque", "titulo": "Não acordar: sem treino na janela",
             "texto": f"Na campanha sorteada de 10/08, quem recebeu mensagem saiu ou desligou a renovação em "
                      f"{br(min(tratados))}% a {br(max(tratados))}% dos casos, contra "
                      f"{br(sem[0]['controle %'])}% no controle. Em \"Afastando-se\" o sinal vai na mesma direção, "
                      f"mas o intervalo cruza zero ({br(afa[0]['controle %'])}% no controle). Os dois ficam fora "
                      f"da mensagem."},
            {"tipo": "destaque", "titulo": "O que mudou desde o Artefato 1",
             "texto": "Quatro grupos por regra viraram seis por K-Means, com treinos de todas as origens. O maior "
                      "grupo, \"Entusiastas Oscilantes\" "
                      f"({oscilantes_a1}), vinha de contar só o app: com o relógio, quem "
                      f"treinou 1 a 4 vezes em setembro são {br(oscilantes)}, e {pct_relogio_a1}% daquele grupo hoje é \"Regulares do "
                      "relógio\"."},
        ],
        "rodape": f"Os {br(pct_par)}% parados respondem por {br(saidas_par)}% das saídas esperadas em 60 dias. "
                  "* Motivação principal entre quem respondeu; a maioria não respondeu de forma útil. "
                  "Margem em risco: probabilidade de saída × margem líquida mensal (anuidade do site com a taxa "
                  "do canal é premissa do grupo). Segmentos são perfis típicos (silhueta baixa).",
        "fontes": ["Notebooks 01 a 05; relatorios/fase3_segmentos_resumo.md; Correção G04"],
    })
    SLIDES[-1]["anexo"] = {
        "titulo": "Três clientes reais da base (fila de 30/09)",
        "cab": ["Linha da fila", "Score 60 d", "Segmento", "Corte (top 10%)", "O que a Vitaliza faz"],
        "linhas": [[br(c["linha_da_fila"]), f"{br(c['score_60d_pct'], 1)}%", c["segmento"], c["corte"], c["acao"]]
                   for c in D["clientes"]],
        "nota": f"Corte: probabilidade a partir de {br(n('threshold.top10_corte'), 1)}%. "
                "Escolha por regra fixa: maior risco no braço com CS, risco mediano entre quem recebe só o desafio "
                "e maior risco entre os excluídos.",
    }


slide2()

# ---------- gravação
SLIDES.sort(key=lambda s: s["n"])
(PASTA / "slides.json").write_text(json.dumps(SLIDES, ensure_ascii=False, indent=1) + "\n",
                                   encoding="utf-8", newline="\n")


def tabela(cab, linhas):
    return ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)] + ["| " + " | ".join(l) + " |" for l in linhas]


md = ["# Prévia do texto dos slides", "", "Gerado por `src/board_deck_slides.py`. Não editar à mão.", ""]
for s in SLIDES:
    md += [f"## Slide {s['n']} · {s['pergunta']}", "", f"**{s['titulo']}**", ""]
    for b in s["blocos"]:
        if b["tipo"] == "tabela":
            md += tabela(b["cab"], b["linhas"]) + [""]
        elif b["tipo"] == "destaque":
            md += [f"**{b['titulo']}.** {b['texto']}", ""]
        elif b["tipo"] == "lista":
            md += [f"**{b['titulo']}**", ""] + [f"- {i}" for i in b["itens"]] + [""]
    md += [f"_{s['rodape']}_", "", "Fontes: " + "; ".join(s["fontes"]), ""]
    if "anexo" in s:
        a = s["anexo"]
        md += [f"### Anexo do slide {s['n']}: {a['titulo']}", ""] + tabela(a["cab"], a["linhas"]) + ["", a["nota"], ""]
(PASTA / "slides.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
print("\n".join(md))
