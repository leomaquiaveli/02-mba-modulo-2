# Como contribuir

## Branches

| Branch | Para quê | Quem escreve |
|---|---|---|
| `main` | Versão entregue. É o que o professor vê. | Ninguém direto. Recebe só a `release` revisada. |
| `develop` | Versão de trabalho do grupo. | Ninguém direto. Recebe pull requests revisados. |
| `release/vX.Y` | Fechamento de uma entrega (ex.: `release/v1.0`). | Quem coordena a entrega. |
| sua branch | Uma tarefa (ex.: `feat/campanha-uplift`, `chore/higiene-repo-e-governanca`). | Você. |

## Os 5 passos

```bash
# 1. Comece da develop atualizada
git switch develop
git pull origin develop

# 2. Crie a branch da sua tarefa
git switch -c feat/nome-da-tarefa

# 3. Trabalhe e faça commits pequenos, adicionando só os seus arquivos (nunca "git add .")
git add notebooks/05_campanha_uplift.ipynb relatorios/fase5_campanha_resumo.md
git commit -m "feat(notebooks): mede o efeito de cada braco da campanha" -m "- teste de proporcoes por braco e por segmento"

# 4. Envie a branch
git push -u origin feat/nome-da-tarefa

# 5. Abra o pull request para a develop no GitHub e peça a revisão de outro integrante
```

**Na descrição do pull request, responda:** o que mudou, como os números foram conferidos e o que ficou pendente.
**Revisão:** quem revisa confere se os números batem com os notebooks e se nada da lista abaixo entrou.

**Para trazer o que os colegas já juntaram na `develop`:** `git fetch origin` e `git merge origin/develop`.
Use `merge`, não `rebase`, e **nunca** `git push --force`.

## Padrão de commit

- **Formato:** `tipo(escopo): o que foi feito` no título, em minúsculas e no presente, com até 72 caracteres, e um tópico (`- ...`) por alteração na descrição.
- **Tipos:**
  - `feat`: análise ou conteúdo novo;
  - `fix`: correção de número, link ou código;
  - `docs`: texto;
  - `chore`: organização e limpeza;
  - `refactor`: reestruturação sem mudar o resultado.
- **Escopos comuns:** `notebooks`, `src`, `relatorios`, `artefatos`, `dados`, `docs`.

## O que nunca entra num commit

- Dados brutos (`dados/`, `documentos/exhibits-m2/`) ou arquivos com uma linha por usuário. O repositório é público.
- Senhas, tokens, chaves de API e o `.env`.
- Caminhos absolutos da sua máquina (os que começam pela letra do disco ou pela sua pasta de usuário). Use caminhos relativos à raiz do projeto.
- Números escritos à mão no código ou no texto sem o notebook que os gera.

## Toda entrega analítica declara

pergunta de negócio · população e período · arquivos e colunas usados · tratamento de tempo e ausentes ·
método e baseline · métrica e incerteza · resultado · limitação · como reproduzir.
