import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock

from aneel_monitor.models import Andamento, Processo, Protocolo
from aneel_monitor.process_detail_collector import ProcessDetailCollector
from aneel_monitor.processo_repository import ProcessoRepository


FIXTURE_PATH = Path(__file__).parent / "fixtures" / "process_detail.html"
FIXTURE_PROCESS_NUMBER = "48500.032872/2026-70"


class ProcessoRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.repository = ProcessoRepository(Path(self.temp_dir.name))
        self.processo = Processo(
            numero=FIXTURE_PROCESS_NUMBER,
            tipo="Processo de teste",
            data_geracao="01/12/2026",
            interessados=("Light",),
            protocolos=(
                Protocolo(
                    processo_numero=FIXTURE_PROCESS_NUMBER,
                    numero="DOC-1",
                    tipo="Ofício",
                    data="01/12/2026",
                    data_inclusao="01/12/2026",
                    unidade="ANEEL",
                ),
            ),
            andamentos=(
                Andamento(
                    data_hora="01/12/2026 10:00",
                    unidade="ANEEL",
                    descricao="Documento incluído",
                ),
            ),
        )

    def test_saves_html_and_structured_json(self):
        html_path = self.repository.salvar_html(self.processo, "<html></html>")
        json_path = self.repository.salvar_json(self.processo)

        self.assertEqual(
            html_path.name,
            "48500.032872_2026_70.html",
        )
        self.assertEqual(
            json_path.name,
            "48500.032872_2026_70.json",
        )
        self.assertEqual(html_path.read_text(encoding="utf-8"), "<html></html>")
        payload = json.loads(json_path.read_text(encoding="utf-8"))
        self.assertEqual(payload["numero"], FIXTURE_PROCESS_NUMBER)
        self.assertEqual(payload["interessados"], ["Light"])
        self.assertEqual(payload["protocolos"][0]["numero"], "DOC-1")
        self.assertEqual(
            payload["andamentos"][0]["descricao"],
            "Documento incluído",
        )


class ProcessDetailCollectorTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.repository = ProcessoRepository(Path(self.temp_dir.name))
        self.browser = Mock()
        self.processos = [
            Processo(
                numero=f"48500.00000{indice}/2026-{indice:02d}",
                tipo="Processo de teste",
                url=f"https://example.invalid/processo/{indice}",
            )
            for indice in range(1, 7)
        ]
        fixture_html = FIXTURE_PATH.read_text(encoding="utf-8")
        self.browser.capturar_html.side_effect = [
            fixture_html.replace(
                FIXTURE_PROCESS_NUMBER,
                processo.numero,
            )
            for processo in self.processos
        ]

    def test_processes_only_first_five_and_saves_html_and_json(self):
        output = io.StringIO()
        collector = ProcessDetailCollector(
            self.browser,
            self.repository,
        )

        with redirect_stdout(output):
            details = collector.collect(self.processos)

        self.assertEqual(len(details), 5)
        self.assertEqual(self.browser.abrir_url.call_count, 5)
        self.assertEqual(
            self.browser.abrir_url.call_args_list[0].args[0],
            self.processos[0].url,
        )
        self.assertEqual(
            self.browser.abrir_url.call_args_list[-1].args[0],
            self.processos[4].url,
        )
        html_files = list(
            (Path(self.temp_dir.name) / "processos").glob("*.html")
        )
        json_files = list((Path(self.temp_dir.name) / "json").glob("*.json"))
        self.assertEqual(len(html_files), 5)
        self.assertEqual(len(json_files), 5)
        self.assertIn("Processos processados: 5", output.getvalue())
        self.assertIn("HTMLs gerados: 5", output.getvalue())
        self.assertIn("JSONs gerados: 5", output.getvalue())

    def test_rejects_process_without_url(self):
        collector = ProcessDetailCollector(self.browser, self.repository)
        process_without_url = Processo(
            numero="48500.000001/2026-01",
            tipo="Processo de teste",
        )

        with self.assertRaisesRegex(ValueError, "não possui URL"):
            collector.collect([process_without_url])

        self.browser.abrir_url.assert_not_called()


if __name__ == "__main__":
    unittest.main()
