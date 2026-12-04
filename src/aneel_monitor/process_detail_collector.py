from typing import TYPE_CHECKING

from .models import Processo
from .processo_repository import ProcessoRepository
from .sei_html_parser import parse_process_detail

if TYPE_CHECKING:
    from .sei_browser import SeiBrowser


class ProcessDetailCollector:
    def __init__(
        self,
        browser: "SeiBrowser",
        repository: ProcessoRepository | None = None,
        limit: int = 5,
    ) -> None:
        if limit < 1:
            raise ValueError("O limite de processos deve ser maior que zero.")
        self._browser = browser
        self._repository = repository or ProcessoRepository()
        self._limit = limit

    def collect(self, processos: list[Processo]) -> list[Processo]:
        selecionados = processos[: self._limit]
        total = len(selecionados)
        processados = 0
        htmls_gerados = 0
        jsons_gerados = 0
        detalhes = []

        for indice, processo in enumerate(selecionados, start=1):
            if not processo.url:
                raise ValueError(
                    f"Processo {processo.numero} não possui URL de consulta."
                )

            print(
                f"[{indice}/{total}] Abrindo processo "
                f"{processo.numero}..."
            )
            self._browser.abrir_url(processo.url)
            html = self._browser.capturar_html()
            self._repository.salvar_html(processo, html)
            htmls_gerados += 1
            print(f"[{indice}/{total}] HTML salvo.")

            detalhe = parse_process_detail(html, source_url=processo.url)
            if detalhe.numero != processo.numero:
                raise ValueError(
                    "O HTML retornou o processo "
                    f"{detalhe.numero}, mas era esperado {processo.numero}."
                )

            self._repository.salvar_json(detalhe)
            jsons_gerados += 1
            processados += 1
            detalhes.append(detalhe)
            print(f"[{indice}/{total}] JSON salvo.")

        print(f"Processos processados: {processados}")
        print(f"HTMLs gerados: {htmls_gerados}")
        print(f"JSONs gerados: {jsons_gerados}")
        return detalhes
