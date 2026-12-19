"""Testes do app: modelo igual ao do notebook 04, regra de contato e prompt por cliente."""
import json
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
import app_mensagem as am  # noqa: E402
import app_modelo as md  # noqa: E402

CLIENTE = {"grupo": "B", "segmento": "Regulares do relógio", "carencia_90d": 0, "canal": "app_store",
           "treinos_mes_media": 8.0, "dias_desde_ult_treino": 3, "pct_ar_livre": 0.5, "pct_relogio": 0.9,
           "tempo_casa_meses": 7, "motivacao": "saude", "user_id": "u_teste"}
FILA = {"trilha": "desafio", "teste_alto_toque": "cs"}


class Regras(unittest.TestCase):
    def test_nao_acordar_nunca_recebe_mensagem(self):
        for g in "AB":
            d = am.decidir(dict(CLIENTE, grupo=g, segmento="Afastando-se"), FILA)
            self.assertIsNone(d["mensagem"])

    def test_controle_nao_recebe(self):
        d = am.decidir(CLIENTE, {"trilha": "sem mensagem (controle)", "teste_alto_toque": "fora"})
        self.assertIsNone(d["mensagem"])

    def test_prompt_leva_segmento_score_e_variaveis_sem_identificador(self):
        texto = am.prompt(am.briefing(CLIENTE, 0.264, am.decidir(CLIENTE, FILA)), "desafio")
        for trecho in ("Regulares do relógio", "26.4", '"treinos_por_mes": 8.0', '"meses_de_casa": 7'):
            self.assertIn(trecho, texto)
        self.assertNotIn("u_teste", texto)

    def test_texto_reprovado_nao_sai(self):
        def falsa(*_):
            ruim = {"push": "Ganhe desconto no desafio", "assunto": "Desafio", "email": "Desafio com relógio."}
            return {"choices": [{"message": {"content": json.dumps(ruim)}}]}

        r = am.gerar(am.briefing(CLIENTE, 0.2, am.decidir(CLIENTE, FILA)), "desafio", {}, falsa)
        self.assertIsNone(r["mensagens"])
        self.assertEqual(len(r["recusas"]), am.TENTATIVAS)


@unittest.skipUnless((RAIZ / "saidas/scores_20260930.parquet").exists(), "sem os dados locais")
class Modelo(unittest.TestCase):
    def test_scores_iguais_aos_do_notebook(self):
        p = md.carregar()
        s = p[p.retrato == md.CORTE].copy()
        s["app"] = md.pontuar(md.treinar(p), s)
        ref = pd.read_parquet(RAIZ / "saidas/scores_20260930.parquet", columns=["user_id", "prob_churn_60d"])
        x = s[["user_id", "app"]].merge(ref, on="user_id", validate="1:1")
        self.assertEqual(len(x), 14753)
        self.assertLess(np.abs(x.app - x.prob_churn_60d).max(), 1e-6)


if __name__ == "__main__":
    unittest.main()
