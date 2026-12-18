from ...database import Database


from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QLineEdit,
    QComboBox,
)

from PySide6.QtCore import Qt


class ProcessosPage(QWidget):

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)

        self.db = Database()

        processos = self.db.obter_todos_processos()

        titulo = QLabel("Processos")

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
            "Consulta e análise dos processos regulatórios armazenados"
        )

        descricao.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        campo_pesquisa = QLineEdit()

        campo_pesquisa.setPlaceholderText(
            "Pesquisar pelo número do processo..."
        )

        campo_pesquisa.setClearButtonEnabled(True)

        # Filtro por categoria
        filtro_categoria = QComboBox()

        filtro_categoria.addItem("Todas as categorias")

        categorias = sorted({
            processo[2]
            for processo in processos
            if processo[2]
        })

        filtro_categoria.addItems(categorias)

        # Tabela de todos os processos
        tabela_processos = QTableWidget()

        tabela_processos.setColumnCount(5)

        tabela_processos.setHorizontalHeaderLabels([
            "Número do processo",
            "Tipo",
            "Categoria",
            "Primeira execução",
            "Última execução",
        ])

        tabela_processos.setRowCount(len(processos))

        for linha, (
            numero,
            tipo,
            categoria,
            primeira_execucao,
            ultima_execucao,
        ) in enumerate(processos):

            valores = (
                numero,
                tipo,
                categoria,
                primeira_execucao,
                ultima_execucao,
            )

            for coluna, valor in enumerate(valores):
                tabela_processos.setItem(
                    linha,
                    coluna,
                    QTableWidgetItem(str(valor or "")),
                )

        # Ajustar largura das colunas
        tabela_processos.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        # Número do processo: largura fixa
        tabela_processos.horizontalHeader().setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.Fixed
        )

        tabela_processos.setColumnWidth(0, 210)

        # Tipo: ocupa o espaço restante
        tabela_processos.horizontalHeader().setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Stretch
        )

        # Outras colunas: ajustadas ao conteúdo
        for coluna in (2, 3, 4):
            tabela_processos.horizontalHeader().setSectionResizeMode(
                coluna,
                QHeaderView.ResizeMode.ResizeToContents
            )

                # Filtrar processos pelo número
        def filtrar_processos():
            texto = campo_pesquisa.text().strip().lower()
            categoria_selecionada = filtro_categoria.currentText()

            for linha in range(tabela_processos.rowCount()):
                item_numero = tabela_processos.item(linha, 0)
                item_categoria = tabela_processos.item(linha, 2)

                numero = item_numero.text().lower() if item_numero else ""
                categoria = item_categoria.text() if item_categoria else ""

                corresponde_numero = texto in numero

                corresponde_categoria = (
                    categoria_selecionada == "Todas as categorias"
                    or categoria == categoria_selecionada
                )

                tabela_processos.setRowHidden(
                    linha,
                    not (corresponde_numero and corresponde_categoria)
                )

        campo_pesquisa.textChanged.connect(
            lambda _texto: filtrar_processos()
        )

        filtro_categoria.currentTextChanged.connect(
            lambda _categoria: filtrar_processos()
        )

        layout.addWidget(titulo)
        layout.addWidget(descricao)
        layout.addWidget(campo_pesquisa)
        layout.addWidget(filtro_categoria)
        layout.addWidget(tabela_processos)
