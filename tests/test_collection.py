import csv
import tempfile
import unittest
from pathlib import Path

from aneel_monitor.collection import ManifestError, read_manifest


class ReadManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)
        self.document = self.root / "documento.txt"
        self.document.write_text("Conteúdo fictício para demonstração.", encoding="utf-8")
        self.manifest = self.root / "processos.csv"

    def write_manifest(self, row):
        with self.manifest.open("w", encoding="utf-8", newline="") as csv_file:
            writer = csv.DictWriter(
                csv_file,
                fieldnames=(
                    "numero_processo",
                    "titulo_processo",
                    "data_processo",
                    "titulo_documento",
                    "caminho_documento",
                    "url_origem",
                ),
            )
            writer.writeheader()
            writer.writerow(row)

    def valid_row(self):
        return {
            "numero_processo": "00000.000001/2026-00",
            "titulo_processo": "Processo fictício",
            "data_processo": "2026-11-17",
            "titulo_documento": "Documento fictício",
            "caminho_documento": "documento.txt",
            "url_origem": "https://exemplo.invalid/processo",
        }

    def test_reads_relative_document_path_and_metadata(self):
        self.write_manifest(self.valid_row())

        items = read_manifest(self.manifest)

        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].process_number, "00000.000001/2026-00")
        self.assertEqual(items[0].process_date.isoformat(), "2026-11-17")
        self.assertEqual(items[0].document_path, self.document.resolve())

    def test_rejects_non_iso_process_date(self):
        row = self.valid_row()
        row["data_processo"] = "17/11/2026"
        self.write_manifest(row)

        with self.assertRaisesRegex(ManifestError, "data_processo"):
            read_manifest(self.manifest)

    def test_rejects_missing_document_file(self):
        row = self.valid_row()
        row["caminho_documento"] = "inexistente.pdf"
        self.write_manifest(row)

        with self.assertRaisesRegex(ManifestError, "arquivo não encontrado"):
            read_manifest(self.manifest)

    def test_rejects_non_http_source_url(self):
        row = self.valid_row()
        row["url_origem"] = "file:///documento"
        self.write_manifest(row)

        with self.assertRaisesRegex(ManifestError, "HTTP ou HTTPS"):
            read_manifest(self.manifest)


if __name__ == "__main__":
    unittest.main()
