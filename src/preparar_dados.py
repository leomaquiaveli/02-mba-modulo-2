"""Prepara tudo que o app lê, a partir dos arquivos originais do case em dados/brutos/.

Executa os notebooks 01 a 05, em ordem, com o Python deste ambiente. Não altera os notebooks:
as cópias executadas ficam em saidas/notebooks_executados/ (fora do Git).
"""
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BRUTOS = ["usuarios.csv", "assinaturas.csv", "eventos_assinatura.csv", "pagamentos.csv", "uso_mensal.csv",
          "atividades.parquet", "amizades.csv", "feed_posts.csv", "onboarding.csv", "pesquisa_saida.csv",
          "campanha_ago26.csv"]
NOTEBOOKS = ["01_preparacao_uso_e_base", "02_exploracao_assinantes", "03_segmentacao_kmeans",
             "04_modelo_churn", "05_campanha_e_roi"]


def main():
    faltam = [a for a in BRUTOS if not (RAIZ / "dados/brutos" / a).exists()]
    if faltam:
        sys.exit("Coloque os arquivos do case em dados/brutos/. Faltam: " + ", ".join(faltam))
    for i, nome in enumerate(NOTEBOOKS, 1):
        inicio = time.time()
        print(f"[{i}/{len(NOTEBOOKS)}] {nome}…", flush=True)
        r = subprocess.run(
            [sys.executable, "-m", "nbconvert", "--to", "notebook", "--execute",
             "--ExecutePreprocessor.kernel_name=python3", "--ExecutePreprocessor.timeout=1800",
             "--output-dir", str(RAIZ / "saidas/notebooks_executados"), str(RAIZ / "notebooks" / f"{nome}.ipynb")],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            sys.exit(f"O notebook {nome} parou com erro:\n{r.stderr[-3000:]}")
        print(f"    pronto em {time.time() - inicio:.0f} s", flush=True)
    print("Dados prontos. Abra o app: python -m marimo run app/app_retencao.py")


if __name__ == "__main__":
    main()
