from ...database import Database

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
)

from PySide6.QtCore import Qt


class DashboardPage(QWidget):

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)

        # Consulta os dados do SQLite
        self.db = Database()

        total_processos = self.db.contar_processos()
        total_relevantes = self.db.contar_processos_relevantes()
        ultima_execucao = self.db.obter_ultima_execucao()

        # Cria o título
        titulo = QLabel("Visão Geral")

        titulo = QLabel("Visão Geral")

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
            "Painel de acompanhamento regulatório da ANEEL"
        )

        descricao.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        indicador_processos = QLabel(
            f"Processos cadastrados: {total_processos}"
        )

        indicador_relevantes = QLabel(
            f"Processos relevantes: {total_relevantes}"
        )

        indicador_ultima_execucao = QLabel(
            f"Última execução: {ultima_execucao or 'Nenhuma'}"
        )

        estilo_cartao = """
            background-color: #292929;
            border: 1px solid #404040;
            border-radius: 12px;
            padding: 24px 12px;
            font-size: 17px;
            font-weight: bold;
        """

        for indicador, cor in (
            (indicador_processos, "#3B82F6"),
            (indicador_relevantes, "#22C55E"),
            (indicador_ultima_execucao, "#A78BFA"),
        ):
            indicador.setAlignment(Qt.AlignmentFlag.AlignCenter)
            indicador.setStyleSheet(
                estilo_cartao + f"color: {cor};"
            )

        indicador.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(titulo)
        layout.addWidget(descricao)

        layout_indicadores = QHBoxLayout()
        layout_indicadores.setSpacing(16)

        layout_indicadores.addWidget(indicador_processos)
        layout_indicadores.addWidget(indicador_relevantes)
        layout_indicadores.addWidget(indicador_ultima_execucao)

        layout.addLayout(layout_indicadores)
        # Tabela de processos relevantes
        tabela_processos = QTableWidget()

        tabela_processos.setColumnCount(3)

        tabela_processos.setHorizontalHeaderLabels([
            "Processo",
            "Categoria",
            "Motivo da classificação",
        ])

        processos_relevantes = self.db.obter_processos_relevantes()

        tabela_processos.setRowCount(len(processos_relevantes))

        for linha, (numero, categoria, motivo) in enumerate(processos_relevantes):

            tabela_processos.setItem(
                linha, 0, QTableWidgetItem(numero)
            )

            tabela_processos.setItem(
                linha, 1, QTableWidgetItem(categoria)
            )

            tabela_processos.setItem(
                linha, 2, QTableWidgetItem(motivo)
            )

        # Configuração das colunas
        tabela_processos.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Fixed
        )

        tabela_processos.setColumnWidth(0, 210)

        tabela_processos.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )

        tabela_processos.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(tabela_processos)

        # Estatísticas por categoria
        estatisticas = self.db.obter_estatisticas_por_categoria()

        titulo_estatisticas = QLabel(
            "Distribuição dos processos por categoria"
        )

        titulo_estatisticas.setStyleSheet(
            """
            font-size: 18px;
            font-weight: bold;
            color: #E5E7EB;
            padding: 10px;
            """
        )

        layout.addWidget(titulo_estatisticas)

        for categoria, quantidade in estatisticas:

            indicador_categoria = QLabel(
                f"{categoria}: {quantidade}"
            )

            indicador_categoria.setStyleSheet(
                """
                font-size: 15px;
                color: #D1D5DB;
                padding: 5px 15px;
                """
            )

            layout.addWidget(indicador_categoria)

        layout.addStretch()