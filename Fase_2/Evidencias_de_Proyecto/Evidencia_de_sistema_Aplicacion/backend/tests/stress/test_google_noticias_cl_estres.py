"""CHORE-2026-11-30-01 · Estrés: Google Noticias Chile con volumen y con el proveedor lento.

Ver docs/dev/testing-policy.md §4. Sin red: ``requests.get`` simulado.
"""
from __future__ import annotations

import threading
import time

from dossier.news import agent, client
from dossier.news.agent import FuentePrensa, collect_press_mentions
from dossier.news.proveedores import registro


class Respuesta:
    status_code = 200

    def __init__(self, contenido: bytes):
        self.content = contenido

    def raise_for_status(self):
        return None


def _rss(cantidad: int) -> bytes:
    items = "".join(
        f"<item><title>Acme Prueba nota {i} - Medio {i % 7}</title>"
        f"<link>https://news.google.com/rss/articles/n{i}</link>"
        f"<pubDate>Mon, 30 Nov 2026 12:30:00 GMT</pubDate>"
        f'<source url="https://m{i % 7}.example">Medio {i % 7}</source></item>'
        for i in range(cantidad)
    )
    return f'<?xml version="1.0"?><rss version="2.0"><channel>{items}</channel></rss>'.encode()


def _google() -> FuentePrensa:
    return FuentePrensa(registro.proveedores_instalados()["google_noticias_cl"], limite=50)


def test_un_rss_de_5000_notas_se_parsea_rapido_y_respeta_el_limite(monkeypatch):
    contenido = _rss(5000)
    monkeypatch.setattr(client.requests, "get", lambda *a, **k: Respuesta(contenido))
    inicio = time.monotonic()
    notas = registro.proveedores_instalados()["google_noticias_cl"].buscar("Acme Prueba", limite=50)
    assert time.monotonic() - inicio < 2.0
    assert len(notas) == 50


def test_un_proveedor_lento_no_pasa_del_plazo_total(monkeypatch):
    agent.reiniciar_pausas()
    soltar = threading.Event()

    def lento(*a, **k):
        soltar.wait(5)
        return Respuesta(_rss(1))

    monkeypatch.setattr(client.requests, "get", lento)
    inicio = time.monotonic()
    resultado = collect_press_mentions('"Acme Prueba"', fuentes=[_google()], timeout_seg=0.3)
    transcurrido = time.monotonic() - inicio
    soltar.set()
    assert transcurrido < 1.5
    assert [f.provider for f in resultado.failed_providers] == ["google_noticias_cl"]
    agent.reiniciar_pausas()
