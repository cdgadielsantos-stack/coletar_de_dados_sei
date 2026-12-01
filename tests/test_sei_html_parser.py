import unittest
from pathlib import Path

from aneel_monitor.sei_html_parser import (
    HtmlParseError,
    parse_process_detail,
    parse_search_results,
)


FIXTURES_DIR = Path(__file__).parent / "fixtures"


class SearchResultsParserTests(unittest.TestCase):
    def test_extracts_processes_and_resolves_relative_urls(self):
        html = (FIXTURES_DIR / "search_results.html").read_bytes()

        processes = parse_search_results(
            html,
            base_url="https://sei.aneel.gov.br/sei/modulos/pesquisa/",
        )

        self.assertEqual(len(processes), 2)
        self.assertEqual(processes[0].numero, "48500.032872/2026-70")
        self.assertEqual(processes[0].tipo, "Outorga de Comercialização: Autorização")
        self.assertEqual(processes[0].unidade, "PROTOCOLO-GERAL")
        self.assertEqual(processes[0].data, "10/11/2026")
        self.assertEqual(
            processes[0].url,
            "https://sei.aneel.gov.br/sei/modulos/pesquisa/"
            "md_pesq_processo_exibir.php?sample=1",
        )
        self.assertEqual(processes[1].unidade, "ASC")

    def test_returns_empty_list_for_search_page_without_results(self):
        html = b'<table class="pesquisaResultado"><tbody></tbody></table>'

        self.assertEqual(parse_search_results(html), [])

    def test_rejects_html_without_results_table(self):
        with self.assertRaisesRegex(HtmlParseError, "Tabela de resultados"):
            parse_search_results("<html><body>sem tabela</body></html>")


class ProcessDetailParserTests(unittest.TestCase):
    def test_extracts_process_protocols_interested_parties_and_movements(self):
        html = (FIXTURES_DIR / "process_detail.html").read_bytes()

        process = parse_process_detail(
            html,
            source_url="https://sei.aneel.gov.br/sei/modulos/pesquisa/detalhe.html",
        )

        self.assertEqual(process.numero, "48500.032872/2026-70")
        self.assertEqual(process.tipo, "Outorga de Comercialização: Autorização")
        self.assertEqual(process.data_geracao, "10/11/2026")
        self.assertEqual(
            process.interessados,
            (
                "CAMARA DE COMERCIALIZACAO DE ENERGIA ELETRICA - CCEE",
                "Superintendência de Concessões, Permissões e Autorizações dos "
                "Serviços de Energia Elétrica",
            ),
        )
        self.assertEqual(len(process.protocolos), 1)
        self.assertEqual(process.protocolos[0].numero, "0503922")
        self.assertEqual(process.protocolos[0].tipo, "Nota")
        self.assertEqual(
            process.protocolos[0].processo_numero,
            "48500.032872/2026-70",
        )
        self.assertEqual(len(process.andamentos), 5)
        self.assertEqual(process.andamentos[0].unidade, "SCE")
        self.assertEqual(
            process.andamentos[2].descricao,
            "Processo remetido pela unidade PROTOCOLO-GERAL",
        )
        self.assertEqual(
            process.url,
            "https://sei.aneel.gov.br/sei/modulos/pesquisa/detalhe.html",
        )

    def test_rejects_html_without_process_header(self):
        with self.assertRaisesRegex(HtmlParseError, "Cabeçalho do processo"):
            parse_process_detail("<html><body>sem detalhe</body></html>")


if __name__ == "__main__":
    unittest.main()
