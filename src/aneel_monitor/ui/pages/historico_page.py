from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
)

from PySide6.QtCore import Qt


class HistoricoPage(QWidget):

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)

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

        layout.addWidget(titulo)
        layout.addWidget(descricao)
        layout.addStretch()
