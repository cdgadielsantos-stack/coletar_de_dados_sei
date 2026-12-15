import re
import unicodedata
from .models import Processo


class ClassificadorRegulatorio:

    DISTRIBUICAO_TERMS = (
        "DISTRIBUIÇÃO",
        "CONCESSIONÁRIA",
        "DEC",
        "FEC",
        "QUALIDADE DO SERVIÇO",
        "PERDAS NÃO TÉCNICAS",
        "PERDAS COMERCIAIS",
        "BAIXA TENSÃO",
        "MÉDIA TENSÃO",
    )

    LIGHT_TERMS = (
        "LIGHT SERVICOS DE ELETRICIDADE",
        "LIGHT SERVIÇOS DE ELETRICIDADE",
        "LIGHT ENERGIA",
        "LIGHT SESA",
    )

    FISCALIZACAO_TERMS = (
        "FISCALIZAÇÃO",
        "MULTA",
        "AUTO DE INFRAÇÃO",
        "PROCESSO SANCIONADOR",
        "PENALIDADE",
    )


    def classificar(
        self,
        processo: Processo,
    ) -> tuple[str, str, int]:

        tipo = (
            processo.tipo or ""
        ).upper()

        interessados = " ".join(
            processo.interessados
        ).upper()

        textos = self.extrair_textos(
            processo
        )

        # LIGHT

        for termo in self.LIGHT_TERMS:

            fontes = self.localizar_termo(
                textos,
                termo
            )

            if "interessados" in fontes:

                return (
                    "LIGHT",
                    f"Interessado contém {termo}.",
                    100,
                )

            if "tipo" in fontes:

                return (
                    "LIGHT",
                    f"Tipo menciona {termo}.",
                    85,
                )

            if "andamentos" in fontes:

                return (
                    "LIGHT",
                    f"Andamento menciona {termo}.",
                    85,
                )

        # CONSULTA PÚBLICA

            fontes = self.localizar_termo(
                textos,
                "CONSULTA PÚBLICA",
            )

            if "tipo" in fontes:
                return (
                    "CONSULTA_PUBLICA",
                    "Tipo contém Consulta Pública.",
                    95,
                )

            if "andamentos" in fontes:
                return (
                    "CONSULTA_PUBLICA",
                    "Andamento menciona Consulta Pública.",
                    90,
                )

        # AUDIÊNCIA PÚBLICA

            fontes = self.localizar_termo(
                textos,
                "AUDIÊNCIA PÚBLICA",
            )

            if "tipo" in fontes:
                return (
                    "AUDIENCIA_PUBLICA",
                    "Tipo contém Audiência Pública.",
                    95,
                )

            if "andamentos" in fontes:
                return (
                    "AUDIENCIA_PUBLICA",
                    "Andamento menciona Audiência Pública.",
                    90,
                )

        # TOMADA DE SUBSÍDIOS

            fontes = self.localizar_termo(
                textos,
                "TOMADA DE SUBSÍDIOS",
            )

            if "tipo" in fontes:
                return (
                    "TOMADA_DE_SUBSIDIOS",
                    "Tipo contém Tomada de Subsídios.",
                    95,
                )

            if "andamentos" in fontes:
                return (
                    "TOMADA_DE_SUBSIDIOS",
                    "Andamento menciona Tomada de Subsídios.",
                    90,
                )

        # DISTRIBUICAO

        for termo in self.DISTRIBUICAO_TERMS:

            fontes = self.localizar_termo(
                textos,
                termo,
            )

            if "tipo" in fontes:
                return (
                    "DISTRIBUICAO",
                    f"Tipo contém {termo}.",
                    80,
                )

            if "andamentos" in fontes:
                return (
                    "DISTRIBUICAO",
                    f"Andamento menciona {termo}.",
                    75,
                )

        # FISCALIZACAO

        for termo in self.FISCALIZACAO_TERMS:

            fontes = self.localizar_termo(
                textos,
                termo,
            )

            if "tipo" in fontes:
                return (
                    "FISCALIZACAO",
                    f"Tipo contém {termo}.",
                    70,
                )

            if "andamentos" in fontes:
                return (
                    "FISCALIZACAO",
                    f"Andamento menciona {termo}.",
                    65,
                )

        # TARIFAS

        if "GESTÃO TARIFÁRIA" in tipo:

                return (
                    "TARIFAS",
                    "Tipo contém Gestão Tarifária.",
                    80,
                )

        return (
            "OUTROS",
            "Nenhuma regra encontrada.",
            10,
        )

    def extrair_textos(
        self,
        processo: Processo,
    ) -> dict[str, str]:

        tipo = processo.tipo or ""

        interessados = " ".join(
            processo.interessados
        )

        protocolos = " ".join(
            protocolo.tipo or ""
            for protocolo in processo.protocolos
        )

        andamentos = " ".join(
            andamento.descricao or ""
            for andamento in processo.andamentos
        )

        return {
            "tipo": tipo.upper(),
            "interessados": interessados.upper(),
            "protocolos": protocolos.upper(),
            "andamentos": andamentos.upper(),
        }

    def localizar_termo(
        self,
        textos: dict[str, str],
        termo: str,
    ) -> list[str]:

        def normalizar(texto: str) -> str:
            texto = unicodedata.normalize("NFKD", texto)

            texto = "".join(
                caractere
                for caractere in texto
                if not unicodedata.combining(caractere)
            )

            return texto.upper()

        termo_normalizado = normalizar(termo).strip()

        if not termo_normalizado:
            return []

        padrao = (
            r"(?<!\w)"
            + re.escape(termo_normalizado)
            + r"(?!\w)"
        )

        fontes_encontradas = []

        for fonte, conteudo in textos.items():

            conteudo_normalizado = normalizar(conteudo)

            if re.search(padrao, conteudo_normalizado):

                fontes_encontradas.append(fonte)

        return fontes_encontradas