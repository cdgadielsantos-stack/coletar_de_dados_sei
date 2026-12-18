from datetime import date
from pathlib import Path
import sqlite3
from .models import Processo


DATABASE_PATH = Path("data") / "processos.db"


class Database:

    def obter_todos_processos(
        self,
    ) -> list[tuple[str, str, str, str, str]]:

        with self.conectar() as conexao:

            cursor = conexao.execute(
                """
                SELECT
                    numero_processo,
                    tipo,
                    categoria,
                    primeira_execucao,
                    ultima_execucao
                FROM processos
                ORDER BY ultima_execucao DESC
                """
            )

            return cursor.fetchall()

    def contar_processos(self) -> int:

        with self.conectar() as conexao:

            cursor = conexao.execute(
                """
                SELECT COUNT(*)
                FROM processos
                """
            )

            resultado = cursor.fetchone()

            return resultado[0]

    def contar_processos_relevantes(self) -> int:

            with self.conectar() as conexao:

                cursor = conexao.execute(
                    """
                    SELECT COUNT(*)
                    FROM processos
                    WHERE categoria IS NOT NULL
                    AND categoria <> 'OUTROS'
                    """
                )

                return cursor.fetchone()[0]

    def obter_processos_relevantes(
        self,
    ) -> list[tuple[str, str, str]]:

        with self.conectar() as conexao:

            cursor = conexao.execute(
                """
                SELECT
                    numero_processo,
                    categoria,
                    motivo_classificacao
                FROM processos
                WHERE categoria <> 'OUTROS'
                ORDER BY categoria
                """
            )

            return cursor.fetchall()

    def atualizar_classificacao(
        self,
        numero_processo: str,
        categoria: str,
        motivo: str,
    ) -> None:

        with self.conectar() as conexao:

            conexao.execute(
                """
                UPDATE processos
                SET
                    categoria = ?,
                    motivo_classificacao = ?
                WHERE numero_processo = ?
                """,
                (
                    categoria,
                    motivo,
                    numero_processo,
                ),
            )

            conexao.commit()

    def atualizar_ultima_execucao(
        self,
        numero_processo: str,
    ) -> None:

        hoje = date.today().isoformat()

        with self.conectar() as conexao:

            conexao.execute(
                """
                UPDATE processos
                SET ultima_execucao = ?
                WHERE numero_processo = ?
                """,
                (
                    hoje,
                    numero_processo,
                ),
            )

            conexao.commit()

    def obter_historico_execucoes(
            self,
        ) -> list[tuple[int, str, int, int, int]]:

            with self.conectar() as conexao:

                cursor = conexao.execute(
                    """
                    SELECT
                        id,
                        data_execucao,
                        processos_encontrados,
                        novos_processos,
                        processos_conhecidos
                    FROM execucoes
                    ORDER BY id DESC
                    """
                )

                return cursor.fetchall()

    def __init__(
        self,
        database_path: Path = DATABASE_PATH,
    ) -> None:

        self._database_path = Path(
            database_path
        )

        self._database_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def conectar(self) -> sqlite3.Connection:

        return sqlite3.connect(
            self._database_path
        )

    def criar_tabelas(self) -> None:

        with self.conectar() as conexao:

            conexao.execute(
                """
                CREATE TABLE IF NOT EXISTS processos (
                    numero_processo TEXT PRIMARY KEY,
                    tipo TEXT,
                    data_geracao TEXT,
                    categoria TEXT,
                    motivo_classificacao TEXT,
                    primeira_execucao TEXT,
                    ultima_execucao TEXT
                )
                """
            )

            conexao.commit()

            conexao.execute(
                """
                CREATE TABLE IF NOT EXISTS execucoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    data_execucao TEXT,
                    processos_encontrados INTEGER,
                    novos_processos INTEGER,
                    processos_conhecidos INTEGER
                )
                """
            )

    def inserir_processo(
        self,
        processo: Processo,
        categoria: str,
        motivo: str,
    ) -> None:

        hoje = date.today().isoformat()

        with self.conectar() as conexao:

            conexao.execute(
                """
                INSERT OR IGNORE INTO processos (
                    numero_processo,
                    tipo,
                    data_geracao,
                    categoria,
                    motivo_classificacao,
                    primeira_execucao,
                    ultima_execucao
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    processo.numero,
                    processo.tipo,
                    processo.data_geracao,
                    categoria,
                    motivo,
                    hoje,
                    hoje,
                ),
            )

            conexao.commit()

    def registrar_execucao(
        self,
        encontrados: int,
        novos: int,
        conhecidos: int,
    ) -> None:

        hoje = date.today().isoformat()

        with self.conectar() as conexao:

            conexao.execute(
                """
                INSERT INTO execucoes (
                    data_execucao,
                    processos_encontrados,
                    novos_processos,
                    processos_conhecidos
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    hoje,
                    encontrados,
                    novos,
                    conhecidos,
                ),
            )

            conexao.commit()

    def processo_existe(
        self,
        numero_processo: str,
    ) -> bool:

        with self.conectar() as conexao:

            cursor = conexao.execute(
                """
                SELECT 1
                FROM processos
                WHERE numero_processo = ?
                """,
                (numero_processo,),
            )

            return cursor.fetchone() is not None

    def obter_estatisticas_por_categoria(
        self,
    ) -> list[tuple[str, int]]:

        with self.conectar() as conexao:

            cursor = conexao.execute(
                """
                SELECT
                    categoria,
                    COUNT(*)
                FROM processos
                GROUP BY categoria
                ORDER BY COUNT(*) DESC
                """
            )

            return cursor.fetchall()

    def obter_ultima_execucao(self) -> str | None:

        with self.conectar() as conexao:

            cursor = conexao.execute(
                """
                SELECT data_execucao
                FROM execucoes
                ORDER BY id DESC
                LIMIT 1
                """
            )

            resultado = cursor.fetchone()

            return resultado[0] if resultado else None