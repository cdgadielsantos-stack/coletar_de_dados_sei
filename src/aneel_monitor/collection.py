import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import List, Union
from urllib.parse import urlsplit


MANIFEST_COLUMNS = (
    "numero_processo",
    "titulo_processo",
    "data_processo",
    "titulo_documento",
    "caminho_documento",
    "url_origem",
)


class ManifestError(ValueError):
    pass


@dataclass(frozen=True)
class CollectionItem:
    process_number: str
    process_title: str
    process_date: date
    document_title: str
    document_path: Path
    source_url: str


def read_manifest(manifest_path: Union[str, Path]) -> List[CollectionItem]:
    manifest = Path(manifest_path)
    items = []

    with manifest.open(encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None:
            raise ManifestError("O CSV está vazio ou não contém cabeçalho.")

        missing_columns = [
            column for column in MANIFEST_COLUMNS if column not in reader.fieldnames
        ]
        if missing_columns:
            raise ManifestError(
                "Colunas obrigatórias ausentes: " + ", ".join(missing_columns)
            )

        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ManifestError(
                    "Linha {} contém mais valores do que colunas.".format(line_number)
                )

            values = {
                column: (row.get(column) or "").strip()
                for column in MANIFEST_COLUMNS
            }
            empty_columns = [
                column for column, value in values.items() if not value
            ]
            if empty_columns:
                raise ManifestError(
                    "Linha {}: campos obrigatórios vazios: {}.".format(
                        line_number, ", ".join(empty_columns)
                    )
                )

            try:
                process_date = date.fromisoformat(values["data_processo"])
            except ValueError:
                raise ManifestError(
                    "Linha {}: data_processo deve usar o formato AAAA-MM-DD.".format(
                        line_number
                    )
                )
            if process_date.isoformat() != values["data_processo"]:
                raise ManifestError(
                    "Linha {}: data_processo deve usar o formato AAAA-MM-DD.".format(
                        line_number
                    )
                )

            parsed_url = urlsplit(values["url_origem"])
            if parsed_url.scheme.lower() not in ("http", "https") or not parsed_url.netloc:
                raise ManifestError(
                    "Linha {}: url_origem deve ser um endereço HTTP ou HTTPS.".format(
                        line_number
                    )
                )

            document_path = Path(values["caminho_documento"])
            if not document_path.is_absolute():
                document_path = manifest.parent / document_path
            document_path = document_path.resolve()
            if not document_path.is_file():
                raise ManifestError(
                    "Linha {}: arquivo não encontrado: {}.".format(
                        line_number, values["caminho_documento"]
                    )
                )

            items.append(
                CollectionItem(
                    process_number=values["numero_processo"],
                    process_title=values["titulo_processo"],
                    process_date=process_date,
                    document_title=values["titulo_documento"],
                    document_path=document_path,
                    source_url=values["url_origem"],
                )
            )

    if not items:
        raise ManifestError("O CSV não contém documentos para importar.")

    return items
