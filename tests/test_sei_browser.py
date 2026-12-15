import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from aneel_monitor.sei_browser import (
    PESQUISA_PUBLICA_URL,
    SeiBrowser,
)
from aneel_monitor.sei_html_parser import HtmlParseError


class SeiBrowserTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.output_path = (
            Path(self.temp_dir.name)
            / "resultados.html"
        )

        self.chrome_patcher = patch(
            "aneel_monitor.sei_browser.uc.Chrome"
        )

        self.mock_chrome = self.chrome_patcher.start()

        self.addCleanup(
            self.chrome_patcher.stop
        )

        self.browser = SeiBrowser(
            self.output_path
        )

        self.driver = self.mock_chrome.return_value

    def test_abre_pesquisa_publica(self):

        self.browser.abrir_pesquisa_publica()

        self.driver.get.assert_called_once_with(
            PESQUISA_PUBLICA_URL
        )

    def test_captura_e_salva_resultados(self):

        fixture = (
            Path(__file__).parent
            / "fixtures"
            / "search_results.html"
        )

        html = fixture.read_text(
            encoding="utf-8"
        )

        self.driver.page_source = html

        processos = self.browser.capturar_processos()

        self.assertEqual(
            self.output_path.read_text(
                encoding="utf-8"
            ),
            html,
        )

        self.assertEqual(
            len(processos),
            2,
        )

    def test_html_invalido(self):

        self.driver.page_source = (
            "<html><body>Sem resultados</body></html>"
        )

        with self.assertRaises(HtmlParseError):

            self.browser.capturar_processos()

        self.assertTrue(
            self.output_path.exists()
        )

    def test_fecha_navegador(self):

        self.browser.fechar()

        self.driver.quit.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()