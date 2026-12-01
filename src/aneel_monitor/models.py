from dataclasses import dataclass


@dataclass(frozen=True)
class Protocolo:
    processo_numero: str
    numero: str
    tipo: str | None
    data: str | None
    data_inclusao: str | None
    unidade: str | None


@dataclass(frozen=True)
class Andamento:
    data_hora: str
    unidade: str
    descricao: str


@dataclass(frozen=True)
class Processo:
    numero: str
    tipo: str
    data: str | None = None
    unidade: str | None = None
    url: str | None = None
    data_geracao: str | None = None
    interessados: tuple[str, ...] = ()
    protocolos: tuple[Protocolo, ...] = ()
    andamentos: tuple[Andamento, ...] = ()
