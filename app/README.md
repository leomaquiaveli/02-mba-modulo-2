# App de retenção (preditivo + generativo)

Mostra o risco de um assinante sair em 60 dias, o que a política manda fazer com ele e, quando há
contato, um rascunho de mensagem escrito por uma API de IA generativa. Nada é enviado.

## Rodar

1. Rode os notebooks 01 a 05 (o app lê `dados/processados/` e `saidas/`, que ficam fora do Git).
2. `.venv\Scripts\python.exe -m pip install -r requirements.txt`
3. `.venv\Scripts\python.exe -m marimo run app/app_retencao.py`

## IA generativa (`.env`, fora do Git)

Uma das duas opções:

- **Cloudflare Workers AI:** `CLOUDFLARE_API_TOKEN` e `CLOUDFLARE_ACCOUNT_ID`.
- **Qualquer API compatível com OpenAI** (inclusive um llama-server local): `GENAI_URL` (endereço
  completo de `chat/completions`), `GENAI_MODEL` e, se precisar, `GENAI_API_KEY`.

Sem chave, o app funciona e mostra o prompt, mas não gera texto.

O prompt leva segmento, score e hábitos de treino do cliente. Não leva identificador, nome nem forma
de pagamento.

## Código

| Arquivo | O que faz |
|---|---|
| `app_retencao.py` | Interface |
| `../src/app_modelo.py` | Treino, score, explicação e matriz de confusão |
| `../src/app_mensagem.py` | Regra de contato, prompt, chamada à API e filtros do texto |
| `../tests/test_app.py` | Scores iguais aos do notebook 04, regras e prompt |
