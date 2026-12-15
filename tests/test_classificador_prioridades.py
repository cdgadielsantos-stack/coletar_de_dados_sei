import unittest

from aneel_monitor.models import Processo, Andamento
from aneel_monitor.classificador import ClassificadorRegulatorio


class TestClassificadorPrioridades(unittest.TestCase):

    def setUp(self):
        self.classificador = ClassificadorRegulatorio()

    def test_light_e_consulta_publica(self):

        processo = Processo(
            numero="TESTE-PRIORIDADE-001",
            tipo="Consulta Pública",
            interessados=(
                "LIGHT SERVIÇOS DE ELETRICIDADE S.A.",
            ),
        )

        categoria, motivo, score = (
            self.classificador.classificar(processo)
        )

        self.assertEqual(categoria, "LIGHT")
        self.assertEqual(score, 100)

    def test_distribuicao_e_fiscalizacao(self):

        processo = Processo(
            numero="TESTE-PRIORIDADE-002",
            tipo="Fiscalização da Distribuição",
        )

        categoria, motivo, score = (
            self.classificador.classificar(processo)
        )

        self.assertEqual(categoria, "DISTRIBUICAO")
        self.assertEqual(score, 80)

    def test_tarifas_e_consulta_publica(self):

        processo = Processo(
            numero="TESTE-PRIORIDADE-003",
            tipo="Gestão Tarifária",
            andamentos=(
                Andamento(
                    data_hora="15/12/2026",
                    unidade="TESTE",
                    descricao=(
                        "Aberta Consulta Pública "
                        "para recebimento de contribuições."
                    ),
                ),
            ),
        )

        categoria, motivo, score = (
            self.classificador.classificar(processo)
        )

        self.assertEqual(categoria, "CONSULTA_PUBLICA")
        self.assertEqual(score, 90)


if __name__ == "__main__":
    unittest.main()