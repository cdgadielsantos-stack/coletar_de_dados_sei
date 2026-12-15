import unittest

from aneel_monitor.models import Processo, Andamento
from aneel_monitor.classificador import ClassificadorRegulatorio


class TestClassificadorSetorial(unittest.TestCase):

    def setUp(self):
        self.classificador = ClassificadorRegulatorio()

    def test_distribuicao_no_tipo(self):
        processo = Processo(
            numero="TESTE-001",
            tipo="Qualidade do Serviço de Distribuição",
        )

        categoria, motivo, score = self.classificador.classificar(
            processo
        )

        self.assertEqual(categoria, "DISTRIBUICAO")
        self.assertEqual(score, 80)

    def test_distribuicao_no_andamento(self):
        processo = Processo(
            numero="TESTE-002",
            tipo="Processo Administrativo",
            andamentos=(
                Andamento(
                    data_hora="15/12/2026",
                    unidade="TESTE",
                    descricao="Análise da qualidade do serviço.",
                ),
            ),
        )

        categoria, motivo, score = self.classificador.classificar(
            processo
        )

        self.assertEqual(categoria, "DISTRIBUICAO")
        self.assertEqual(score, 75)

    def test_fiscalizacao_no_tipo(self):
        processo = Processo(
            numero="TESTE-003",
            tipo="Fiscalização Econômica e Financeira",
        )

        categoria, motivo, score = self.classificador.classificar(
            processo
        )

        self.assertEqual(categoria, "FISCALIZACAO")
        self.assertEqual(score, 70)

    def test_fiscalizacao_no_andamento(self):
        processo = Processo(
            numero="TESTE-004",
            tipo="Processo Administrativo",
            andamentos=(
                Andamento(
                    data_hora="15/12/2026",
                    unidade="TESTE",
                    descricao="Lavrado auto de infração.",
                ),
            ),
        )

        categoria, motivo, score = self.classificador.classificar(
            processo
        )

        self.assertEqual(categoria, "FISCALIZACAO")
        self.assertEqual(score, 65)


if __name__ == "__main__":
    unittest.main()