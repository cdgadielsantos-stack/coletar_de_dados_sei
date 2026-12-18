from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
)

from PySide6.QtCore import Qt


class MonitoramentoPage(QWidget):

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)

        titulo = QLabel("Novo Monitoramento")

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
            "Configuração de pesquisas da ANEEL"
        )

        descricao.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(titulo)
        layout.addWidget(descricao)
        layout.addStretch()