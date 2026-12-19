"""Decisão de contato, prompt por cliente e chamada à API de IA generativa.

A decisão segue a política da fase 5. O texto só é mostrado como aprovado se passar nos
mesmos filtros da fase 6 (genai_mensagens_retencao.py). Nada é disparado ao cliente.
"""
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from genai_mensagens_retencao import EXCLUIR, HIPOTESES, validar, validar_pausa

RAIZ = Path(__file__).resolve().parents[1]
MODELO_CLOUDFLARE = "@cf/meta/llama-3.1-8b-instruct"
TENTATIVAS = 3


def decidir(cliente, fila):
    """O que fazer com o cliente. `fila` é a linha dele em fila_retencao (só grupo B) ou None."""
    def saida(acao, motivo, mensagem=None, cs=False):
        return {"acao": acao, "motivo": motivo, "mensagem": mensagem, "cs": cs}

    if cliente["grupo"] == "C":
        return saida("Sem ação agora", "O contrato só renova depois de 29/11.")
    if cliente["carencia_90d"]:
        return saida("Recuperar o pagamento", "Há cobrança recusada em carência.")
    if cliente["segmento"] in EXCLUIR:
        return saida("Não contatar", "Grupo “não acordar”: a mensagem pode antecipar a saída.")
    if cliente["grupo"] == "A":
        meio = "site" if str(cliente["canal"]).startswith("web") else "push"
        return saida("Oferecer pausa (teste)", "Desligou a renovação e o contrato vence na janela. "
                     "Metade recebe a oferta e metade fica de controle.", meio)
    if fila is None:
        return saida("Sem ação agora", "Cliente fora da fila de prevenção.")
    if fila["trilha"] == "sem mensagem (controle)":
        return saida("Não enviar (controle)", "Sorteado para medir o efeito do desafio.")
    cs = fila["teste_alto_toque"] == "cs"
    motivo = "Renovação ligada e vencimento na janela."
    if cs:
        motivo += " Também está no teste de atendimento humano (maior risco)."
    return saida("Convidar para o desafio", motivo, "desafio", cs)


def briefing(cliente, prob, decisao):
    """Segmento, score e variáveis deste cliente. Sem identificador, nome ou canal de cobrança."""
    segmento = cliente["segmento"]
    hipotese, foco = HIPOTESES[segmento]
    pct = lambda v: round(float(v) * 100) if v <= 1 else round(float(v))
    return {
        "segmento": segmento,
        "risco_de_saida_60_dias_pct": round(float(prob) * 100, 1),
        "treinos_por_mes": round(float(cliente["treinos_mes_media"]), 1),
        "dias_desde_o_ultimo_treino": int(cliente["dias_desde_ult_treino"]),
        "treinos_ao_ar_livre_pct": pct(cliente["pct_ar_livre"]),
        "treinos_com_relogio_pct": pct(cliente["pct_relogio"]),
        "meses_de_casa": int(cliente["tempo_casa_meses"]),
        "motivacao_declarada": str(cliente["motivacao"]),
        "hipotese_de_saida": hipotese,
        "foco_do_convite": foco,
        "oferta": "pausa da assinatura" if decisao["mensagem"] in ("site", "push")
                  else "desafio no app Vitaliza",
        "tom": "acolhedor, sem pressão, um passo simples"
               if cliente["dias_desde_ult_treino"] > 7 else "animado, valorize a continuidade",
    }


def prompt(b, mensagem):
    dados = {k: v for k, v in b.items() if k != "hipotese_de_saida"}
    base = ("Você escreve para o app Vitaliza, em português do Brasil, para UMA pessoa. "
            "Perfil interno (use para escolher o assunto e o tom; nunca cite números nem dados): "
            + json.dumps(dados, ensure_ascii=False) + ". ")
    if mensagem in ("site", "push"):
        return base + ("Faça uma única pergunta à pessoa sobre pausar a assinatura. Use as palavras "
                       "pausar e assinatura, no máximo 140 caracteres, sem saudação, sem benefícios. "
                       f'Responda só com JSON: {{"{mensagem}": "..."}}')
    return base + (f"Escreva um convite para {b['foco_do_convite']}. Use a palavra desafio no push e no "
                   "email. push: uma frase de até 140 caracteres. assunto: até 80 caracteres. email: duas "
                   "frases curtas. Sem números, prêmios, descontos, promessas ou datas. "
                   'Responda só com JSON: {"push": "...", "assunto": "...", "email": "..."}')


def ler_env(arquivo=RAIZ / ".env"):
    valores = {}
    if arquivo.exists():
        for linha in arquivo.read_text(encoding="utf-8-sig").splitlines():
            if "=" in linha and not linha.lstrip().startswith("#"):
                k, v = linha.split("=", 1)
                valores[k.strip()] = v.strip().strip('"').strip("'")
    valores.update({k: v for k, v in os.environ.items() if k.startswith(("GENAI_", "CLOUDFLARE_"))})
    return valores


def provedor(env=None):
    """Qualquer API compatível com OpenAI (GENAI_URL) ou o Workers AI da Cloudflare."""
    env = ler_env() if env is None else env
    if env.get("GENAI_URL"):
        return {"nome": "API configurada", "url": env["GENAI_URL"], "chave": env.get("GENAI_API_KEY", ""),
                "modelo": env.get("GENAI_MODEL", "local")}
    if env.get("CLOUDFLARE_API_TOKEN") and env.get("CLOUDFLARE_ACCOUNT_ID"):
        return {"nome": "Cloudflare Workers AI",
                "url": "https://api.cloudflare.com/client/v4/accounts/"
                       f"{env['CLOUDFLARE_ACCOUNT_ID']}/ai/v1/chat/completions",
                "chave": env["CLOUDFLARE_API_TOKEN"],
                "modelo": env.get("GENAI_MODEL", MODELO_CLOUDFLARE)}
    return None


def chamar(p, texto, semente):
    corpo = {"model": p["modelo"], "messages": [{"role": "user", "content": texto}],
             "temperature": 0.4, "max_tokens": 300, "seed": semente}
    cabecalho = {"Content-Type": "application/json"}
    if p["chave"]:
        cabecalho["Authorization"] = f"Bearer {p['chave']}"
    with urlopen(Request(p["url"], json.dumps(corpo).encode(), cabecalho), timeout=60) as r:
        return json.load(r)


def extrair_json(texto):
    if isinstance(texto, dict):
        return texto
    inicio, fim = texto.find("{"), texto.rfind("}")
    if inicio < 0 or fim < inicio:
        raise ValueError("A IA não devolveu JSON")
    return json.loads(texto[inicio:fim + 1])


def gerar(b, mensagem, p, chamada=chamar):
    """Gera e filtra. Devolve a mensagem aprovada ou o motivo de cada recusa."""
    recusas, tokens = [], [0, 0]
    for tentativa in range(1, TENTATIVAS + 1):
        try:
            r = chamada(p, prompt(b, mensagem), 42 + tentativa)
            uso = r.get("usage") or {}
            tokens[0] += uso.get("prompt_tokens", 0)
            tokens[1] += uso.get("completion_tokens", 0)
            m = extrair_json(r["choices"][0]["message"]["content"])
            if mensagem in ("site", "push"):
                validar_pausa(m, mensagem)
            else:
                validar(m, b["segmento"])
            return {"mensagens": m, "recusas": recusas, "tokens": tokens, "erro": None}
        except HTTPError as e:
            return {"mensagens": None, "recusas": recusas, "tokens": tokens,
                    "erro": f"A API recusou o pedido (HTTP {e.code}). Confira a chave e o modelo no .env."}
        except (URLError, TimeoutError):
            return {"mensagens": None, "recusas": recusas, "tokens": tokens,
                    "erro": "Sem resposta da API. Confira a conexão ou o servidor local."}
        except (ValueError, KeyError, TypeError) as e:
            recusas.append(f"Tentativa {tentativa}: {e}")
    return {"mensagens": None, "recusas": recusas, "tokens": tokens,
            "erro": "Nenhum texto passou nos filtros. Não enviar."}
