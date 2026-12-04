import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from aneel_monitor.sei_browser import (
    MENSAGEM_AGUARDAR_USUARIO,
    PESQUISA_PUBLICA_URL,
    main,
)
from aneel_monitor.sei_html_parser import HtmlParseError


FIXTURE_PATH = Path(__file__).parent / "fixtures" / "search_results.html"


class SeiBrowserTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.output_path = Path(self.temp_dir.name) / "data" / "resultados.html"

    def test_runs_manual_search_saves_html_and_prints_processes(self):
        html = FIXTURE_PATH.read_text(encoding="utf-8")
        output = io.StringIO()

        with (
            patch("aneel_monitor.sei_browser.webdriver.Chrome") as chrome,
            patch(
                "aneel_monitor.process_detail_collector.ProcessDetailCollector.collect"
            ) as collect_details,
            patch("builtins.input", return_value="") as user_input,
            redirect_stdout(output),
        ):
            chrome.return_value.page_source = html
            main(self.output_path)

        chrome.return_value.get.assert_called_once_with(PESQUISA_PUBLICA_URL)
        user_input.assert_called_once_with()
        collect_details.assert_called_once()
        chrome.return_value.quit.assert_called_once_with()
        self.assertEqual(self.output_path.read_text(encoding="utf-8"), html)
        self.assertIn(MENSAGEM_AGUARDAR_USUARIO, output.getvalue())
        self.assertIn("Quantidade de processos encontrados: 2", output.getvalue())
        self.assertIn("48500.032872/2026-70", output.getvalue())
        self.assertIn("48500.032868/2026-10", output.getvalue())

    def test_saves_html_and_closes_browser_when_parsing_fails(self):
        output = io.StringIO()
        invalid_html = "<html><body>sem tabela de resultados</body></html>"

        with (
            patch("aneel_monitor.sei_browser.webdriver.Chrome") as chrome,
            patch(
                "aneel_monitor.process_detail_collector.ProcessDetailCollector.collect"
            ),
            patch("builtins.input", return_value=""),
            redirect_stdout(output),
        ):
            chrome.return_value.page_source = invalid_html
            with self.assertRaises(HtmlParseError):
                main(self.output_path)

        chrome.return_value.quit.assert_called_once_with()
        self.assertEqual(
            self.output_path.read_text(encoding="utf-8"),
            invalid_html,
        )


if __name__ == "__main__":
    unittest.main()
