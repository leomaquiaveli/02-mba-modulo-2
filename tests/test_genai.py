import json
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from src import genai_mensagens_retencao as g


class TestRetencao(unittest.TestCase):
    def setUp(self):
        nomes = list(g.HIPOTESES) * 100 + sorted(g.EXCLUIR) + [next(iter(g.HIPOTESES))]
        self.seg = pd.DataFrame({"segmento": nomes, "user_id": range(len(nomes)),
                                 **dict.fromkeys(g.MEDIDAS, 1.)})
        self.s = self.seg[["user_id", "segmento"]].copy()
        self.s[g.SCORE] = self.s.user_id / 500
        self.f = self.s.copy()
        self.s["grupo"] = "B"
        self.f["trilha"] = ["desafio"] * 400 + ["sem contato"] * 2 + ["pagamento"]
        self.f.loc[100:139, "trilha"] = "sem mensagem (controle)"
        self.f["carencia"] = self.f.trilha == "pagamento"
        self.f["teste_alto_toque"] = ["fora"] * 360 + ["cs", "controle"] * 20 + ["fora"] * 3

    def dados(self):
        return g.preparar(self.seg, self.s, self.f)

    def test_duplicata_e_ausencia(self):
        for fila in (pd.concat([self.f, self.f.head(1)]), self.f.iloc[1:]):
            with self.assertRaises(ValueError):
                g.preparar(self.seg, self.s, fila)

    def test_score(self):
        self.f.loc[0, g.SCORE] = .5
        with self.assertRaises(ValueError):
            self.dados()

    def test_exclusoes(self):
        self.assertEqual(len(self.dados()), 360)
        self.f.loc[400, "trilha"] = "desafio"
        with self.assertRaises(ValueError):
            self.dados()

    def test_sorteio(self):
        e = self.dados()
        x = g.sortear(e)
        pd.testing.assert_frame_equal(x, g.sortear(e.sample(frac=1)))
        self.assertTrue(((x.braco == "padrao_cs") == (x.teste_alto_toque != "fora")).all())
        for _, b in x.groupby(["segmento", "faixa"], observed=True):
            self.assertLessEqual(abs((b.braco == "A").sum() - (b.braco == "B").sum()), 1)

    def test_prompt(self):
        x = g.sortear(self.dados())
        x["nome"] = x["email"] = "privado@exemplo.com"
        briefs = list(g.briefings(x))
        self.assertEqual(sum(b["pessoas"] for b in briefs), len(x))
        for b in briefs:
            self.assertNotRegex(g.prompt(b), "privado|user_id|@")
        with self.assertRaises(ValueError):
            list(g.briefings(x.head(5)))

    def test_validacao(self):
        for s in ("Cupom", "CPF", "a@b.com", "risco", "12345678901"):
            with self.assertRaises(ValueError):
                g.validar(dict(push="Desafio", assunto="Teste", email="Desafio " + s))

    def test_custo_retentativa(self):
        def resposta(m):
            return dict(usage=dict(prompt_tokens=20, completion_tokens=10),
                        choices=[dict(finish_reason="stop", message=dict(content=json.dumps(m)))])
        ok = dict(push="Desafio", assunto="Teste", email="Desafio de teste")
        with TemporaryDirectory() as d, patch.object(g, "chamar", side_effect=[
                resposta({}), resposta(ok)]):
            g.gerar([dict(pessoas=50)], Path(d), (2., 6.))
            doc = json.loads((Path(d) / "mensagens_geradas.json").read_text(encoding="utf8"))
            self.assertAlmostEqual(doc["exemplos"][0]["brl_por_destinatario"], .0002/50)

    def test_tema(self):
        with self.assertRaisesRegex(ValueError, "tema"):
            g.validar(dict(push="Desafio", assunto="Teste", email="Entre no desafio"),
                      "Regulares do relógio")

    def test_corte(self):
        self.f.loc[[0, 360], "teste_alto_toque"] = ["cs", "fora"]
        with self.assertRaisesRegex(ValueError, "Corte"):
            self.dados()

    def test_dados_influenciam_prompt(self):
        x = g.sortear(self.dados())
        antes = list(g.briefings(x))
        x[g.SCORE] *= .5
        x["treinos_mes_media"] *= 2
        depois = list(g.briefings(x))
        self.assertNotEqual(g.prompt(antes[1]), g.prompt(depois[1]))
        self.assertNotIn("variante", g.prompt(depois[1]))

    def test_controle_sem_mensagem(self):
        x = g.sortear(self.dados())
        self.assertFalse(x.user_id.between(100, 139).any())
        self.assertEqual((x.braco != "padrao_cs").sum(), 320)
        self.assertEqual(sum(b["pessoas"] for b in g.briefings(x)), 360)
        self.f.loc[100:139, "trilha"] = "desafio"
        with self.assertRaisesRegex(ValueError, "Controle sem mensagem"):
            self.dados()

    def test_controle_nao_pode_receber_cs(self):
        self.f.loc[[100, 360], "trilha"] = ["desafio", "sem mensagem (controle)"]
        with self.assertRaisesRegex(ValueError, "CS fora"):
            self.dados()


class TestPausa(unittest.TestCase):
    def setUp(self):
        self.s = pd.DataFrame(dict(user_id=range(100), grupo="A", renov_desligada=1,
                                   vence_na_janela=1, segmento=next(iter(g.HIPOTESES)),
                                   canal=["app_store", "web_pix"]*50, prob_churn_60d=.7))
        self.r = self.s[["user_id"]].assign(carencia_90d=0)

    def test_separacao(self):
        self.s.loc[0, "grupo"] = "B"
        self.s.loc[1, "segmento"] = "Afastando-se"
        self.s.loc[2, "segmento"] = "Sem treino na janela"
        self.r.loc[3, "carencia_90d"] = 1
        z = g.simular_pausa(self.s, self.r)
        self.assertEqual(set(z.user_id), set(range(4, 100)))
        for _, grupo in z.groupby("meio"):
            self.assertEqual((grupo.oferta == "pausa").sum(), 24)
        self.assertEqual(sum(b["pessoas"] for b in g.briefings_pausa(z)), 48)
        outro = g.simular_pausa(self.s.sample(frac=1), self.r)
        self.assertTrue(z.set_index("user_id").oferta.equals(outro.set_index("user_id").oferta))

    def test_falha_fechada(self):
        with self.assertRaises(ValueError):
            g.simular_pausa(self.s, self.r.iloc[1:])
        self.s.loc[1, "canal"] = "desconhecido"
        with self.assertRaises(ValueError):
            g.simular_pausa(self.s, self.r)

    def test_privacidade(self):
        z = g.simular_pausa(self.s, self.r)
        for b in g.briefings_pausa(z):
            self.assertNotRegex(g.prompt(dict(b, nome="Segredo", email="x@y")), "Segredo|@|user_id")
        with self.assertRaises(ValueError):
            list(g.briefings_pausa(z.head(10)))

    def test_mensagem(self):
        for texto in ("Posso pausar minha assinatura?", "Pausar a assinatura com desconto?",
                      "Pausar a assinatura por 30 dias?", "Pausar a assinatura de x@y?"):
            with self.assertRaises(ValueError):
                g.validar_pausa({"push": texto}, "push")
        with self.assertRaises(ValueError):
            g.validar_pausa({"site": "Pausar a assinatura?"}, "push")
