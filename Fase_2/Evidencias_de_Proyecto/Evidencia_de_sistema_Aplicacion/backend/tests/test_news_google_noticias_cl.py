"""CHORE-2026-11-30-01 · Google Noticias Chile: adaptador sobre el RSS de búsqueda, sin clave.

El RSS no es una API oficial: se prueba el parseo con un XML fijo y cada forma de fallo.
Ninguna prueba sale a la red (``requests.get`` simulado).
"""
from __future__ import annotations

import pytest
import requests

from dossier.news import client
from dossier.news.client import LimiteProveedorNoticias, ProveedorNoticiasError
from dossier.news.proveedores import registro
from dossier.services import news_sources as ns

RSS_FIJO = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/">
<channel>
<title>"Acme Prueba" - Google Noticias</title>
<item>
  <title>Acme Prueba abre una planta en Antofagasta - Medio Uno</title>
  <link>https://news.google.com/rss/articles/CBMiAAA?oc=5</link>
  <pubDate>Mon, 30 Nov 2026 12:30:00 GMT</pubDate>
  <description>&lt;a href="x"&gt;html&lt;/a&gt;</description>
  <source url="https://medio-uno.example">Medio Uno</source>
</item>
<item>
  <title>Acme Prueba informa resultados</title>
  <link>https://news.google.com/rss/articles/CBMiBBB?oc=5</link>
  <pubDate>fecha rota</pubDate>
</item>
<item>
  <title></title>
  <link>https://news.google.com/rss/articles/sin-titulo</link>
</item>
<item>
  <title>Sin enlace</title>
</item>
</channel>
</rss>
"""


class Respuesta:
    def __init__(self, contenido: bytes = RSS_FIJO, status: int = 200):
        self.content = contenido
        self.status_code = status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")


@pytest.fixture
def google():
    return registro.proveedores_instalados()["google_noticias_cl"]


@pytest.fixture
def llamadas(monkeypatch):
    registro_llamadas: list[dict] = []
    estado = {"respuesta": Respuesta()}

    def fake_get(url, params=None, headers=None, timeout=None):
        registro_llamadas.append({"url": url, "params": params, "timeout": timeout})
        if isinstance(estado["respuesta"], Exception):
            raise estado["respuesta"]
        return estado["respuesta"]

    monkeypatch.setattr(client.requests, "get", fake_get)
    registro_llamadas_estado = (registro_llamadas, estado)
    return registro_llamadas_estado


# --- Registro y ajustes -------------------------------------------------------------------


def test_esta_instalada_sin_clave_y_activa_por_defecto(google):
    assert google.nombre == "Google Noticias Chile"
    assert google.variable_clave is None
    assert google.activo_por_defecto is True
    assert google.configurado() is True
    assert registro.validar_proveedor(google) is None


def test_sin_ajustes_guardados_vale_para_todos_los_planes_sin_costo_ni_limite(google):
    ajuste = ns.ajuste_por_defecto(google)
    assert ajuste.enabled and ajuste.use_for_corporate and ajuste.use_for_person
    assert ajuste.min_depth == "basic"
    assert ajuste.plans == frozenset({"free", "pro", "enterprise"})
    assert (ajuste.extra_credits, ajuste.daily_limit) == (0, None)


@pytest.mark.parametrize("plan", ["free", "pro", "enterprise", None])
@pytest.mark.parametrize(("tipo", "profundidad"), [("person", "basic"), ("corporate", "basic"), ("corporate", "deep")])
def test_es_aplicable_en_cada_plan_y_tipo_de_dossier(plan, tipo, profundidad):
    instaladas = registro.proveedores_instalados()
    ajustes = ns.completar_ajustes(instaladas, {})
    elegidas = ns.seleccionar_fuentes(
        instaladas, ajustes, tipo=tipo, profundidad=profundidad, plan=plan, cobrar=True, contar_uso=False
    )
    google = [f for f in elegidas if f.proveedor.clave == "google_noticias_cl"]
    assert len(google) == 1
    assert google[0].creditos_extra == 0 and google[0].limite_diario is None


# --- Parseo -------------------------------------------------------------------------------


def test_parsea_el_rss_y_descarta_notas_sin_titulo_o_enlace(google, llamadas):
    notas = google.buscar('"Acme Prueba"', limite=10)
    assert len(notas) == 2
    primera, segunda = notas
    # Google agrega « - Medio» al titular: se quita cuando coincide con <source>.
    assert primera.titulo == "Acme Prueba abre una planta en Antofagasta"
    assert primera.medio == "Medio Uno"
    assert primera.url == "https://news.google.com/rss/articles/CBMiAAA?oc=5"
    assert primera.publicado == "2026-11-30T12:30:00Z"
    # La <description> es HTML de enlaces, no una bajada: no cuenta como resumen.
    assert primera.resumen is None
    assert segunda.medio is None and segunda.publicado is None and segunda.resumen is None


def test_consulta_chile_en_espanol_con_timeout_acotado(google, llamadas):
    registro_llamadas, _ = llamadas
    google.buscar("Acme Prueba", limite=10)
    (llamada,) = registro_llamadas
    assert llamada["url"] == "https://news.google.com/rss/search"
    assert llamada["params"] == {"q": "Acme Prueba", "hl": "es-419", "gl": "CL", "ceid": "CL:es-419"}
    assert llamada["timeout"] == (3.0, 6.0)


def test_respeta_el_limite(google, llamadas):
    assert len(google.buscar("Acme Prueba", limite=1)) == 1


def test_consulta_vacia_no_sale_a_la_red(google, llamadas):
    registro_llamadas, _ = llamadas
    assert google.buscar("  ", limite=5) == []
    assert registro_llamadas == []


# --- Fallos -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "respuesta",
    [
        Respuesta(status=503),
        Respuesta(contenido=b"<html><body>no es xml"),
        Respuesta(contenido=b"<rss><sin_channel/></rss>"),
        requests.ConnectionError("sin conexión"),
        requests.Timeout("lectura lenta"),
    ],
    ids=["http_503", "xml_invalido", "sin_channel", "sin_conexion", "timeout"],
)
def test_cada_fallo_es_error_del_proveedor(google, llamadas, respuesta):
    _, estado = llamadas
    estado["respuesta"] = respuesta
    with pytest.raises(ProveedorNoticiasError) as error:
        google.buscar("Acme Prueba", limite=5)
    assert not isinstance(error.value, LimiteProveedorNoticias)
    assert "news.google.com" not in str(error.value)


def test_429_es_limite_sin_reintento(google, llamadas):
    registro_llamadas, estado = llamadas
    estado["respuesta"] = Respuesta(status=429)
    with pytest.raises(LimiteProveedorNoticias):
        google.buscar("Acme Prueba", limite=5)
    assert len(registro_llamadas) == 1


def test_rechaza_entidades_xml_peligrosas(google, llamadas):
    _, estado = llamadas
    estado["respuesta"] = Respuesta(
        contenido=b'<?xml version="1.0"?><!DOCTYPE r [<!ENTITY a "aaaa"><!ENTITY b "&a;&a;&a;">]>'
        b"<rss><channel><item><title>&b;</title><link>https://x.example</link></item></channel></rss>"
    )
    with pytest.raises(ProveedorNoticiasError):
        google.buscar("Acme Prueba", limite=5)
