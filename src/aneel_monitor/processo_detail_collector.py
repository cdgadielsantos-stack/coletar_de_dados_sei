from .models import Processo
from .sei_browser import SeiBrowser


class ProcessDetailCollector:

    def __init__(
        self,
        browser: SeiBrowser,
    ) -> None:
        self._browser = browser

    def coletar_html(
        self,
        processo: Processo,
    ) -> str:

        if not processo.url:
            raise ValueError(
                f"Processo {processo.numero} não possui URL."
            )

        self._browser.abrir_url(
            processo.url
        )

        return self._browser.capturar_html()