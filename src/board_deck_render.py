"""Frente 4 · Gera o Board Deck em HTML e PPTX a partir de relatorios/board_deck/slides.json.

As duas versões usam as mesmas caixas (posição e tamanho numa tela de 1280 x 720), para não divergirem.
Rodar depois de src/board_deck_slides.py:

    .venv/Scripts/python.exe src/board_deck_render.py
"""
import html
import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Emu, Pt

PASTA = Path(__file__).resolve().parents[1] / "relatorios" / "board_deck"
S = {s["n"]: s for s in json.loads((PASTA / "slides.json").read_text(encoding="utf-8"))}

L, A = 1280, 720
TINTA, ACENTO, CLARO, CINZA, BRANCO, LINHA = "10243E", "C2410C", "F1F4F8", "5B6675", "FFFFFF", "D5DCE5"


def bloco(n, i):
    return S[n]["blocos"][i]


def colunas(tab, idx, cab=None):
    return {"tipo": "tabela", "cab": cab or [tab["cab"][i] for i in idx],
            "linhas": [[l[i] for i in idx] for l in tab["linhas"]]}


# ---------- composição: (bloco, x, y, largura, altura, fonte, frações das colunas)
def slide(pergunta, titulo, caixas, rodape, fontes, selo):
    return {"pergunta": pergunta, "titulo": titulo, "caixas": caixas, "rodape": rodape,
            "fontes": fontes, "selo": selo}


def principal(n, caixas, rodape=None):
    s = S[n]
    return slide(s["pergunta"], s["titulo"], caixas, rodape or s["rodape"], s["fontes"], f"{n} / 6")


def montar():
    t2 = bloco(2, 0)
    anexo = S[2]["anexo"]
    msg = bloco(5, 4)
    return [
        principal(1, [
            (bloco(1, 0), 48, 150, 1184, 130, 40, None),
            (bloco(1, 1), 48, 312, 1184, 240, 18, None),
            (bloco(1, 2), 48, 566, 1184, 80, 19, None),
        ]),
        principal(2, [
            (colunas(t2, [0, 1, 2, 4, 6, 7]), 48, 140, 1184, 300, 14, [.24, .13, .27, .16, .09, .11]),
            (bloco(2, 1), 48, 458, 582, 170, 14, None),
            (bloco(2, 2), 650, 458, 582, 170, 14, None),
        ], "Os segmentos parados (Afastando-se e Sem treino) concentram 36% das saídas esperadas em 60 dias. "
           "Margem em risco: probabilidade de saída × margem líquida mensal. Perfis típicos, com fronteiras difusas."),
        principal(3, [
            (bloco(3, 0), 48, 150, 1184, 350, 16, [.16, .42, .42]),
            (bloco(3, 1), 48, 525, 1184, 95, 16, None),
        ]),
        principal(4, [
            (bloco(4, 0), 48, 136, 600, 178, 14, None),
            (bloco(4, 1), 668, 136, 564, 250, 12.5, [.22, .42, .36]),
            (bloco(4, 2), 48, 324, 600, 130, 13.5, None),
            (bloco(4, 3), 48, 466, 600, 110, 13.5, None),
            (bloco(4, 4), 668, 406, 564, 220, 12.5, [.2, .8]),
        ]),
        principal(5, [
            (bloco(5, 0), 48, 136, 668, 330, 12, [.23, .25, .34, .18]),
            (bloco(5, 1), 736, 136, 496, 238, 13, [.4, .2, .2, .2]),
            (bloco(5, 2), 736, 388, 496, 128, 12.5, None),
            (bloco(5, 3), 48, 480, 668, 150, 12.5, None),
        ], "Efeitos do CS e da pausa (+5 p.p. no realista), preço da IA e infraestrutura são premissas do grupo. "
           "Planilha com fórmulas: relatorios/fase5_roi.xlsx. Mensagem gerada pelo app no anexo 2."),
        principal(6, [
            (bloco(6, 0), 48, 140, 1184, 330, 14, [.22, .26, .22, .30]),
            (bloco(6, 1), 48, 494, 582, 130, 14.5, None),
            (bloco(6, 2), 650, 494, 582, 130, 14.5, None),
        ]),
        slide("Anexo 1 · Segmentos", "Como cada segmento treina, por onde chegou e o que declarou querer",
              [(colunas(t2, [0, 1, 3, 4, 5, 6]), 48, 150, 1184, 330, 14, [.25, .14, .15, .17, .21, .08])],
              "* Motivação principal entre quem respondeu; a maioria não respondeu de forma útil. Último = dias desde o "
              "último treino (mediana). Segmentos são perfis típicos, com silhueta baixa.", S[2]["fontes"], "anexo"),
        slide("Anexo 2 · Clientes e mensagem", "Três clientes reais da base e a mensagem gerada para um deles",
              [({"tipo": "tabela", "cab": anexo["cab"], "linhas": anexo["linhas"]}, 48, 150, 1184, 170, 15,
                [.1, .1, .25, .22, .33]),
               (msg, 48, 380, 1184, 170, 17, None)],
              anexo["nota"] + " Alcance da pausa: " + S[5]["rodape"].split("Alcance da pausa: ")[1].split(" Planilha")[0],
              ["saidas/fila_retencao_20260930.parquet; relatorios/fase6_genai_comunicacao.md"], "anexo"),
    ]


DECK = montar()


# ---------- HTML
def html_bloco(b, f, fr):
    e = html.escape
    if b["tipo"] == "tabela":
        cols = "".join(f'<col style="width:{p * 100:.1f}%">' for p in fr)
        cab = "".join(f"<th>{e(c)}</th>" for c in b["cab"])
        linhas = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in l) + "</tr>" for l in b["linhas"])
        return f"<table><colgroup>{cols}</colgroup><thead><tr>{cab}</tr></thead><tbody>{linhas}</tbody></table>"
    if b["tipo"] == "numeros":
        return '<div class="numeros">' + "".join(
            f'<div class="num"><b>{e(v)}</b><span>{e(t)}</span></div>' for v, t in b["itens"]) + "</div>"
    if b["tipo"] == "lista":
        return f'<h3>{e(b["titulo"])}</h3><ul>' + "".join(f"<li>{e(i)}</li>" for i in b["itens"]) + "</ul>"
    return f'<div class="destaque"><h3>{e(b["titulo"])}</h3><p>{e(b["texto"])}</p></div>'


def gerar_html():
    partes = []
    for k, s in enumerate(DECK, 1):
        caixas = "".join(
            f'<div class="caixa" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{f}px">'
            f"{html_bloco(b, f, fr)}</div>" for b, x, y, w, h, f, fr in s["caixas"])
        partes.append(
            f'<section id="s{k}"><header><span>{html.escape(s["pergunta"])}</span><em>{s["selo"]}</em></header>'
            f'<h1>{html.escape(s["titulo"])}</h1>{caixas}'
            f'<footer><p>{html.escape(s["rodape"])}</p><p>Fontes: {html.escape("; ".join(s["fontes"]))}</p></footer>'
            f"</section>")
    css = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#222;font-family:'Segoe UI',Calibri,Arial,sans-serif;color:#{TINTA}}}
.palco{{width:100%;overflow:hidden;margin:0 auto 16px}}
section{{position:relative;width:{L}px;height:{A}px;background:#{BRANCO};transform-origin:top left;overflow:hidden}}
header{{position:absolute;left:48px;right:48px;top:22px;display:flex;justify-content:space-between;
 font-size:14px;color:#{ACENTO};font-weight:600}}
header em{{font-style:normal;color:#{CINZA}}}
h1{{position:absolute;left:48px;top:46px;width:1184px;height:76px;font-size:27px;line-height:1.25;
 display:flex;align-items:center}}
.caixa{{position:absolute;line-height:1.3}}
table{{width:100%;border-collapse:collapse;table-layout:fixed}}
th{{background:#{TINTA};color:#{BRANCO};text-align:left;padding:5px 8px;font-weight:600}}
td{{padding:5px 8px;border-bottom:1px solid #{LINHA};vertical-align:top}}
tbody tr:nth-child(even){{background:#{CLARO}}}
h3{{font-size:1.08em;margin-bottom:4px}}
ul{{padding-left:1.2em}} li{{margin-bottom:.35em}}
.destaque{{background:#{CLARO};border-left:5px solid #{ACENTO};padding:9px 14px;height:100%}}
.numeros{{display:flex;gap:20px;height:100%}}
.num{{flex:1;background:#{CLARO};border-top:5px solid #{ACENTO};padding:12px 18px}}
.num b{{display:block;font-size:1.25em;line-height:1.2}} .num span{{font-size:16px;color:#{CINZA}}}
footer{{position:absolute;left:48px;right:48px;bottom:14px;font-size:11px;color:#{CINZA};line-height:1.35}}
@media print{{body{{background:none}} @page{{size:{L}px {A}px;margin:0}}
 .palco{{margin:0;height:{A}px!important;page-break-after:always}} section{{transform:none!important}}}}
"""
    js = """
const palcos=[...document.querySelectorAll('.palco')];
function ajustar(){for(const p of palcos){const s=p.firstElementChild,k=p.clientWidth/1280;
 s.style.transform=`scale(${k})`;p.style.height=720*k+'px';}}
addEventListener('resize',ajustar);ajustar();
addEventListener('keydown',e=>{const d={ArrowRight:1,PageDown:1,ArrowLeft:-1,PageUp:-1}[e.key];if(!d)return;
 const i=palcos.findIndex(p=>p.getBoundingClientRect().bottom>60);
 palcos[Math.max(0,Math.min(palcos.length-1,i+d))].scrollIntoView();e.preventDefault();});
"""
    corpo = "".join(f'<div class="palco">{p}</div>' for p in partes)
    (PASTA / "deck.html").write_text(
        '<!DOCTYPE html>\n<html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>Vitaliza · Board Recommendation Deck · Grupo 04</title><style>{css}</style></head>"
        f"<body>{corpo}<script>{js}</script></body></html>\n", encoding="utf-8", newline="\n")


# ---------- PPTX
def px(v):
    return Emu(int(v * 9525))


def cor(h):
    return RGBColor.from_string(h)


def texto(forma_ou_celula, paragrafos, margem=(0, 0, 0, 0), topo=True):
    """paragrafos: lista de (texto, tamanho_px, cor, negrito)."""
    tf = forma_ou_celula.text_frame
    tf.word_wrap = True
    tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = [px(m) for m in margem]
    if topo:
        tf.vertical_anchor = MSO_ANCHOR.TOP
    for i, (t, tam, c, neg) in enumerate(paragrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = t
        r.font.size, r.font.bold, r.font.name = Pt(tam * 0.75), neg, "Segoe UI"
        r.font.color.rgb = cor(c)


def caixa_texto(sl, x, y, w, h, paragrafos, margem=(0, 0, 0, 0)):
    cx = sl.shapes.add_textbox(px(x), px(y), px(w), px(h))
    texto(cx, paragrafos, margem)
    return cx


def retangulo(sl, x, y, w, h, c):
    r = sl.shapes.add_shape(1, px(x), px(y), px(w), px(h))
    r.fill.solid()
    r.fill.fore_color.rgb = cor(c)
    r.line.fill.background()
    r.shadow.inherit = False
    return r


def pptx_bloco(sl, b, x, y, w, h, f, fr):
    if b["tipo"] == "tabela":
        dados = [b["cab"]] + b["linhas"]
        forma = sl.shapes.add_table(len(dados), len(b["cab"]), px(x), px(y), px(w), px(26 * len(dados)))
        tab = forma.table
        for j, p in enumerate(fr):
            tab.columns[j].width = px(w * p)
        tab.first_row, tab.horz_banding = False, False
        for i, linha in enumerate(dados):
            tab.rows[i].height = px(20)
            for j, v in enumerate(linha):
                cel = tab.cell(i, j)
                cel.fill.solid()
                cel.fill.fore_color.rgb = cor(TINTA if i == 0 else (CLARO if i % 2 == 0 else BRANCO))
                texto(cel, [(v, f, BRANCO if i == 0 else TINTA, i == 0)], (7, 3, 7, 3))
    elif b["tipo"] == "numeros":
        larg = (w - 20 * (len(b["itens"]) - 1)) / len(b["itens"])
        for k, (v, t) in enumerate(b["itens"]):
            cx = x + k * (larg + 20)
            retangulo(sl, cx, y, larg, h, CLARO)
            retangulo(sl, cx, y, larg, 5, ACENTO)
            caixa_texto(sl, cx, y + 8, larg, h - 8, [(v, f * 1.25, TINTA, True), (t, 16, CINZA, False)],
                        (18, 4, 14, 4))
    elif b["tipo"] == "lista":
        caixa_texto(sl, x, y, w, h, [(b["titulo"], f * 1.08, TINTA, True)] +
                    [("•  " + i, f, TINTA, False) for i in b["itens"]])
    else:
        retangulo(sl, x, y, w, h, CLARO)
        retangulo(sl, x, y, 5, h, ACENTO)
        caixa_texto(sl, x + 5, y, w - 5, h, [(b["titulo"], f * 1.08, TINTA, True), (b["texto"], f, TINTA, False)],
                    (12, 8, 12, 6))


def gerar_pptx():
    prs = Presentation()
    prs.slide_width, prs.slide_height = px(L), px(A)
    for s in DECK:
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        caixa_texto(sl, 48, 20, 900, 22, [(s["pergunta"], 14, ACENTO, True)])
        caixa_texto(sl, 1132, 20, 100, 22, [(s["selo"], 14, CINZA, False)])
        t = caixa_texto(sl, 48, 46, 1184, 76, [(s["titulo"], 27, TINTA, True)])
        t.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        for b, x, y, w, h, f, fr in s["caixas"]:
            pptx_bloco(sl, b, x, y, w, h, f, fr)
        caixa_texto(sl, 48, 650, 1184, 60, [(s["rodape"], 11, CINZA, False),
                                            ("Fontes: " + "; ".join(s["fontes"]), 11, CINZA, False)])
    c = prs.core_properties
    c.author = c.last_modified_by = "Grupo 04"
    c.title = "Vitaliza · Board Recommendation Deck"
    prs.save(PASTA / "deck.pptx")


gerar_html()
gerar_pptx()
print(f"{len(DECK)} slides em deck.html e deck.pptx")
