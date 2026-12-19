# App de retenção (preditivo + generativo)

Mostra o risco de um assinante sair em 60 dias, o que a política manda fazer com ele e, quando há
contato, um rascunho de mensagem escrito por uma IA generativa. Nada é enviado.

## Rodar (Windows)

Na pasta do projeto, com Python 3.13:

1. Coloque os arquivos originais do case em `dados/brutos/` (eles não vão no repositório).
2. `py -3.13 -m venv .venv`
3. `.venv\Scripts\python.exe -m pip install -r requirements.txt`
4. `.venv\Scripts\python.exe src\preparar_dados.py` (executa os notebooks 01 a 05)
5. `.venv\Scripts\python.exe -m marimo run app/app_retencao.py`

No macOS ou Linux, use `python3.13` no passo 2 e `.venv/bin/python` nos demais.

## Mensagens: com ou sem chave

- **Sem chave**, o app mostra o risco, a decisão, o prompt e uma **mensagem gravada** para o cliente que
  abre em cada situação e segmento, marcada como gravada.
- **Com chave**, o botão "Gerar mensagem com IA" escreve na hora, para qualquer cliente.

As mensagens de `mensagens_gravadas.json` foram escritas pelo Claude Sonnet 5.5 em uma sessão do Claude
Code, a partir dos mesmos prompts e aprovadas pelos mesmos filtros. Não vieram de chamada à API.

## Chave (`.env`, fora do Git)

Crie o arquivo `.env` na pasta do projeto com uma das opções:

- **Claude (recomendado):** `ANTHROPIC_API_KEY`. Usa o Claude Sonnet 5.5.
- **Cloudflare Workers AI:** `CLOUDFLARE_API_TOKEN` e `CLOUDFLARE_ACCOUNT_ID`.
- **API compatível com OpenAI** (inclusive um llama-server local): `GENAI_URL` (endereço completo de
  `chat/completions`), `GENAI_MODEL` e, se precisar, `GENAI_API_KEY`.

O prompt leva segmento, score, tempo de casa, objetivo declarado e hábitos de treino do cliente. Não leva identificador, nome nem forma
de pagamento.

## Código

| Arquivo | O que faz |
|---|---|
| `app_retencao.py` | Interface |
| `mensagens_gravadas.json` | Mensagens mostradas quando não há chave |
| `../src/preparar_dados.py` | Gera os dados que o app lê |
| `../src/app_modelo.py` | Treino, score, explicação e matriz de confusão |
| `../src/app_mensagem.py` | Regra de contato, prompt, chamada à API e filtros do texto |
| `../tests/test_app.py` | Scores iguais aos do notebook 04, regras, prompt e chamada |
