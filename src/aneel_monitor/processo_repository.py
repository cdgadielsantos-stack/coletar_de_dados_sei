import json
import re
from pathlib import Path

from .models import Processo


class ProcessoRepository:
    def __init__(self, data_directory: Path = Path("data")) -> None:
        self._data_directory = Path(data_directory)

    def salvar_html(self, processo: Processo, html: str) -> Path:
        path = self._process_path(processo, ".html")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html, encoding="utf-8")
        return path

    def salvar_json(self, processo: Processo) -> Path:
        path = self._json_path(processo)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "numero": processo.numero,
            "tipo": processo.tipo,
            "data_geracao": processo.data_geracao,
            "interessados": list(processo.interessados),
            "protocolos": [
                {
                    "processo_numero": protocolo.processo_numero,
                    "numero": protocolo.numero,
                    "tipo": protocolo.tipo,
                    "data": protocolo.data,
                    "data_inclusao": protocolo.data_inclusao,
                    "unidade": protocolo.unidade,
                }
                for protocolo in processo.protocolos
            ],
            "andamentos": [
                {
                    "data_hora": andamento.data_hora,
                    "unidade": andamento.unidade,
                    "descricao": andamento.descricao,
                }
                for andamento in processo.andamentos
            ],
        }
        path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return path

    def _json_path(self, processo: Processo) -> Path:
        return self._process_path(processo, ".json", "json")

    def _process_path(
        self,
        processo: Processo,
        suffix: str,
        directory: str = "processos",
    ) -> Path:
        safe_number = re.sub(r"[^A-Za-z0-9._]+", "_", processo.numero).strip(
            "._"
        )
        if not safe_number:
            raise ValueError("Número do processo inválido para nome de arquivo.")
        return self._data_directory / directory / f"{safe_number}{suffix}"
