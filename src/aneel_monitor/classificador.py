from .models import Processo


class ClassificadorRegulatorio:

    LIGHT_TERMS = (
        "LIGHT SERVICOS DE ELETRICIDADE",
        "LIGHT SERVIÇOS DE ELETRICIDADE",
        "LIGHT ENERGIA",
        "LIGHT SESA",
    )

    def classificar(
        self,
        processo: Processo,
    ) -> tuple[str, str]:

        tipo = (
            processo.tipo or ""
        ).upper()

        interessados = " ".join(
            processo.interessados
        ).upper()

        # LIGHT

        for termo in self.LIGHT_TERMS:

            if termo in interessados:

                return (
                    "LIGHT",
                    f"Interessado contém {termo}.",
                )

        # CONSULTA PÚBLICA

        if "CONSULTA PÚBLICA" in tipo:

            return (
                "CONSULTA_PUBLICA",
                "Tipo contém Consulta Pública.",
            )

        # AUDIÊNCIA PÚBLICA

        if "AUDIÊNCIA PÚBLICA" in tipo:

            return (
                "AUDIENCIA_PUBLICA",
                "Tipo contém Audiência Pública.",
            )

        # TOMADA DE SUBSÍDIOS

        if "TOMADA DE SUBSÍDIOS" in tipo:

            return (
                "TOMADA_DE_SUBSIDIOS",
                "Tipo contém Tomada de Subsídios.",
            )

        # TARIFAS

        if "GESTÃO TARIFÁRIA" in tipo:

            return (
                "TARIFAS",
                "Tipo contém Gestão Tarifária.",
            )

        return (
            "OUTROS",
            "Nenhuma regra encontrada.",
        )