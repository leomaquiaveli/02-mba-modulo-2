# Projeto Vitaliza · Grupo 04

## O case
A Vitaliza é um app de assinatura para quem treina. O grupo estuda a saída de assinantes: quem sai, por quê e em quem vale a pena agir. Enunciado e dicionário de dados estão em documentos/enunciado_e_guias/.

## Os dados
- Os arquivos originais estão em dados/brutos/. Nunca altere, mova ou apague esses arquivos.
- A pasta dados/ fica fora do Git (.gitignore): o repositório é público e os dados do case não podem ser publicados.
- Data de corte: 30/09/2026. Nenhuma análise usa informação posterior ao corte.
- assinaturas.csv é um retrato de 01/10/2026, não um histórico. Para a situação de um assinante numa data, use eventos_assinatura.csv.
- As lojas gravam horários em UTC (terminados em "Z"); o site grava em horário de Brasília.
- atividades.parquet é lido com pandas e pyarrow.

## Como trabalhar
- Antes de uma tarefa com mais de um passo, apresente o plano e espere a aprovação.
- Código em notebooks/ ou src/; resultados em saidas/; tabelas intermediárias em dados/processados/.
- Mostre os números intermediários: linhas antes e depois de cada filtro e de cada junção.
- Toda decisão de limpeza (corrigir, remover ou marcar) vai para decisoes.md, com motivo, critério e quantidade de linhas afetadas.
- Quando o significado de uma coluna não estiver claro, consulte o dicionário e diga o que não encontrou, em vez de supor.

## O que não fazer
- Não coloque chaves de API, senhas ou tokens em nenhum arquivo do projeto, exceto no .env.
- Nunca mostre o conteúdo do .env na tela.
- Não processe o data room inteiro de uma vez: use só os arquivos que a pergunta da vez pede.

## Ordem dos notebooks
- Rode em ordem: 01 → 02 → 03 → 04. Cada um lê o que o anterior gravou em dados/processados/.
- O notebook 04 usa saidas/kmeans_fase3.joblib (régua e centróides do K-Means), gerado pelo notebook 03. O arquivo fica fora do Git: rode o 03 antes do 04.

## Comandos
Python 3.13 em .venv/. Rode os comandos na pasta do projeto.

| Tarefa | Windows | macOS / Linux |
|---|---|---|
| Criar o ambiente | `py -3.13 -m venv .venv` | `python3.13 -m venv .venv` |
| Instalar as bibliotecas | `.venv\Scripts\python.exe -m pip install -r requirements.txt` | `.venv/bin/python -m pip install -r requirements.txt` |
| Ativar o ambiente | PowerShell: `powershell -ExecutionPolicy Bypass -NoExit -File .venv\Scripts\Activate.ps1` · cmd: `.venv\Scripts\activate.bat` | `source .venv/bin/activate` |
| Registrar o kernel "vitaliza" (uma vez) | `.venv\Scripts\python.exe -m ipykernel install --user --name vitaliza --display-name "Vitaliza (.venv)"` | `.venv/bin/python -m ipykernel install --user --name vitaliza --display-name "Vitaliza (.venv)"` |
| Abrir o JupyterLab | `jupyter lab` (ativo) ou `.venv\Scripts\jupyter-lab.exe` | `jupyter lab` (ativo) ou `.venv/bin/jupyter-lab` |
| Rodar um script sem ativar | `.venv\Scripts\python.exe src\nome_do_script.py` | `.venv/bin/python src/nome_do_script.py` |
| Executar um notebook inteiro (na pasta notebooks/) | `..\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=vitaliza 04_modelo_churn.ipynb` | `../.venv/bin/python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=vitaliza 04_modelo_churn.ipynb` |

No macOS, se `python3.13` não existir: `brew install python@3.13`. No Linux (Ubuntu): `sudo apt install python3.13 python3.13-venv`.
