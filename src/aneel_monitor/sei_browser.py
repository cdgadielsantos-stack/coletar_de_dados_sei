from pathlib import Path

from selenium import webdriver
from selenium.webdriver.remote.webdriver import WebDriver

from .models import Processo
from .process_detail_collector import ProcessDetailCollector
from .sei_html_parser import parse_search_results


PESQUISA_PUBLICA_URL = (
    "https://sei.aneel.gov.br/sei/modulos/pesquisa/md_pesq_processo_pesquisar.php?acao_externa=protocolo_pesquisar&acao_origem_externa=protocolo_pesquisar&id_orgao_acesso_externo=0"
)
RESULTADOS_HTML_PATH = Path("data") / "resultados_renderizados.html"
MENSAGEM_AGUARDAR_USUARIO = (
    "Resolva o CAPTCHA e clique em Pesquisar. Depois pressione ENTER."
)


class SeiBrowser:
    def __init__(self, output_path: Path = RESULTADOS_HTML_PATH) -> None:
        self._driver: WebDriver = webdriver.Chrome()
        self._output_path = Path(output_path)

    def abrir_pesquisa_publica(self) -> None:
        self.abrir_url(PESQUISA_PUBLICA_URL)

    def abrir_url(self, url: str) -> None:
        self._driver.get(url)

    def aguardar_usuario(self) -> None:
        print(MENSAGEM_AGUARDAR_USUARIO)
        input()

    def capturar_processos(self) -> list[Processo]:
        html = self.capturar_html()
        self._output_path.parent.mkdir(parents=True, exist_ok=True)
        self._output_path.write_text(html, encoding="utf-8")
        return parse_search_results(html, base_url=PESQUISA_PUBLICA_URL)

    def capturar_html(self) -> str:
        return self._driver.page_source

    def fechar(self) -> None:
        self._driver.quit()


def main(output_path: Path = RESULTADOS_HTML_PATH) -> None:
    browser = SeiBrowser(output_path)
    try:
        browser.abrir_pesquisa_publica()
        browser.aguardar_usuario()
        processos = browser.capturar_processos()
        print(f"Quantidade de processos encontrados: {len(processos)}")
        for processo in processos[:5]:
            print(
                f"- {processo.numero} | {processo.tipo} | "
                f"data: {processo.data or 'não informada'} | "
                f"unidade: {processo.unidade or 'não informada'}"
            )
        ProcessDetailCollector(browser).collect(processos)
    finally:
        browser.fechar()


if __name__ == "__main__":
    main()
