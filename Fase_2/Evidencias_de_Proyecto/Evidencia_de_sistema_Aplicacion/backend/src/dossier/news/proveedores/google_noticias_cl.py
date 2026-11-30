"""Google Noticias Chile: RSS de búsqueda en español para Chile, gratis y sin clave.

CHORE-2026-11-30-01. No es una API oficial: el formato lo documenta la comunidad y puede
cambiar. Si cambia, el cliente lo informa como ``ProveedorNoticiasError`` y el dossier sigue
con las demás fuentes. Los enlaces pasan por ``news.google.com``, que redirige a la nota.
"""
from __future__ import annotations

from datetime import UTC
from email.utils import parsedate_to_datetime

from dossier.news import client
from dossier.news.proveedores.base import ArticuloNoticia, ProveedorNoticias


def _fecha_iso(valor: str | None) -> str | None:
    """``pubDate`` (RFC 822, «Mon, 30 Nov 2026 12:30:00 GMT») a ISO 8601 en UTC."""
    if not valor:
        return None
    try:
        fecha = parsedate_to_datetime(valor)
    except (TypeError, ValueError):
        return None
    if fecha.tzinfo is None:
        fecha = fecha.replace(tzinfo=UTC)
    return fecha.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _articulo(crudo: dict[str, str | None]) -> ArticuloNoticia | None:
    titulo = crudo.get("title") or ""
    url = crudo.get("link") or ""
    if not titulo or not url:
        return None
    medio = crudo.get("source")
    # Google agrega « - Medio» al titular; sin quitarlo, el medio contaría para los homónimos.
    if medio and titulo.endswith(f" - {medio}"):
        titulo = titulo[: -len(f" - {medio}")].strip() or titulo
    # La <description> del RSS es HTML con enlaces, no una bajada: sin resumen real.
    return ArticuloNoticia(titulo=titulo, url=url, medio=medio, publicado=_fecha_iso(crudo.get("pubDate")))


class GoogleNoticiasChile(ProveedorNoticias):
    clave = "google_noticias_cl"
    nombre = "Google Noticias Chile"
    descripcion = "Prensa chilena y en español vía el RSS de Google Noticias. Gratis y sin clave; no es una API oficial."
    activo_por_defecto = True

    def buscar(self, consulta: str, *, limite: int) -> list[ArticuloNoticia]:
        if not (consulta or "").strip():
            return []
        notas = (_articulo(c) for c in client.search_google_noticias_cl(consulta))
        return [a for a in notas if a is not None][:limite]


PROVEEDOR = GoogleNoticiasChile()
