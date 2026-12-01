import re
from typing import TypeAlias
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

from .models import Andamento, Processo, Protocolo


HtmlInput: TypeAlias = str | bytes


class HtmlParseError(ValueError):
    """Raised when an SEI HTML page lacks the expected structure."""


def _text(element: Tag) -> str:
    return re.sub(r"\s+", " ", element.get_text(" ", strip=True)).strip()


def _table_label_values(table: Tag) -> dict[str, str]:
    values = {}
    for row in table.find_all("tr"):
        cells = row.find_all("td", recursive=False)
        if len(cells) < 2:
            continue

        label = cells[0].get_text(" ", strip=True).rstrip(":").casefold()
        if label:
            values[label] = _text(cells[1])
    return values


def _protocol_header_indexes(table: Tag) -> dict[str, int]:
    header_row = table.find("tr")
    if header_row is None:
        return {}

    indexes = {}
    for index, cell in enumerate(header_row.find_all("th", recursive=False)):
        label = _text(cell).casefold().rstrip(":")
        if label:
            indexes[label] = index
    return indexes


def _cell_value(cells: list[Tag], indexes: dict[str, int], label: str) -> str | None:
    index = indexes.get(label)
    if index is None or index >= len(cells):
        return None

    value = _text(cells[index])
    return value or None


def parse_search_results(html: HtmlInput, base_url: str | None = None) -> list[Processo]:
    """Parse process rows from an SEI search-results page or HTML fragment.

    Relative process links are returned as found in the HTML unless ``base_url``
    is provided, in which case they are resolved to absolute URLs.
    """
    soup = BeautifulSoup(html, "html.parser")
    results_table = soup.select_one("table.pesquisaResultado")
    if results_table is None:
        raise HtmlParseError("Tabela de resultados do SEI não encontrada.")

    processes = []
    for title_row in results_table.select("tr.pesquisaTituloRegistro"):
        title_cell = title_row.select_one("td.pesquisaTituloEsquerda")
        if title_cell is None:
            raise HtmlParseError("Linha de processo sem título ou número.")

        protocol_link = title_cell.select_one("a.protocoloNormal")
        number = (title_cell.get("data-prot") or "").strip()
        if not number and protocol_link is not None:
            number = _text(protocol_link)
        if not number:
            raise HtmlParseError("Processo sem número identificável.")

        if protocol_link is None or not protocol_link.get("href"):
            raise HtmlParseError(
                "Processo {} sem link de consulta.".format(number)
            )

        title_text = _text(title_cell)
        link_number = _text(protocol_link)
        type_text = title_text.rsplit(link_number, 1)[0].strip()
        process_type = re.sub(r"\s*n[ºo]\s*$", "", type_text, flags=re.IGNORECASE)
        if not process_type:
            raise HtmlParseError(
                "Processo {} sem tipo identificável.".format(number)
            )

        unit = None
        process_date = None
        metadata_row = title_row.find_next_sibling("tr")
        if metadata_row is not None:
            for cell in metadata_row.select("td.pesquisaMetatag"):
                label_element = cell.find("b")
                if label_element is None:
                    continue
                label = _text(label_element).rstrip(":").casefold()
                cell_text = _text(cell)
                value = cell_text[len(_text(label_element)):].lstrip(": ").strip()
                if label == "unidade":
                    unit = value or None
                elif label == "data":
                    process_date = value or None

        href = protocol_link["href"]
        process_url = urljoin(base_url, href) if base_url else href
        processes.append(
            Processo(
                numero=number,
                tipo=process_type,
                data=process_date,
                unidade=unit,
                url=process_url,
            )
        )

    return processes


def parse_process_detail(
    html: HtmlInput,
    source_url: str | None = None,
) -> Processo:
    """Parse process metadata, protocol rows and movements from a detail page."""
    soup = BeautifulSoup(html, "html.parser")
    header_table = soup.find("table", id="tblCabecalho")
    if header_table is None:
        raise HtmlParseError("Cabeçalho do processo não encontrado.")

    header = _table_label_values(header_table)
    number = header.get("processo", "")
    process_type = header.get("tipo", "")
    if not number or not process_type:
        raise HtmlParseError("Número ou tipo do processo não encontrado.")

    interested_cell = next(
        (
            row.find_all("td", recursive=False)[1]
            for row in header_table.find_all("tr")
            if len(row.find_all("td", recursive=False)) >= 2
            and _text(row.find_all("td", recursive=False)[0])
            .rstrip(":")
            .casefold()
            == "interessados"
        ),
        None,
    )
    interested_parties = ()
    if interested_cell is not None:
        interested_parties = tuple(
            party.strip()
            for party in interested_cell.get_text("\n", strip=True).splitlines()
            if party.strip()
        )

    protocols = []
    protocol_table = soup.find("table", id="tblDocumentos")
    if protocol_table is not None:
        indexes = _protocol_header_indexes(protocol_table)
        for row in protocol_table.find_all("tr"):
            if row.find("th") is not None:
                continue
            cells = row.find_all("td", recursive=False)
            protocol_number = _cell_value(cells, indexes, "processo / documento")
            if protocol_number is None:
                continue

            protocols.append(
                Protocolo(
                    processo_numero=number,
                    numero=protocol_number,
                    tipo=_cell_value(cells, indexes, "tipo"),
                    data=_cell_value(cells, indexes, "data"),
                    data_inclusao=_cell_value(cells, indexes, "data de inclusão"),
                    unidade=_cell_value(cells, indexes, "unidade"),
                )
            )

    movements = []
    history_table = soup.find("table", id="tblHistorico")
    if history_table is not None:
        for row in history_table.find_all("tr"):
            if row.find("th") is not None:
                continue
            cells = row.find_all("td", recursive=False)
            if len(cells) < 3:
                continue

            movement = Andamento(
                data_hora=_text(cells[0]),
                unidade=_text(cells[1]),
                descricao=_text(cells[2]),
            )
            if movement.data_hora and movement.unidade and movement.descricao:
                movements.append(movement)

    return Processo(
        numero=number,
        tipo=process_type,
        url=source_url,
        data_geracao=header.get("data de geração"),
        interessados=interested_parties,
        protocolos=tuple(protocols),
        andamentos=tuple(movements),
    )
