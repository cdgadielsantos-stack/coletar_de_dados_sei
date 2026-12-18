from ...database import Database

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
)

from PySide6.QtCore import Qt


class HistoricoPage(QWidget):

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        self.db = Database()

        execucoes = self.db.obter_historico_execucoes()

        titulo = QLabel("Histórico de Execuções")

        titulo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        titulo.setStyleSheet(
            """
            font-size: 26px;
            font-weight: bold;
            color: #E5E7EB;
            """
        )

        descricao = QLabel(
            "Acompanhamento dos monitoramentos realizados anteriormente"
        )

        descricao.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        # Tabela de histórico de execuções
        tabela_historico = QTableWidget()

        tabela_historico.setColumnCount(5)

        tabela_historico.setHorizontalHeaderLabels([
            "ID",
            "Data da execução",
            "Encontrados",
            "Novos",
            "Conhecidos",
        ])

        tabela_historico.setRowCount(len(execucoes))

        for linha, (
            id_execucao,
            data_execucao,
            encontrados,
            novos,
            conhecidos,
        ) in enumerate(execucoes):

            valores = (
                id_execucao,
                data_execucao,
                encontrados,
                novos,
                conhecidos,
            )

            for coluna, valor in enumerate(valores):
                tabela_historico.setItem(
                    linha,
                    coluna,
                    QTableWidgetItem(str(valor)),
                )

        tabela_historico.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(titulo)
        layout.addWidget(descricao)
        layout.addWidget(tabela_historico)