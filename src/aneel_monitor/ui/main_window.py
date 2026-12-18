from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QListWidget,
    QStackedWidget,
)

from .pages.dashboard_page import DashboardPage
from .pages.monitoramento_page import MonitoramentoPage
from .pages.processos_page import ProcessosPage
from .pages.historico_page import HistoricoPage


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "Monitor Regulatório ANEEL"
        )

        self.resize(1100, 700)

        # Widget principal
        central_widget = QWidget()

        self.setCentralWidget(
            central_widget
        )

        # Layout horizontal
        layout = QHBoxLayout(
            central_widget
        )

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

        # Adiciona os componentes ao layout
        layout.addWidget(self.menu)
        layout.addWidget(self.paginas)

        # Abre na Visão Geral
        self.menu.setCurrentRow(0)