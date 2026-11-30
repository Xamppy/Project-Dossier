"""CHORE-2026-11-30-01: la prensa de persona filtra homónimos con la regla de personas.

Con «Ana María Pérez González», una nota que dice «Ana María Pérez» entra al dossier.
"""
from __future__ import annotations

from datetime import UTC, datetime

from dossier.news import agent as agente_noticias
from dossier.schemas.dossier_executive_payload import PressMention, SourceCitation, SourceType
from dossier.schemas.person_research import PersonResearchRequest
from dossier.services import person_research_service as servicio

AHORA = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)


class Avance:
    def __init__(self):
        self.etapas: list[tuple[str, str, str | None]] = []

    def stage(self, etapa, estado, motivo=None):
        self.etapas.append((etapa, estado, motivo))


def _mencion(titular: str) -> PressMention:
    return PressMention(
        headline=titular,
        publisher="Diario de Prueba",
        published_date="2026-11-01T10:00:00Z",
        summary="Mencion de prensa en Diario de Prueba: " + titular,
        url="https://example.test/nota",
        source=SourceCitation(source_type=SourceType.news_provider, source_name="Prueba", retrieved_at=AHORA),
    )


def test_la_nota_sin_segundo_apellido_llega_al_dossier(monkeypatch):
    nota = _mencion("CMF multa a Ana María Pérez por transar acciones")
    monkeypatch.setattr(
        agente_noticias,
        "collect_press_mentions",
        lambda consulta, *, fuentes: agente_noticias.ResultadoRecoleccionPrensa(mentions=[nota]),
    )
    avance = Avance()
    req = PersonResearchRequest(full_name="Ana María Pérez González")
    menciones, _ = servicio._buscar_prensa(req, [], [object()], avance)
    assert menciones == [nota]
    assert avance.etapas[-1] == (servicio._ETAPA_PRENSA, "completed", None)
