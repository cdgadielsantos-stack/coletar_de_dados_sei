from .sei_html_parser import (
    parse_search_results,
    parse_process_detail,
)
from pathlib import Path

import undetected_chromedriver as uc
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.remote.webdriver import WebDriver

from .models import Processo


PESQUISA_PUBLICA_URL = (
    "https://sei.aneel.gov.br/sei/modulos/pesquisa/md_pesq_processo_pesquisar.php?acao_externa=protocolo_pesquisar&acao_origem_externa=protocolo_pesquisar&id_orgao_acesso_externo=0"
)
RESULTADOS_HTML_PATH = Path("data") / "resultados_renderizados.html"
MENSAGEM_AGUARDAR_USUARIO = (
    "Resolva o CAPTCHA e clique em Pesquisar. Depois pressione ENTER."
)


class SeiBrowser:
    def __init__(self, output_path: Path = RESULTADOS_HTML_PATH) -> None:
        options = Options()

        options.add_argument(
            "--disable-blink-features=AutomationControlled"
        )

        self._driver: WebDriver = uc.Chrome(
            options=options
        )

        self._driver.execute_cdp_cmd(
            "Page.addScriptToEvaluateOnNewDocument",
            {
                "source": """
                    Object.defineProperty(
                        navigator,
                        'webdriver',
                        {
                            get: () => undefined
                        }
                    );
                """
            }
        )

        self._output_path = Path(output_path)
        

    def abrir_pesquisa_publica(self) -> None:
        self._driver.get(PESQUISA_PUBLICA_URL)

    def aguardar_usuario(self) -> None:
        print(MENSAGEM_AGUARDAR_USUARIO)
        input()

    def capturar_processos(self) -> list[Processo]:
        html = self._driver.page_source
        self._output_path.parent.mkdir(parents=True, exist_ok=True)
        self._output_path.write_text(html, encoding="utf-8")
        return parse_search_results(html, base_url=PESQUISA_PUBLICA_URL)

    def abrir_url(self, url: str) -> None:
        self._driver.get(url)

    def capturar_html(self) -> str:
        return self._driver.page_source

    def fechar(self) -> None:
        self._driver.quit()


def main(output_path: Path = RESULTADOS_HTML_PATH) -> None:

    browser = SeiBrowser(output_path)

    from .database import Database

    db = Database()

    db.criar_tabelas()

    print("Banco SQLite criado com sucesso.")

    try:
        browser.abrir_pesquisa_publica()
        browser.aguardar_usuario()
        processos = browser.capturar_processos()
        from .processo_detail_collector import (
            ProcessDetailCollector
        )

        collector = ProcessDetailCollector(
            browser
        )

        from .processo_repositorio import (
            ProcessoRepository
        )

        repository = ProcessoRepository()

        from .classificador import (
            ClassificadorRegulatorio
        )

        classificador = (
            ClassificadorRegulatorio()
        )

        novos_processos = 0

        processos_conhecidos = 0


        for indice, processo in enumerate(
            processos[:5],
            start=1,
        ):

            print(
                f"\n[{indice}/5] "
                f"Processando "
                f"{processo.numero}"
            )

            html = collector.coletar_html(
                processo
            )

            caminho = repository.salvar_html(
                processo,
                html,
            )

            print(
                f"HTML salvo em: {caminho}"
            )

            processo_completo = (
                parse_process_detail(
                    html
                )
            )

            categoria, motivo, score = (
                classificador.classificar(
                    processo_completo
                )
            )

            textos = classificador.extrair_textos(
                processo_completo
            )

            print("\nFONTES ANALISADAS")

            for fonte, conteudo in textos.items():
                print(
                    f"{fonte.upper()}: "
                    f"{conteudo[:150]}"
                )

            print(
                f"Categoria: {categoria}"
            )

            print(
                f"Score: {score}"
            )

            print(
                f"Motivo: {motivo}"
            )

            ja_existe = db.processo_existe(
                processo_completo.numero
            )

            if ja_existe:

                processos_conhecidos += 1

                db.atualizar_ultima_execucao(
                    processo_completo.numero
                )

                db.atualizar_classificacao(
                    processo_completo.numero,
                    categoria,
                    motivo,
                )

                print(
                    f"Processo já conhecido: "
                    f"{processo_completo.numero}"
                )

            else:

                novos_processos += 1

                print(
                    f"NOVO processo: "
                    f"{processo_completo.numero}"
                )

                db.inserir_processo(
                    processo_completo,
                    categoria,
                    motivo,
                )

            caminho_json = (
                repository.salvar_json(
                    processo_completo
                )
            )

            print(
                f"JSON salvo em: "
                f"{caminho_json}"
            )

            print(
                f"Número: {processo_completo.numero}"
            )

            print(
                f"Tipo: {processo_completo.tipo}"
            )

            print(
                "Interessados: "
                f"{len(processo_completo.interessados)}"
            )

            print(
                "Protocolos: "
                f"{len(processo_completo.protocolos)}"
            )

            print(
                "Andamentos: "
                f"{len(processo_completo.andamentos)}"
            )
        print(f"Quantidade de processos encontrados: {len(processos)}")

        print("\n==============================")

        print("Resumo da execução")

        print(
            f"Processos encontrados: "
            f"{len(processos)}"
        )

        print(
            f"Novos processos: "
            f"{novos_processos}"
        )

        print(
            f"Processos já conhecidos: "
            f"{processos_conhecidos}"
        )

        db.registrar_execucao(
            encontrados=len(processos),
            novos=novos_processos,
            conhecidos=processos_conhecidos,
        )

        print(
            "\nExecução registrada no banco."
        )

        print(
    "\n=============================="
)

        print(
            "Resumo Regulatório"
        )

        estatisticas = (
            db.obter_estatisticas_por_categoria()
        )

        for categoria, quantidade in estatisticas:

            print(
                f"{categoria}: {quantidade}"
            )

        print(
            "=============================="
        )


        print("==============================")

        print(
            "\nProcessos Relevantes"
        )

        relevantes = (
            db.obter_processos_relevantes()
        )

        if not relevantes:

            print(
                "Nenhum processo relevante encontrado."
            )

        else:

            for (
                numero,
                categoria,
                motivo,
            ) in relevantes:

                print(
                    f"\n[{categoria}]"
                )

                print(
                    numero
                )

                print(
                    f"Motivo: {motivo}"
                )

        for processo in processos[:5]:
            print(
                f"- {processo.numero} | {processo.tipo} | "
                f"data: {processo.data or 'não informada'} | "
                f"unidade: {processo.unidade or 'não informada'}"
            )
    finally:
        browser.fechar()


if __name__ == "__main__":
    main()
