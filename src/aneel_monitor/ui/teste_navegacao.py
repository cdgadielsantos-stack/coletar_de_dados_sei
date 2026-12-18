import sys

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QHBoxLayout,
    QListWidget,
    QStackedWidget,
)

from .pages.monitoramento_page import MonitoramentoPage
from .pages.processos_page import ProcessosPage
from .pages.historico_page import HistoricoPage
from .pages.dashboard_page import DashboardPage


class JanelaTeste(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "Monitor Regulatório - Teste de Navegação"
        )

        self.resize(1100, 700)

        layout = QHBoxLayout(self)

        # Menu lateral
        self.menu = QListWidget()

        self.menu.addItems([
            "Visão Geral",
            "Novo Monitoramento",
            "Processos",
            "Histórico",
        ])

        self.menu.setFixedWidth(220)

        # Área das páginas
        self.paginas = QStackedWidget()

        self.paginas.addWidget(
            DashboardPage()
        )

        self.paginas.addWidget(
            MonitoramentoPage()
        )

        self.paginas.addWidget(
            ProcessosPage()
        )

        self.paginas.addWidget(
            HistoricoPage()
        )

        # Conecta o menu às páginas
        self.menu.currentRowChanged.connect(
            self.paginas.setCurrentIndex
        )

        # Adiciona os componentes
        layout.addWidget(self.menu)
        layout.addWidget(self.paginas)

        # Seleciona a primeira página
        self.menu.setCurrentRow(0)


def main():

    app = QApplication(sys.argv)

    janela = JanelaTeste()
    janela.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()