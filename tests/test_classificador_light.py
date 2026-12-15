import unittest

from aneel_monitor.models import Processo, Andamento
from aneel_monitor.classificador import ClassificadorRegulatorio


class TestClassificadorLight(unittest.TestCase):

    def setUp(self):
        self.classificador = ClassificadorRegulatorio()

    def test_light_como_interessada(self):

        processo = Processo(
            numero="TESTE-001",
            tipo="Processo Administrativo",
            interessados=(
                "LIGHT SERVIÇOS DE ELETRICIDADE S.A.",
            ),
        )

        categoria, motivo, score = (
            self.classificador.classificar(processo)
        )

        self.assertEqual(categoria, "LIGHT")
        self.assertEqual(score, 100)
        self.assertIn("Interessado", motivo)

    def test_light_em_andamento(self):

        processo = Processo(
            numero="TESTE-002",
            tipo="Processo Administrativo",
            andamentos=(
                Andamento(
                    data_hora="14/12/2026",
                    unidade="TESTE",
                    descricao=(
                        "Processo relacionado à "
                        "LIGHT SERVIÇOS DE ELETRICIDADE S.A."
                    ),
                ),
            ),
        )

        categoria, motivo, score = (
            self.classificador.classificar(processo)
        )

        self.assertEqual(categoria, "LIGHT")
        self.assertEqual(score, 85)
        self.assertIn("Andamento", motivo)

    def test_processo_sem_light(self):

        processo = Processo(
            numero="TESTE-003",
            tipo="Gestão Tarifária",
        )

        categoria, motivo, score = (
            self.classificador.classificar(processo)
        )

        self.assertEqual(categoria, "TARIFAS")
        self.assertEqual(score, 80)


if __name__ == "__main__":
    unittest.main()