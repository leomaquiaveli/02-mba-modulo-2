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
             "texto": f"Na campanha sorteada de 10/08 (base inteira), quem recebeu mensagem saiu ou desligou a renovação em "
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
        "fontes": ["Segmentos: notebook 03; score: notebook 04; campanha: notebook 05 (recortes); "
                   "relatorios/fase3_segmentos_resumo.md; Correção G04"],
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


# ---------- slide 1 · diagnóstico
def slide1():
    perdas = n("base.perdas_mes_2026")
    pct_loja_saidas = n("base.saidas_loja") / n("base.saidas_jun_set") * 100
    reposicao = perdas * n("case.cac")
    SLIDES.append({
        "n": 1,
        "pergunta": "O que está acontecendo e por que agir agora?",
        "titulo": f"Perdemos {br(perdas)} assinantes por mês e {br(pct_loja_saidas)}% saem pela loja, "
                  f"sem passar por uma tela da Vitaliza",
        "blocos": [
            {"tipo": "numeros", "itens": [
                [f"{br(n('base.churn_2026'), 1)}%", f"churn mensal de jan. a set./2026 ({br(n('base.churn_2025'), 1)}% em 2025)"],
                [br(perdas), "assinaturas perdidas por mês em 2026"],
                [f"R$ {br(n('case.cac'))}", f"CAC para repor cada uma (R$ {br(reposicao / 1000)} mil por mês)"],
            ]},
            {"tipo": "lista", "titulo": "Por que agir agora", "itens": [
                f"O churn subiu em 2026, com pico de {br(n('base.pior_mes'), 1)}% em abril (setembro: {br(n('base.churn_set'), 1)}%), e nenhuma causa foi testada.",
                f"{br(n('base.saidas_loja'))} das {br(n('base.saidas_jun_set'))} saídas de jun. a set. foram pela loja: "
                f"a Vitaliza recebe avisos sem motivo e não vê a tela de cancelamento.",
                f"Só {br(n('case.pesquisa_respostas'))} responderam à pesquisa de saída, uma minoria que se escolheu sozinha.",
                "O Strava já vende personalização (análises por treino, em 2024) e anunciou a compra do Runna, de planos de corrida (2025).",
            ]},
            {"tipo": "destaque", "titulo": "A pergunta deste deck",
             "texto": f"Em quem agir, com qual mensagem e quanto isso rende, dentro de "
                      f"R$ {br(n('case.orcamento') / 1000)} mil por mês de CRM?"},
        ],
        "rodape": "Churn mensal = perdas no mês ÷ ativos no início do mês, sem contas de teste. "
                  "Reposição = perdas médias × CAC (conta do grupo).",
        "fontes": ["Enunciado do case; dados/brutos/assinaturas.csv; src/board_deck_numeros.py"],
    })


# ---------- slide 3 · as duas apostas
def slide3():
    fase4 = (PASTA.parent / "fase4_modelo_resumo.md").read_text(encoding="utf-8")
    assert "| AUC | 0,68 |" in fase4
    mil = lambda v: f"R$ {br(v / 1000, 1)} mil"
    SLIDES.append({
        "n": 3,
        "pergunta": "O que cada caminho entrega?",
        "titulo": "Agir no cancelamento pode render mais, mas nunca foi testado; agir antes alcança mais e já foi medido",
        "blocos": [
            {"tipo": "tabela",
             "cab": ["", "A · agir no cancelamento", "B · agir antes, pelo risco"],
             "linhas": [
                 ["Impacto em 60 dias",
                  f"{mil(n('apostas.a_receita_5'))} a {mil(n('apostas.a_receita_15'))}, se a pausa reverter 5 a 15 "
                  f"pontos a mais. Nunca testado.",
                  f"{mil(n('apostas.b_receita'))} com o desafio: no grupo B, {br(n('campanha_b.reducao'), 1)} pontos a menos de "
                  f"saída (IC {br(n('campanha_b.ic_inf'), 1)} a {br(n('campanha_b.ic_sup'), 1)})."],
                 ["Alcance",
                  f"{br(n('apostas.a_alcance'))} que desligam a renovação; só {br(n('apostas.a_alcance_site'))} "
                  f"passam por tela própria (site).",
                  f"{br(n('apostas.b_alcance'))} elegíveis com a renovação ligada."],
                 ["Risco",
                  "Chega a quem já decidiu. Na loja, só há o intervalo entre os dois avisos.",
                  "Contatar quem ficaria de qualquer jeito ou acordar quem estava parado. Modelo com poder "
                  "moderado (AUC 0,68)."],
                 ["Frente ao Strava",
                  "Defende a assinatura na saída, sem mudar o que o produto oferece.",
                  "Usa o desafio e o perfil de treino, o terreno da personalização."],
             ]},
            {"tipo": "destaque", "titulo": "O melhor argumento de cada lado",
             "texto": f"A: fala só com quem já deu o sinal, e empataria com B com reversão a mais de 10 pontos. "
                      f"B: chega aos 70% da loja antes da decisão e não exige desconto."},
        ],
        "rodape": "Receita preservada em 6 meses. Valor de B antes de separar o grupo de controle. "
                  "As taxas de reversão de A são hipóteses do grupo. A escolha está no slide 4.",
        "fontes": ["notebooks/05_campanha_e_roi.ipynb, célula 43; fase4_modelo_resumo.md; enunciado do case"],
    })




def confere(arquivo, *trechos):
    """Premissas e metas escritas no texto dos slides têm de estar no documento de origem."""
    t = (PASTA.parents[1] / arquivo).read_text(encoding="utf-8")
    for x in trechos:
        assert x in t, f"{arquivo} não contém {x!r}"


confere("relatorios/fase5_roi_resumo.md", "precisa reduzir a saída em 11 p.p.", "menos de 2 p.p.", "5 p.p. e 5% no realista",
        "controle sem mensagem")
confere("decisoes.md", "empate em +10 p.p.", "IA a US$ 2 e US$ 10 por milhão de tokens", "R$ 500 por mês de infraestrutura",
        "CS +5 p.p. e pausa +5%", "limite de 600 atendimentos do CS", "R$ 116 de IA")
confere("notebooks/05_campanha_e_roi.ipynb", "11% / 16% (base 13,7%)", "4 p.p.; alerta se < 2 p.p.")
confere("documentos/enunciado_e_guias/premissas.md", "R$ 18,00")

slide1()
slide3()
slide2()
# ---------- slide 4 · recomendação
def slide4():
    fase5 = (PASTA.parent / "fase5_roi_resumo.md").read_text(encoding="utf-8")
    assert "4,0% no controle; 1,1% a 2,1% com mensagem" in fase5
    mil = lambda v: f"R$ {br(v / 1000, 1)} mil"
    grupo_b = [r for r in D["campanha"]["geral"] if r["desfecho"] == "saiu" and r["braço"] == "desafio"]
    assert grupo_b, "campanha: resultado geral do desafio não encontrado"
    SLIDES.append({
        "n": 4,
        "pergunta": "O que vocês propõem?",
        "titulo": "Agir antes com o desafio, sem desconto, e testar no cancelamento antes de investir",
        "blocos": [
            {"tipo": "lista", "titulo": "Três argumentos", "itens": [
                f"No grupo B, o desafio baixou a saída de {br(n('campanha_b.controle'), 1)}% para "
                f"{br(n('campanha_b.desafio'), 1)}% no sorteio e custa só o envio: {mil(n('apostas.b_receita'))} "
                f"preservados em 6 meses.",
                f"Cupom não entra: no top 10% ele baixa o ganho de {mil(n('apostas.ganho_desafio_todos'))} para "
                f"{mil(n('apostas.ganho_cupom_top10'))}.",
                "Mensagem pode acordar quem estava parado: \"Sem treino na janela\" e \"Afastando-se\" ficam de fora.",
            ]},
            {"tipo": "tabela", "cab": ["Camada", "Quem", "O quê"], "linhas": [
                ["Base", f"{br(n('fila.elegiveis'))} elegíveis: {br(n('fila.trilha_desafio'))} recebem e "
                         f"{br(n('fila.trilha_sem_mensagem_controle_'))} ficam sem mensagem, para medir",
                 "Desafio por push e e-mail"],
                ["Alto toque (teste)", f"Risco a partir de {br(n('threshold.top10_corte'), 1)}% (top 10%): "
                                       f"{br(n('fila.teste_cs'))} com CS e {br(n('fila.teste_controle'))} em controle",
                 "Contato do CS"],
                ["Teste no cancelamento", "Quem desliga a renovação, metade em controle",
                 "Pausa na tela do site e push no intervalo da loja"],
                ["Fora", f"{br(n('fila.trilha_sem_contato'))} parados e {br(n('fila.trilha_pagamento'))} com "
                         f"cobrança recusada", "Nenhuma mensagem; os recusados vão para recuperação de pagamento"],
            ]},
            {"tipo": "destaque", "titulo": "Threshold e preço do erro",
             "texto": f"No top 10%, {br(n('threshold.top10_precisao'), 1)}% dos apontados saíram e o corte pegou "
                      f"{br(n('threshold.top10_recall'), 1)}% das saídas (controle de 31/07). Aceitamos deixar a maior "
                      f"parte das saídas fora do alto toque: o CS custa R$ 18 por contato e todos os elegíveis já "
                      f"recebem o desafio. O top 20% mediria melhor, mas passaria a capacidade do CS."},
            {"tipo": "destaque", "titulo": "A objeção mais forte: agir antes gasta contato com quem ficaria de qualquer jeito",
             "texto": "Sem oferta, o contato custa o envio. E esperar o cancelamento não se mostrou melhor: entre quem "
                      "já tinha desligado, 4,0% religaram no controle e 1,1% a 2,1% com mensagem."},
            {"tipo": "tabela", "cab": ["Marco (nov. e dez.)", "O que estará pronto"], "linhas": [
                ["Semana 2", "Base pontuada de novo, envios rodando, custo de IA medido; parar se os contatados desligarem mais"],
                ["Semana 6", "Leitura do teste de pausa; encerrar se não reverter mais que o controle"],
                ["Semana 8", "Saída do grupo B contra o controle e efeito do CS"],
                ["Semana 10", "Payback e decisão: manter, ajustar ou parar"],
            ]},
        ],
        "rodape": "O efeito do desafio é o medido numa campanha só (51 dias). CS e pausa são hipóteses em teste. "
                  "Recomendação proposta pela análise; a decisão é do grupo.",
        "fontes": ["notebooks/05_campanha_e_roi.ipynb (células 25, 29, 33, 40); relatorios/fase5_roi_resumo.md"],
    })


# ---------- slide 5 · plano, ROI e métricas
def slide5():
    mil = lambda v: f"R$ {br(v / 1000, 1)} mil"
    fase6 = (PASTA.parent / "fase6_genai_comunicacao.md").read_text(encoding="utf-8")
    revisada = re.search(r"\| Indoor \| ([^|]+) \| ([^|]+) \| ([^|]+) \|", fase6)
    assert revisada, "fase6: mensagem revisada de Indoor não encontrada"
    exemplos = json.loads((PASTA.parent / "exemplos_genai" / "mensagens_geradas.json").read_text(encoding="utf-8"))
    indoor = next(e for e in exemplos["exemplos"] if e["briefing"].get("segmento") == "Regulares do app · indoor")
    cliente = next(c for c in D["clientes"] if c["segmento"] == "Regulares do app · indoor")
    cen = ["pessimista", "realista", "otimista"]
    linha = lambda rot, chave, f: [rot] + [f(n(f"roi.{chave}_{c}")) for c in cen]
    SLIDES.append({
        "n": 5,
        "pergunta": "Quanto custa, quanto volta e como acompanhamos?",
        "titulo": f"Custa {mil(n('roi.custo_total_realista'))} em dois meses e preserva "
                  f"{mil(n('roi.receita_realista'))} no cenário realista; só o desafio já paga",
        "blocos": [
            {"tipo": "tabela",
             "cab": ["Segmento", "Sinal e gatilho", "Canal e oferta", "Resposta esperada"],
             "linhas": [
                 ["Recém-chegados", "Hábito frágil; renovação no prazo de 60 dias", "Push e e-mail: desafio, primeiro passo", "Até a semana 8"],
                 ["Regulares · ar livre", "Elegível do grupo B", "Push e e-mail: desafio, nova rota", "Até a semana 8"],
                 ["Regulares · indoor", "Elegível do grupo B", "Push e e-mail: desafio, variar o treino", "Até a semana 8"],
                 ["Regulares do relógio", "Elegível do grupo B", "Push e e-mail: desafio ligado ao relógio", "Até a semana 8"],
                 ["Top 10% de risco (qualquer um acima)", f"Risco a partir de {br(n('threshold.top10_corte'), 1)}%",
                  "CS (teste) além do desafio", "Semana 8"],
                 ["Desligou a renovação", "Aviso de renovação desligada", "Site: tela de pausa. Loja: push de pausa (teste)", "Semana 6"],
                 ["Afastando-se e Sem treino", "Parados", "Nenhuma mensagem; testar à parte depois", "-"],
             ]},
            {"tipo": "tabela", "cab": ["Novembro e dezembro"] + [c.capitalize() for c in cen], "linhas": [
                linha("Saídas evitadas", "saidas_evitadas", lambda v: br(v)),
                linha("Receita preservada (6 meses)", "receita", mil),
                linha("Custo total", "custo_total", mil),
                linha("Ganho líquido", "ganho", mil),
                linha("ROI (ganho ÷ custo)", "roi", lambda v: f"{br(v, 1)}x"),
                linha("Payback", "payback", lambda v: f"{br(v)} " + ("mês" if v == 1 else "meses")),
            ]},
            {"tipo": "destaque", "titulo": "Custo e orçamento (realista)",
             "texto": f"CS {mil(n('roi.custo_cs_realista'))}, infraestrutura {mil(n('roi.custo_infra_realista'))}, IA "
                      f"R$ {br(n('roi.custo_ia_realista'))} e envios R$ {br(n('roi.custo_envios_realista'))}: "
                      f"{mil(n('roi.custo_mes_realista'))} por mês, dentro de {mil(n('case.orcamento'))}. Só com o "
                      f"efeito medido o ganho é {mil(n('roi.so_desafio'))}; o plano se paga com o desafio a partir de "
                      f"{br(n('roi.break_even'), 1)}% de redução da saída. LTV em risco no grupo B elegível: "
                      f"{mil(n('roi.ltv_em_risco'))}."},
            {"tipo": "lista", "titulo": "Métricas e gatilhos", "itens": [
                "Saída do grupo B contra o controle: meta de 4 pontos; alerta abaixo de 2 (semana 8).",
                "Desligamento da renovação, contatados x controle: parar se os contatados desligarem mais (semanas 2 e 4).",
                "Reversão pela pausa: 5 pontos a mais; encerrar se não passar do controle (semana 6).",
                "Efeito do CS: precisa de 11 pontos para se pagar (semana 8).",
                "Churn do grupo B (mensal) e payback em até 2 meses; reavaliação do plano na semana 10.",
            ]},
            {"tipo": "destaque",
             "titulo": f"Mensagem do app para o cliente da linha {br(cliente['linha_da_fila'])} "
                       f"(Regulares indoor, score {br(cliente['score_60d_pct'], 1)}%)",
             "texto": f"Gerada (push): \"{indoor['mensagens']['push']}\" Revisada para uso (push): "
                      f"\"{revisada[1].strip()}\" E-mail: \"{revisada[3].strip()}\" O texto adaptado ou o padrão "
                      f"sai do sorteio do teste A/B; nada foi disparado."},
        ],
        "rodape": "Premissas do grupo: efeito do CS (+5 p.p.) e da pausa (+5 p.p.) no realista, IA a US$ 2 e US$ 10 "
                  "por milhão de tokens, R$ 500/mês de infraestrutura. A geração atual roda em modelo local, sem "
                  "tarifa; a premissa de R$ 116 fica até definir o modelo de produção. "
                  f"Alcance da pausa: a projeção de {br(n('apostas.a_alcance'))} inclui fluxo futuro; no retrato de 30/09, "
                  f"com as exclusões, são {br(n('genai.pausa_elegiveis'))} (critérios a alinhar). Planilha com fórmulas: "
                  "relatorios/fase5_roi.xlsx.",
        "fontes": ["notebooks/05_campanha_e_roi.ipynb (célula 49); notebooks/06 e relatorios/fase6_genai_comunicacao.md"],
    })


slide4()
slide5()

# ---------- slide 6 · riscos e plano B
def slide6():
    fase5 = (PASTA.parent / "fase5_roi_resumo.md").read_text(encoding="utf-8")
    assert "51 dias" in fase5 and "medida: 33%" in fase5
    mil = lambda v: f"R$ {br(v / 1000, 1)} mil"
    base = n("roi.ganho_realista")
    cai = lambda v: f"Ganho cai de {mil(base)} para {mil(v)}"
    SLIDES.append({
        "n": 6,
        "pergunta": "O que pode dar errado e qual é o plano B?",
        "titulo": f"Mesmo com metade do efeito do desafio, o plano ainda ganha "
                  f"{mil(n('sensibilidade.desafio_metade'))}",
        "blocos": [
            {"tipo": "tabela", "cab": ["Risco", "Impacto no ganho realista", "Sinal de alerta", "Plano B"], "linhas": [
                ["O desafio render menos que na campanha de agosto",
                 f"{cai(n('sensibilidade.desafio_ic_inferior'))} no limite inferior do intervalo",
                 "Semana 8: menos de 2 pontos contra o controle",
                 "Cortar o CS, manter o desafio (custo quase zero) e testar o texto adaptado"],
                ["A mensagem acordar quem ficaria",
                 f"Sem efeito do desafio, sobram {mil(n('roi.receita_cs_realista') + n('roi.receita_pausa_realista') - n('roi.custo_total_realista'))} "
                 f"(CS e pausa); efeito negativo daria prejuízo",
                 "Semanas 2 e 4: contatados desligam a renovação mais que o controle",
                 "Parar os envios do segmento afetado e ampliar a lista de exclusão"],
                ["A operação executar só parte da fila",
                 cai(n("sensibilidade.metade_fila")),
                 "Semana 2: envios abaixo do previsto",
                 "Priorizar do maior risco para o menor"],
                ["O modelo envelhecer (dado de 30/09)",
                 f"Com saída do grupo B entre 11% e 16%, o ganho vai de {mil(n('sensibilidade.saida_11'))} a "
                 f"{mil(n('sensibilidade.saida_16'))}",
                 "Saída do controle fora dessa faixa",
                 "Pontuar de novo antes de cada envio e recalibrar o nível"],
            ]},
            {"tipo": "destaque", "titulo": "A premissa mais frágil",
             "texto": f"O efeito do desafio vem de uma única campanha, de 51 dias. O plano se paga com ele a partir de "
                      f"{br(n('roi.break_even'), 1)}% de redução da saída (medido: 33%). CS e pausa sem efeito "
                      f"reduzem o ganho para {mil(n('roi.so_desafio'))}."},
            {"tipo": "destaque", "titulo": "Por que estes quatro",
             "texto": "São os que mudam a decisão ou o ganho. O preço da IA ficou de fora: dez vezes mais caro quase "
                      "não altera o resultado. LGPD e disponibilidade da pausa nas lojas são condições para lançar, a "
                      "conferir antes do primeiro envio."},
        ],
        "rodape": "Sensibilidade do cenário realista, uma premissa por vez. O controle de 10% sem mensagem é o que "
                  "permite ver os alertas.",
        "fontes": ["notebooks/05_campanha_e_roi.ipynb (célula 51); relatorios/fase5_roi_resumo.md"],
    })


slide6()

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
        elif b["tipo"] == "numeros":
            md += [f"- **{v}**: {t}" for v, t in b["itens"]] + [""]
        elif b["tipo"] == "lista":
            md += [f"**{b['titulo']}**", ""] + [f"- {i}" for i in b["itens"]] + [""]
    md += [f"_{s['rodape']}_", "", "Fontes: " + "; ".join(s["fontes"]), ""]
    if "anexo" in s:
        a = s["anexo"]
        md += [f"### Anexo do slide {s['n']}: {a['titulo']}", ""] + tabela(a["cab"], a["linhas"]) + ["", a["nota"], ""]
(PASTA / "slides.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
print("\n".join(md))
