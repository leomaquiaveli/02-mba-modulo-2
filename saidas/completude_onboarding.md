# Completude de onboarding.csv

Gerado por `src/completude_onboarding.py`. Só medição: nenhum dado foi alterado ou removido.

Base: `dados/brutos/onboarding.csv`, **63.929 linhas × 7 colunas**, uma linha por conta (seção 10 do dicionário).

Classes de cada célula:

- **Nulo**: célula vazia no arquivo (`NaN`).
- **Em branco**: texto vazio ou só espaços.
- **Não informativo**: preenchido, mas sem conteúdo. Em `objetivo_texto` e `como_conheceu`: um dos 10 valores da lista abaixo, ou só pontuação/símbolos/emoji. Em `dias_por_semana`: valor sem número e diferente de `todos`.
- **Informativo**: o resto.

O dicionário diz que `objetivo_texto` e `como_conheceu` são **opcionais**. Para `nivel`, `dias_por_semana` e `respondido_em`, o dicionário não diz se eram obrigatórios.

## 1. Identificadores

| Coluna | Nulos | Distintos | Único por linha |
|---|---|---|---|
| `onboarding_id` | 0 | 63.929 | sim |
| `user_id` | 0 | 63.929 | sim |

## 2. Completude por coluna

| Coluna | Nulo | Em branco | Não informativo | Informativo |
|---|---|---|---|---|
| `respondido_em` | 0 (0,0%) | 0 (0,0%) | 0 (0,0%) | 63.929 (100,0%) |
| `objetivo_texto` | 5.467 (8,6%) | 0 (0,0%) | 13.768 (21,5%) | 44.694 (69,9%) |
| `como_conheceu` | 4.586 (7,2%) | 0 (0,0%) | 11.515 (18,0%) | 47.828 (74,8%) |
| `nivel` | 4.513 (7,1%) | 0 (0,0%) | 0 (0,0%) | 59.416 (92,9%) |
| `dias_por_semana` | 6.368 (10,0%) | 0 (0,0%) | 0 (0,0%) | 57.561 (90,0%) |

![Completude por coluna](completude_onboarding.png)

### Valores classificados como não informativos (para revisão)

**`objetivo_texto`** — 13.768 células, 10 valores distintos:

| Valor | Ocorrências |
|---|---|
| `nada` | 1.426 |
| `😂` | 1.413 |
| `.` | 1.398 |
| `x` | 1.397 |
| `sla` | 1.396 |
| `kkkk` | 1.365 |
| `asdf` | 1.365 |
| `nao sei` | 1.361 |
| `ok` | 1.325 |
| `-` | 1.322 |

**`como_conheceu`** — 11.515 células, 10 valores distintos:

| Valor | Ocorrências |
|---|---|
| `😂` | 1.194 |
| `-` | 1.190 |
| `nao sei` | 1.174 |
| `x` | 1.173 |
| `asdf` | 1.173 |
| `sla` | 1.169 |
| `ok` | 1.126 |
| `.` | 1.117 |
| `nada` | 1.101 |
| `kkkk` | 1.098 |

**`dias_por_semana`** — 0 células, 0 valores distintos:

Nenhum.

### Valores mais frequentes (para conferir o critério)

**`objetivo_texto`** — 17.189 valores distintos, 30 mais frequentes:

| Valor | Ocorrências | Classe |
|---|---|---|
| `nada` | 1.426 | Não informativo |
| `😂` | 1.413 | Não informativo |
| `.` | 1.398 | Não informativo |
| `x` | 1.397 | Não informativo |
| `sla` | 1.396 | Não informativo |
| `kkkk` | 1.365 | Não informativo |
| `asdf` | 1.365 | Não informativo |
| `nao sei` | 1.361 | Não informativo |
| `ok` | 1.325 | Não informativo |
| `-` | 1.322 | Não informativo |
| `baixar o colesterol` | 1.050 | Informativo |
| `parar de sentir dor nas costas` | 1.017 | Informativo |
| `cuidar da saúde, tô sedentário há anos` | 872 | Informativo |
| `ter mais disposição no dia a dia` | 846 | Informativo |
| `meu médico mandou eu me mexer` | 822 | Informativo |
| `controlar a pressão` | 817 | Informativo |
| `achar uma galera pra correr` | 812 | Informativo |
| `treinar junto com meu namorado` | 781 | Informativo |
| `fazer parte de um grupo` | 780 | Informativo |
| `treinar com o pessoal do trabalho` | 779 | Informativo |
| `ter companhia pra treinar` | 756 | Informativo |
| `minha amiga me chamou pra gente treinar junto` | 717 | Informativo |
| `perder peso` | 716 | Informativo |
| `secar a barriga` | 696 | Informativo |
| `ficar em forma de novo` | 679 | Informativo |
| `emagrecer e me sentir bem no espelho` | 671 | Informativo |
| `definir o corpo` | 651 | Informativo |
| `dormir melhor` | 616 | Informativo |
| `ter um momento só meu` | 582 | Informativo |
| `sair um pouco do celular` | 574 | Informativo |

**`como_conheceu`** — 571 valores distintos, 30 mais frequentes:

| Valor | Ocorrências | Classe |
|---|---|---|
| `vi no google` | 3.520 | Informativo |
| `procurei app de corrida na loja` | 3.204 | Informativo |
| `já conhecia` | 2.842 | Informativo |
| `vi um anúncio` | 2.713 | Informativo |
| `propaganda no face` | 2.703 | Informativo |
| `anúncio no instagram` | 2.661 | Informativo |
| `vi alguém usando no parque` | 2.626 | Informativo |
| `vi um reels` | 2.613 | Informativo |
| `pesquisei no google` | 2.355 | Informativo |
| `anúncio no youtube` | 2.280 | Informativo |
| `um amigo me mandou o link` | 1.372 | Informativo |
| `o pessoal da corrida usa` | 1.355 | Informativo |
| `convênio da empresa` | 1.242 | Informativo |
| `a empresa deu desconto` | 1.217 | Informativo |
| `benefício do trabalho` | 1.208 | Informativo |
| `minha irmã usa` | 1.194 | Informativo |
| `😂` | 1.194 | Não informativo |
| `-` | 1.190 | Não informativo |
| `nao sei` | 1.174 | Não informativo |
| `x` | 1.173 | Não informativo |
| `asdf` | 1.173 | Não informativo |
| `sla` | 1.169 | Não informativo |
| `indicação de amigo` | 1.169 | Informativo |
| `ok` | 1.126 | Não informativo |
| `.` | 1.117 | Não informativo |
| `nada` | 1.101 | Não informativo |
| `kkkk` | 1.098 | Não informativo |
| `ja conhecia` | 518 | Informativo |
| `vi alguem usando no parque` | 478 | Informativo |
| `a @julianamove indicou nos stories` | 426 | Informativo |

**`nivel`** — 3 valores distintos:

| Valor | Ocorrências | Classe |
|---|---|---|
| `intermediario` | 25.631 | Informativo |
| `iniciante` | 23.682 | Informativo |
| `avancado` | 10.103 | Informativo |

**`dias_por_semana`** — 22 valores distintos:

| Valor | Ocorrências | Classe |
|---|---|---|
| `3` | 10.268 | Informativo |
| `2` | 7.576 | Informativo |
| `4` | 7.437 | Informativo |
| `5` | 3.649 | Informativo |
| `3 vezes` | 3.450 | Informativo |
| `3x` | 3.443 | Informativo |
| `1` | 2.671 | Informativo |
| `2x` | 2.558 | Informativo |
| `4 vezes` | 2.557 | Informativo |
| `4x` | 2.452 | Informativo |
| `2 vezes` | 2.443 | Informativo |
| `5 vezes` | 1.276 | Informativo |
| `5x` | 1.254 | Informativo |
| `6` | 1.128 | Informativo |
| `1x` | 925 | Informativo |
| `todos` | 917 | Informativo |
| `1 vezes` | 906 | Informativo |
| `7` | 798 | Informativo |
| `6 vezes` | 549 | Informativo |
| `6x` | 527 | Informativo |
| `7x` | 395 | Informativo |
| `7 vezes` | 382 | Informativo |

## 3. Completude por linha

Quantas das 4 respostas do questionário (`objetivo_texto`, `como_conheceu`, `nivel`, `dias_por_semana`) cada conta tem com informação.

| Respostas informativas | Contas | % |
|---|---|---|
| 4 de 4 | 28.000 | 43,8% |
| 3 de 4 | 26.686 | 41,7% |
| 2 de 4 | 8.239 | 12,9% |
| 1 de 4 | 963 | 1,5% |
| 0 de 4 | 41 | 0,1% |

Padrões mais comuns (quais respostas **não** têm informação):

| Sem informação em | Contas | % |
|---|---|---|
| (nenhuma — completa) | 28.000 | 43,8% |
| objetivo_texto | 12.044 | 18,8% |
| como_conheceu | 9.426 | 14,7% |
| objetivo_texto, como_conheceu | 4.051 | 6,3% |
| dias_por_semana | 3.082 | 4,8% |
| nivel | 2.134 | 3,3% |
| objetivo_texto, dias_por_semana | 1.308 | 2,0% |
| como_conheceu, dias_por_semana | 1.046 | 1,6% |
| objetivo_texto, nivel | 916 | 1,4% |
| como_conheceu, nivel | 682 | 1,1% |
| objetivo_texto, como_conheceu, dias_por_semana | 459 | 0,7% |
| objetivo_texto, como_conheceu, nivel | 308 | 0,5% |

Outros 4 padrões somam 473 contas.

## 4. Cobertura das contas

| Universo | Contas | Com onboarding | Sem onboarding | Com ≥ 1 resposta informativa | Com as 4 informativas |
|---|---|---|---|---|---|
| Contas em `usuarios.csv` | 64.948 | 63.929 (98,4%) | 1.019 (1,6%) | 63.888 (98,4%) | 28.000 (43,1%) |
| Contas que já tiveram assinatura (`assinaturas.csv`) | 32.643 | 32.583 (99,8%) | 60 (0,2%) | 32.564 (99,8%) | 14.256 (43,7%) |

Contas do onboarding que não existem em `usuarios.csv`: 0.

`assinaturas.csv` é usado só pelo `user_id`, para saber quem já foi assinante em algum momento (o arquivo é um retrato de 01/10/2026; não diz quem estava ativo em cada data).

## 5. Completude por ano de resposta

Percentual de células **informativas** por ano de `respondido_em`.

| Ano | Respostas | `objetivo_texto` | `como_conheceu` | `nivel` | `dias_por_semana` |
|---|---|---|---|---|---|
| 2020 | 436 | 71,1% | 72,0% | 93,3% | 89,4% |
| 2021 | 1.358 | 70,1% | 73,6% | 92,5% | 88,9% |
| 2022 | 1.314 | 70,7% | 75,2% | 92,5% | 90,1% |
| 2023 | 1.423 | 69,9% | 75,7% | 91,6% | 90,0% |
| 2024 | 11.831 | 69,6% | 74,9% | 93,1% | 90,3% |
| 2025 | 25.770 | 70,2% | 74,9% | 92,9% | 90,2% |
| 2026 | 21.797 | 69,7% | 74,8% | 93,1% | 89,8% |

Leitura descritiva: a tabela mostra como as respostas estão no arquivo, ano a ano; não diz por que mudaram.
