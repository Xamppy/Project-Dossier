"""CHORE-2026-11-30-01 · Integración: el agente de prensa con Google Noticias Chile.

Cruza el agente (consulta en paralelo, deduplicación, homónimos) y el adaptador sobre
``requests.get`` simulado, como en producción. Sin red.
"""
from __future__ import annotations

import requests

from dossier.news import agent, client
from dossier.news.agent import FuentePrensa, collect_press_mentions, filtrar_homonimos
from dossier.news.proveedores import registro

RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
<item>
  <title>{titulo} - Medio Uno</title>
  <link>https://news.google.com/rss/articles/{id}</link>
  <pubDate>Mon, 30 Nov 2026 12:30:00 GMT</pubDate>
  <source url="https://medio-uno.example">Medio Uno</source>
</item>
</channel></rss>
"""


class Respuesta:
    def __init__(self, contenido: bytes, status: int = 200):
        self.content = contenido
        self.status_code = status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")


def _solo_google() -> list[FuentePrensa]:
    return [FuentePrensa(registro.proveedores_instalados()["google_noticias_cl"], limite=10)]


def test_el_agente_entrega_las_menciones_con_su_procedencia(monkeypatch):
    def fake_get(url, params=None, headers=None, timeout=None):
        assert url == client.GOOGLE_NOTICIAS_CL_URL
        return Respuesta(RSS.format(titulo="Acme Prueba abre planta", id="a1").encode())

    monkeypatch.setattr(client.requests, "get", fake_get)
    resultado = collect_press_mentions('"Acme Prueba"', fuentes=_solo_google())

    assert not resultado.failed_providers
    (mencion,) = resultado.mentions
    assert mencion.headline == "Acme Prueba abre planta"
    assert mencion.source.source_name == "Google Noticias Chile"
    assert mencion.url == "https://news.google.com/rss/articles/a1"


def test_el_resumen_ausente_no_cuenta_para_homonimos(monkeypatch):
    # El titular no nombra al sujeto: el resumen genérico (con el medio) no debe salvarlo.
    monkeypatch.setattr(
        client.requests,
        "get",
        lambda *a, **k: Respuesta(RSS.format(titulo="Otra empresa anuncia cambios", id="b2").encode()),
    )
    resultado = collect_press_mentions('"Medio Uno"', fuentes=_solo_google())
    conservadas, descartadas = filtrar_homonimos(resultado.mentions, "Medio Uno")
    assert conservadas == [] and descartadas == 1


def test_un_fallo_http_se_anota_y_el_dossier_sigue(monkeypatch):
    agent.reiniciar_pausas()
    monkeypatch.setattr(client.requests, "get", lambda *a, **k: Respuesta(b"", status=500))
    resultado = collect_press_mentions('"Acme Prueba"', fuentes=_solo_google())
    assert resultado.mentions == []
    assert [f.provider for f in resultado.failed_providers] == ["google_noticias_cl"]
