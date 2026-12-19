import marimo

__generated_with = "0.26.1"

app = marimo.App(width="medium", app_title="Vitaliza · Retenção")


@app.cell
def _():
    import sys
    from pathlib import Path

    import marimo as mo
    import pandas as pd

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    import app_mensagem as am
    import app_modelo as md

    return am, md, mo, pd


@app.cell
def _(md, mo, pd):
    try:
        retratos = md.carregar()
        fila_b = pd.read_parquet(md.RAIZ / "saidas/fila_retencao_20260930.parquet").set_index("user_id")
    except FileNotFoundError as erro:
        mo.stop(True, mo.callout(mo.md(f"**Dados não encontrados.** {erro}"), kind="danger"))
    with mo.status.spinner("Treinando o modelo de churn…"):
        modelo = md.treinar(retratos)
        clientes = retratos[retratos.retrato == md.CORTE].copy()
        clientes["risco"] = md.pontuar(modelo, clientes)
        clientes = clientes.sort_values(["risco", "user_id"], ascending=[False, True]).reset_index(drop=True)
        clientes["numero"] = clientes.index + 1
        validacao = md.validar_modelo(retratos)
    return clientes, fila_b, modelo, validacao


@app.cell
def _(mo):
    situacao = mo.ui.dropdown(
        options={"Ainda renova e vence até 29/11 (prevenir)": "B",
                 "Já desligou a renovação (recuperar)": "A",
                 "Só renova depois de 29/11": "C"},
        value="Ainda renova e vence até 29/11 (prevenir)", label="Situação")
    return (situacao,)


@app.cell
def _(clientes, mo, situacao):
    segmento = mo.ui.dropdown(
        options=["Todos"] + sorted(clientes[clientes.grupo == situacao.value].segmento.unique()),
        value="Todos", label="Segmento")
    return (segmento,)


@app.cell
def _(am, clientes, fila_b, mo, segmento, situacao):
    lista = clientes[clientes.grupo == situacao.value]
    if segmento.value != "Todos":
        lista = lista[lista.segmento == segmento.value]
    inicial = am.primeiro_com_mensagem(lista, fila_b)
    posicao = mo.ui.number(start=1, stop=len(lista), step=1, value=inicial,
                           label=f"Cliente (1 = maior risco, de {len(lista)})")
    return lista, posicao


@app.cell
def _(am, fila_b, lista, mo, posicao):
    cliente = lista.iloc[[int(posicao.value or 1) - 1]]
    c = cliente.iloc[0]
    linha_fila = fila_b.loc[c.user_id] if c.user_id in fila_b.index else None
    decisao = am.decidir(c, linha_fila)
    gerar_botao = mo.ui.run_button(label="Gerar mensagem com IA",
                                   disabled=decisao["mensagem"] is None or am.provedor() is None)
    return c, cliente, decisao, gerar_botao


@app.cell
def _(am, c, clientes, cliente, decisao, gerar_botao, md, mo, modelo, posicao, segmento, situacao):
    nivel = "alto" if c.risco >= 0.218 else ("médio" if c.risco >= 0.10 else "baixo")
    cartoes = mo.hstack([
        mo.stat(f"{c.risco:.1%}".replace(".", ","), label="Risco de sair em 60 dias", caption=f"risco {nivel}", bordered=True),
        mo.stat(c.segmento, label="Segmento", bordered=True),
        mo.stat("anual" if c.anual else "mensal", label="Plano",
                caption=f"{int(c.tempo_casa_meses)} meses de casa", bordered=True),
    ], widths="equal")
    if c.grupo == "B":
        porque = mo.vstack([mo.md("### Por que este risco"),
                            mo.ui.table(md.explicar(modelo, cliente, clientes[clientes.grupo == "B"]),
                                        selection=None, show_column_summaries=False)])
    else:
        porque = mo.md("### Por que este risco\nNesta situação o risco vem da **regra do contrato** "
                       "(taxa histórica do grupo), não do modelo.")
    acao = mo.callout(mo.md(f"### {decisao['acao']}\n{decisao['motivo']}"),
                      kind="success" if decisao["mensagem"] else "warn")
    provedor = am.provedor()
    if decisao["mensagem"] is None:
        texto = mo.md("")
    else:
        dados_prompt = am.briefing(c, c.risco, decisao)
        ver = mo.accordion({"O que é enviado à IA": mo.ui.text_area(value=am.prompt(dados_prompt, decisao["mensagem"]), disabled=True, full_width=True, rows=12)})
        def quadro(mensagens, nota):
            corpo = "\n\n".join(f"**{k.capitalize()}:** {v}" for k, v in mensagens.items())
            return mo.callout(mo.md(f"{corpo}\n\n*{nota} Rascunho: precisa de revisão humana antes do envio.*"), kind="info")

        salva = am.gravada(dados_prompt, decisao["mensagem"])
        gravado = [mo.md("**Mensagem gravada para este pedido** (não foi gerada agora)."),
                   quadro(salva, "Escrita pelo Claude Sonnet 5.5 em 18/12/2026, fora da API.")] if salva else []
        if provedor is None:
            aviso = mo.callout(mo.md("Sem chave de IA no `.env`: não dá para gerar na hora (veja o README do app)."
                                     + ("" if salva else " Não há mensagem gravada para este cliente; "
                                        "o cliente que abre em cada segmento tem uma.")), kind="warn")
            resultado = mo.vstack([aviso, *gravado])
        elif not gerar_botao.value:
            resultado = mo.md(f"Modelo de linguagem: `{provedor['modelo']}` ({provedor['nome']}).")
        else:
            with mo.status.spinner("Escrevendo…"):
                r = am.gerar(dados_prompt, decisao["mensagem"], provedor)
            if r["mensagens"]:
                resultado = quadro(r["mensagens"], "Gerada agora.")
            else:
                falha = mo.callout(mo.md(r["erro"] + "\n\n" + "\n".join(f"- {x}" for x in r["recusas"])), kind="danger")
                resultado = mo.vstack([falha, *gravado])
        texto = mo.vstack([mo.md("### Mensagem de retenção"), gerar_botao, resultado, ver])
    aba_cliente = mo.vstack([mo.hstack([situacao, segmento, posicao], justify="start", wrap=True),
                             cartoes, acao, porque, texto])
    return (aba_cliente,)


@app.cell
def _(mo):
    fracao = mo.ui.slider(start=5, stop=50, step=5, value=10, show_value=True,
                          label="Contatar os X% de maior risco")
    return (fracao,)


@app.cell
def _(fracao, md, mo, pd, validacao):
    m = md.matriz_de_confusao(validacao, fracao.value / 100)
    matriz = pd.DataFrame({"": ["Saiu", "Ficou"], "Contatado": [m["vp"], m["fp"]], "Não contatado": [m["fn"], m["vn"]]})
    aba_modelo = mo.vstack([
        mo.md("### O modelo acerta?\nRegressão logística treinada com março a maio e testada em 31/07, "
              "no grupo que ainda renova (inteiro). Mova o controle para ver o custo de cada erro. "
              "A fase 5 reporta 27,5% e 21,6% a 10% porque mede só entre os elegíveis."),
        fracao,
        mo.hstack([
            mo.stat(f"{validacao['auc']:.2f}".replace(".", ","), label="AUC", bordered=True),
            mo.stat(f"{m['precisao']:.1%}".replace(".", ","), label="Precisão", caption="dos contatados, saíram", bordered=True),
            mo.stat(f"{m['recall']:.1%}".replace(".", ","), label="Recall", caption="das saídas, alcançadas", bordered=True),
        ], widths="equal"),
        mo.md("### Matriz de confusão"), mo.ui.table(matriz, selection=None, show_column_summaries=False),
        mo.md(f"**Os dois erros:** {m['fn']} pessoas saíram sem contato (receita perdida) e {m['fp']} "
              "foram contatadas e ficariam de qualquer jeito (custo sem retorno e risco de incomodar)."),
        mo.md("### Onde o modelo erra, por segmento\n**Perdidas:** saíram sem contato. **À toa:** contatadas que ficariam."), mo.ui.table(m["erros"], selection=None, show_column_summaries=False),
        mo.md("### O que mais pesa na previsão"), mo.ui.table(validacao["importancia"], selection=None, show_column_summaries=False),
    ])
    return (aba_modelo,)


@app.cell
def _(aba_cliente, aba_modelo, mo):
    mo.vstack([
        mo.md("# Vitaliza · Quem vai sair e o que fazer\nRetrato de 30/09/2026. Previsão até 29/11/2026. "
              "Nenhuma mensagem é enviada por este app."),
        mo.ui.tabs({"Cliente": aba_cliente, "Qualidade do modelo": aba_modelo}),
    ])
    return


if __name__ == "__main__":
    app.run()
