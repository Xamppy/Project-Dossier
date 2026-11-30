"""Pruebas de estres - S3.2: agente de noticias.

Ver docs/dev/testing-policy.md §4: volumen, concurrencia, degradacion.
"""
from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor

import pytest

import dossier.news.client as cliente
from dossier.news.agent import collect_press_mentions
from dossier.news.client import ProveedorNoticiasError

# CHORE-2026-11-30-01: estas pruebas son de GDELT y NewsAPI; Google Noticias Chile responde vacío.
pytestmark = pytest.mark.usefixtures("google_noticias_sin_notas")


@pytest.fixture(autouse=True)
def _newsapi_con_clave(monkeypatch):
    """UX-ADMIN-02: NewsAPI sin clave ya no se consulta; estas pruebas la necesitan configurada.

    Los adaptadores llaman al cliente HTTP (``news/client.py``): ahí se reemplaza la red.
    """
    monkeypatch.setenv("NEWS_API_KEY", "clave-de-prueba")



def _articulos_gdelt(cantidad: int, duplicados_por: int) -> list[dict]:
    """`cantidad` articulos, repartidos en grupos de `duplicados_por` con la misma URL."""
    articulos = []
    for i in range(cantidad):
        grupo = i // duplicados_por
        articulos.append(
            {
                "url": f"https://medio.ejemplo.com/nota-{grupo}",
                "title": f"Nota numero {grupo}",
                "domain": "medio.ejemplo.com",
                "seendate": "20260910",
            }
        )
    return articulos


# --------------------------------------------------------------------------
# Volumen: cientos de articulos con muchos duplicados
# --------------------------------------------------------------------------

def test_volumen_cientos_de_articulos_con_duplicados_se_procesan_rapido(monkeypatch):
    monkeypatch.setattr(cliente, "search_gdelt_articles", lambda q, *, limite=10: _articulos_gdelt(600, 6))
    monkeypatch.setattr(cliente, "search_newsapi_articles", lambda q, *, limite=10: [])

    inicio = time.perf_counter()
    # UX-ADMIN-02: el agente recorta a «máximo de noticias» por fuente; aquí se pide todo.
    resultado = collect_press_mentions("Ana Perez", limite=600)
    transcurrido = time.perf_counter() - inicio

    assert len(resultado.mentions) == 100, "600 articulos en grupos de 6 duplicados deben colapsar a 100"
    assert transcurrido < 2.0, f"tardo {transcurrido:.2f}s procesando 600 articulos"


# --------------------------------------------------------------------------
# Concurrencia: muchas consultas del agente a la vez
# --------------------------------------------------------------------------

def test_concurrencia_muchas_consultas_simultaneas_sin_excepciones(monkeypatch):
    monkeypatch.setattr(cliente, "search_gdelt_articles", lambda q, *, limite=10: _articulos_gdelt(10, 2))
    monkeypatch.setattr(cliente, "search_newsapi_articles", lambda q, *, limite=10: [])

    errores: list[BaseException] = []
    resultados = []

    def trabajo(i):
        try:
            resultados.append(collect_press_mentions(f"Sujeto {i}"))
        except BaseException as exc:
            errores.append(exc)

    with ThreadPoolExecutor(max_workers=20) as pool:
        list(pool.map(trabajo, range(50)))

    assert not errores, f"{len(errores)} consulta(s) fallaron: {errores[:3]}"
    assert len(resultados) == 50
    assert all(len(r.mentions) == 5 for r in resultados)


# --------------------------------------------------------------------------
# Degradacion: un proveedor lento o caido
# --------------------------------------------------------------------------

def test_degradacion_proveedor_lento_no_bloquea_mas_alla_del_timeout(monkeypatch):
    def newsapi_lenta(q, *, limite=10):
        time.sleep(2.0)
        return []

    monkeypatch.setattr(cliente, "search_gdelt_articles", lambda q, *, limite=10: [
        {"url": "https://medio.ejemplo.com/nota", "title": "Nota rapida", "domain": "medio.ejemplo.com"}
    ])
    monkeypatch.setattr(cliente, "search_newsapi_articles", newsapi_lenta)

    inicio = time.perf_counter()
    resultado = collect_press_mentions("Ana Perez", timeout_seg=0.1)
    transcurrido = time.perf_counter() - inicio

    assert transcurrido < 1.0, f"el proveedor lento bloqueo la respuesta ({transcurrido:.2f}s)"
    assert len(resultado.mentions) == 1
    assert [f.provider for f in resultado.failed_providers] == ["news_api"]


def test_degradacion_ambos_proveedores_caidos_no_rompe_el_agente(monkeypatch):
    def caido(q, *, limite=10):
        raise ProveedorNoticiasError("proveedor caido")

    monkeypatch.setattr(cliente, "search_gdelt_articles", caido)
    monkeypatch.setattr(cliente, "search_newsapi_articles", caido)

    resultado = collect_press_mentions("Ana Perez")

    assert resultado.mentions == []
    assert len(resultado.failed_providers) == 2


# --------------------------------------------------------------------------
# CHORE-2026-11-27-01: GDELT saturado con muchos dossiers a la vez
# --------------------------------------------------------------------------


def test_concurrencia_el_turno_de_gdelt_deja_pasar_una_sola_consulta(monkeypatch):
    """Veinte búsquedas simultáneas: una sale a GDELT, las demás se omiten sin provocar 429."""
    llamadas = []

    class Respuesta:
        status_code = 200

        def raise_for_status(self):
            return None

        def json(self):
            return {"articles": []}

    def fake_get(*a, **k):
        llamadas.append(1)
        time.sleep(0.05)
        return Respuesta()

    monkeypatch.setattr(cliente.requests, "get", fake_get)

    def buscar(_):
        try:
            cliente.search_gdelt_articles("Acme")
            return "ok"
        except cliente.LimiteProveedorNoticias:
            return "omitida"

    with ThreadPoolExecutor(max_workers=20) as pool:
        estados = list(pool.map(buscar, range(20)))

    assert len(llamadas) == 1
    assert estados.count("ok") == 1
    assert estados.count("omitida") == 19


def test_concurrencia_gdelt_caido_queda_en_pausa_sin_romper_los_dossiers(monkeypatch):
    llamadas = []

    def caido(q, *, limite=10):
        llamadas.append(1)
        raise ProveedorNoticiasError("Error al consultar GDELT: ConnectTimeout")

    monkeypatch.setattr(cliente, "search_gdelt_articles", caido)
    monkeypatch.setattr(cliente, "search_newsapi_articles", lambda q, *, limite=10: [])

    with ThreadPoolExecutor(max_workers=30) as pool:
        resultados = list(pool.map(lambda _: collect_press_mentions("Ana Perez"), range(30)))
    antes = len(llamadas)
    collect_press_mentions("Ana Perez")

    assert len(resultados) == 30
    assert all(r.mentions == [] for r in resultados)
    assert len(llamadas) == antes, "tras los fallos, GDELT debía quedar en pausa"
