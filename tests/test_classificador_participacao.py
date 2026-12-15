import unittest

from aneel_monitor.models import Processo, Andamento
from aneel_monitor.classificador import ClassificadorRegulatorio


class TestClassificadorParticipacao(unittest.TestCase):

    def setUp(self):
        self.classificador = ClassificadorRegulatorio()

    def criar_processo(self, descricao):
        return Processo(
            numero="TESTE-PARTICIPACAO",
            tipo="Processo Administrativo",
            andamentos=(
                Andamento(
                    data_hora="15/12/2026",
                    unidade="TESTE",
                    descricao=descricao,
                ),
            ),
        )

    def test_consulta_publica(self):
        processo = self.criar_processo(
            "Aberta Consulta Pública para contribuições."
        )

        categoria, motivo, score = (
            self.classificador.classificar(processo)
        )

        self.assertEqual(categoria, "CONSULTA_PUBLICA")
        self.assertEqual(score, 90)
        self.assertIn("Andamento", motivo)

    def test_audiencia_publica(self):
        processo = self.criar_processo(
            "Realização de Audiência Pública."
        )

        categoria, motivo, score = (
            self.classificador.classificar(processo)
        )

        self.assertEqual(categoria, "AUDIENCIA_PUBLICA")
        self.assertEqual(score, 90)
        self.assertIn("Andamento", motivo)

    def test_tomada_subsidios(self):
        processo = self.criar_processo(
            "Iniciada Tomada de Subsídios."
        )

        categoria, motivo, score = (
            self.classificador.classificar(processo)
        )

        self.assertEqual(categoria, "TOMADA_DE_SUBSIDIOS")
        self.assertEqual(score, 90)
        self.assertIn("Andamento", motivo)


if __name__ == "__main__":
    unittest.main()
