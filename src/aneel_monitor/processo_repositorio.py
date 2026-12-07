import json
from dataclasses import asdict
from pathlib import Path

from .models import Processo


class ProcessoRepository:

    def __init__(
        self,
        base_path: Path | None = None,
    ) -> None:

        self._base_path = (
            Path("data/processos")
            if base_path is None
            else Path(base_path)
        )

        self._base_path.mkdir(
            parents=True,
            exist_ok=True,
        )

    def salvar_html(
        self,
        processo: Processo,
        html: str,
    ) -> Path:

        nome_arquivo = (
            processo.numero
            .replace("/", "_")
            .replace(".", "_")
        )

        caminho = (
            self._base_path /
            f"{nome_arquivo}.html"
        )

        caminho.write_text(
            html,
            encoding="utf-8",
        )

        return caminho

    def salvar_json(
        self,
        processo: Processo,
    ) -> Path:

        nome_arquivo = (
            processo.numero
            .replace("/", "_")
            .replace(".", "_")
        )

        json_path = Path("data/json")

        json_path.mkdir(
            parents=True,
            exist_ok=True,
        )

        caminho = (
            json_path /
            f"{nome_arquivo}.json"
        )

        caminho.write_text(
            json.dumps(
                asdict(processo),
                ensure_ascii=False,
                indent=4,
            ),
            encoding="utf-8",
        )

        return caminho