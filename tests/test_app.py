"""Testes do app: modelo igual ao do notebook 04, regra de contato e prompt por cliente."""
import io
import json
import sys
import unittest
from unittest import mock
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


class Claude(unittest.TestCase):
    def test_pedido_e_resposta_da_messages_api(self):
        resposta = {"content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": '{"site": "x"}'}],
                    "usage": {"input_tokens": 10, "output_tokens": 5}}
        p = am.provedor({"ANTHROPIC_API_KEY": "chave-de-teste"})
        with mock.patch.object(am, "urlopen", return_value=io.BytesIO(json.dumps(resposta).encode())) as u:
            r = am.chamar(p, "oi", 1)
        pedido = u.call_args[0][0]
        corpo = json.loads(pedido.data)
        self.assertEqual(pedido.get_header("X-api-key"), "chave-de-teste")
        self.assertEqual(corpo["model"], "claude-sonnet-5-5")
        for proibido in ("temperature", "seed"):
            self.assertNotIn(proibido, corpo)
        self.assertEqual(r["choices"][0]["message"]["content"], '{"site": "x"}')
        self.assertEqual(r["usage"]["completion_tokens"], 5)


class Gravadas(unittest.TestCase):
    def test_todas_passam_nos_filtros_e_nao_tem_identificador(self):
        doc = json.loads(am.GRAVADAS.read_text(encoding="utf-8"))
        for m in doc["mensagens"].values():
            meio = next(iter(m))
            if len(m) == 1:
                am.validar_pausa(m, meio)
            else:
                am.validar(m, "Regulares do relógio" if "relógio" in m["assunto"] else "")
        self.assertNotIn("u_", am.GRAVADAS.read_text(encoding="utf-8"))

    def test_chave_nao_muda_com_o_score(self):
        b = am.briefing(CLIENTE, 0.2, am.decidir(CLIENTE, FILA))
        outro = dict(b, risco_de_saida_60_dias_pct=99.0)
        self.assertEqual(am.chave_gravada(b, "desafio"), am.chave_gravada(outro, "desafio"))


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
