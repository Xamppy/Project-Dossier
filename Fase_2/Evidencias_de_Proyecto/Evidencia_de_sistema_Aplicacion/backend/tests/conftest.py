"""Configuración compartida de pruebas.

Dos cosas pasan aquí:

1. Cada prueba recibe su marcador según la carpeta en que vive. Nadie tiene que
   acordarse de escribir `@pytest.mark.unit` a mano.
2. Se fijan las variables de entorno mínimas para que importar la aplicación no
   falle, y se garantiza que ninguna prueba salga a la red de verdad.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

TESTS_ROOT = Path(__file__).parent

# Carpeta -> marcador. Lo que está en la raíz de tests/ es unitario.
CARPETA_A_MARCADOR = {
    "integration": "integration",
    "stress": "stress",
    "security": "security",
}


def pytest_collection_modifyitems(items):
    """Marca cada prueba según dónde vive."""
    for item in items:
        try:
            relativa = Path(item.fspath).relative_to(TESTS_ROOT)
        except ValueError:
            continue
        carpeta = relativa.parts[0] if len(relativa.parts) > 1 else ""
        item.add_marker(CARPETA_A_MARCADOR.get(carpeta, "unit"))


@pytest.fixture(scope="session", autouse=True)
def entorno_de_pruebas():
    """Entorno mínimo y explícito.

    Sin esto, importar `dossier.api.app` puede fallar o, peor, tomar la
    configuración real del desarrollador. Los trabajadores en segundo plano se
    apagan: una prueba no debe arrancar hilos que consultan calendarios.

    Deliberadamente NO se fija `DOSSIER_CHARGE_CREDITS`: por omisión el cobro
    está activo y las pruebas de `test_credit_policy.py` verifican justamente
    eso. Apagarlo aquí las volvería verdes sin probar nada.

    "No fijarla" no basta por sí solo: `dossier.api.app` llama `load_env()` a
    nivel de módulo (línea de import), y algunas pruebas (p. ej.
    `tests/integration/test_dossier_stream_route.py`,
    `tests/security/test_dossier_stream_seguridad.py`) importan ese módulo.
    pytest importa todos los módulos de prueba en la fase de recolección,
    antes de que este fixture corra siquiera una vez — así que si el `.env`
    real del desarrollador trae `DOSSIER_CHARGE_CREDITS=false` (como en
    `backend/.env`, pensado para demos), `load_dotenv()` ya la dejó en
    `os.environ` antes de este punto, y quedaba ahí para el resto de la
    sesión. Por eso `test_credit_policy.py` pasaba solo mientras que fallaba
    dentro de la suite completa: dependía de qué otro archivo se hubiera
    importado antes. Se quita explícitamente para garantizar el "no fijada"
    que el docstring ya prometía, venga de donde venga.
    """
    previo = dict(os.environ)
    os.environ.pop("DOSSIER_CHARGE_CREDITS", None)
    os.environ.update(
        {
            "JWT_SECRET": "clave-solo-para-pruebas-no-usar-en-produccion",
            "JWT_ACCESS_TOKEN_EXPIRE_MINUTES": "15",
            "DATABASE_AUTO_CREATE_TABLES": "0",
            "CALENDAR_AUTOMATION_ENABLED": "0",
            "DOSSIER_GENERATION_WORKER_ENABLED": "0",
            "DOSSIER_RETENTION_WORKER_ENABLED": "0",
            "DOSSIER_EMAIL_RETRY_WORKER_ENABLED": "0",
            "DOSSIER_REDIS_ENABLED": "0",
        }
    )
    yield
    os.environ.clear()
    os.environ.update(previo)


@pytest.fixture(autouse=True)
def limites_de_tasa_limpios():
    """S5.8: los contadores del limitador viven en memoria del proceso.

    Sin esto, los inicios de sesión de una prueba consumirían el cupo de la siguiente
    (todas comparten la IP del cliente de pruebas) y el orden de la suite cambiaría
    los resultados.
    """
    from dossier.security import rate_limit

    rate_limit.reset_all()
    yield
    rate_limit.reset_all()


@pytest.fixture(autouse=True)
def prensa_sin_estado_entre_pruebas():
    """CHORE-2026-11-27-01: la pausa de fuentes y el turno de GDELT viven en memoria del proceso.

    Sin esto, una prueba que hace fallar GDELT dos veces lo dejaría en pausa para las
    siguientes, y una que consulta GDELT ocuparía el turno de la próxima.
    """
    from dossier.news import agent, client

    agent.reiniciar_pausas()
    client.reiniciar_turno_gdelt()
    yield
    agent.reiniciar_pausas()
    client.reiniciar_turno_gdelt()


@pytest.fixture(autouse=True)
def sin_red(request, monkeypatch):
    """Ninguna prueba sale a la red real (pero sí permite loopback).

    Una prueba que depende de internet no es una prueba: es un monitor de
    disponibilidad ajena. Falla los viernes por razones que no son tuyas.

    Loopback (127.0.0.1 / ::1 / localhost) queda permitido: en Windows, crear
    un event loop de asyncio abre un socketpair local internamente
    (``asyncio.proactor_events._make_self_pipe``), y `TestClient` de FastAPI
    (tests/integration/) necesita poder crear ese event loop.

    Para saltarlo del todo en un caso justificado y documentado:

        @pytest.mark.parametrize("sin_red", [False], indirect=True)
    """
    if getattr(request, "param", True) is False:
        return

    import socket

    _connect_real = socket.socket.connect
    _create_connection_real = socket.create_connection

    def _es_loopback(direccion) -> bool:
        host = direccion[0] if isinstance(direccion, tuple) else direccion
        return str(host) in ("127.0.0.1", "::1", "localhost")

    def _mensaje() -> str:
        return (
            "Esta prueba intentó abrir una conexión de red. Simula la respuesta "
            "del proveedor con monkeypatch o con un doble de prueba."
        )

    def connect_bloqueado(self, direccion, *args, **kwargs):
        if _es_loopback(direccion):
            return _connect_real(self, direccion, *args, **kwargs)
        raise RuntimeError(_mensaje())

    def create_connection_bloqueada(direccion, *args, **kwargs):
        if _es_loopback(direccion):
            return _create_connection_real(direccion, *args, **kwargs)
        raise RuntimeError(_mensaje())

    monkeypatch.setattr(socket.socket, "connect", connect_bloqueado)
    monkeypatch.setattr(socket, "create_connection", create_connection_bloqueada)


@pytest.fixture
def google_noticias_sin_notas(monkeypatch):
    """CHORE-2026-11-30-01: Google Noticias Chile (activa por defecto) responde sin notas.

    Para las pruebas escritas sobre GDELT y NewsAPI con las fuentes por defecto: la tercera
    fuente no suma menciones ni fallos. Sus propias pruebas están en ``test_news_google_noticias_cl.py``.
    """
    from dossier.news import client

    monkeypatch.setattr(client, "search_google_noticias_cl", lambda query: [])


@pytest.fixture
def respuesta_fija():
    """Construye respuestas de proveedor sin depender de la red.

        def test_algo(respuesta_fija):
            r = respuesta_fija({"items": []}, status=200)
    """

    class RespuestaFija:
        def __init__(self, payload, status=200):
            self._payload = payload
            self.status_code = status
            self.text = str(payload)

        def json(self):
            return self._payload

        def raise_for_status(self):
            if self.status_code >= 400:
                raise RuntimeError(f"HTTP {self.status_code}")

    return RespuestaFija


BACKEND_ROOT = TESTS_ROOT.parent


@pytest.fixture
def pg_vacia():
    """Engine sobre un Postgres de pruebas con el esquema ``public`` recién recreado.

    Lee ``TEST_DATABASE_URL`` y salta la prueba si no está definida (la CI no
    levanta Postgres todavía). Borra todo el esquema, así que se niega a correr
    si el nombre de la base no contiene «test»: nunca contra la base de desarrollo.
    """
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import make_url

    from dossier.db.settings import _database_url_for_sqlalchemy

    crudo = (os.getenv("TEST_DATABASE_URL") or "").strip()
    if not crudo:
        pytest.skip("TEST_DATABASE_URL no definida: prueba contra Postgres omitida")
    url = make_url(_database_url_for_sqlalchemy(crudo))
    if "test" not in (url.database or ""):
        pytest.fail("TEST_DATABASE_URL debe apuntar a una base cuyo nombre contenga 'test'")

    engine = create_engine(url)
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
    yield engine
    engine.dispose()


@pytest.fixture
def alembic_cfg(pg_vacia, monkeypatch):
    """Config de Alembic apuntando a la base de ``pg_vacia``.

    Sin archivo .ini a propósito: ``env.py`` solo llama ``fileConfig`` si hay
    archivo, y ese ``fileConfig`` silenciaría los loggers del resto de la suite.
    """
    from alembic.config import Config

    monkeypatch.setenv("DATABASE_URL", pg_vacia.url.render_as_string(hide_password=False))
    cfg = Config()
    cfg.set_main_option("script_location", str(BACKEND_ROOT / "alembic"))
    return cfg


@pytest.fixture
def sembrar_dossier():
    """Inserta organización + usuario + dossier sin cobro y devuelve el id del dossier."""
    import uuid

    from sqlalchemy import text

    def _sembrar(conn) -> uuid.UUID:
        sufijo = uuid.uuid4().hex[:8]
        org_id = conn.execute(
            text("INSERT INTO organizations (name, slug) VALUES (:n, :s) RETURNING id"),
            {"n": f"Org {sufijo}", "s": f"org-{sufijo}"},
        ).scalar_one()
        user_id = conn.execute(
            text("INSERT INTO users (email) VALUES (:e) RETURNING id"),
            {"e": f"prueba-{sufijo}@example.test"},
        ).scalar_one()
        return conn.execute(
            text(
                "INSERT INTO dossiers (organization_id, requested_by_user_id, dossier_data) "
                "VALUES (:o, :u, CAST(:d AS JSONB)) RETURNING id"
            ),
            {"o": org_id, "u": user_id, "d": '{"billing": "none"}'},
        ).scalar_one()

    return _sembrar


@pytest.fixture
def llm_falso(monkeypatch):
    """Reemplaza ``chat_completion`` de la síntesis estructurada por una cola de respuestas.

        llm = llm_falso('{"...": 1}', ValueError("caído"))
        llm.llamadas  # [{"prompt": ..., "system": ..., "json_mode": ...}, ...]

    Cada elemento de la cola es el texto que "responde" el modelo, o una
    excepción que se lanza en esa llamada.
    """

    class LLMFalso:
        def __init__(self, respuestas):
            self._respuestas = list(respuestas)
            self.llamadas: list[dict] = []

        def __call__(self, prompt, *, system_instruction=None, json_mode=False, **_):
            self.llamadas.append(
                {"prompt": prompt, "system": system_instruction, "json_mode": json_mode}
            )
            respuesta = self._respuestas.pop(0)
            if isinstance(respuesta, BaseException):
                raise respuesta
            return respuesta(prompt) if callable(respuesta) else respuesta

    def _instalar(*respuestas):
        llm = LLMFalso(respuestas)
        monkeypatch.setattr("dossier.llm.structured_synthesis.chat_completion", llm)
        return llm

    return _instalar


@pytest.fixture
def progreso():
    """Coordinador de progreso (S5.10) real sobre un almacén en memoria.

        job = progreso.job()             # JobProgress de un job en `running`
        progreso.eventos                 # [(evento, payload), ...] en orden de publicación
        progreso.de("stage_progress")    # solo los payloads de ese evento
        progreso.estado(job_id) = "cancelled"

    El coordinador descarta y registra en el log los cambios inválidos para no
    tumbar una generación; aquí, cualquier descarte hace fallar la prueba.
    """
    import copy
    import logging
    import threading
    import uuid as _uuid

    from dossier.services import dossier_job_progress as djp

    class AlmacenEnMemoria:
        def __init__(self):
            self.jobs: dict = {}
            self._lock = threading.Lock()

        def apply(self, job_id, change):
            with self._lock:
                fila = self.jobs.get(job_id)
                if fila is None or fila["status"] in ("completed", "failed", "cancelled"):
                    return None
                cambio = change(copy.deepcopy(fila["progress"]))
                if cambio is None:
                    return None
                nuevo, resultado = cambio
                fila["progress"] = nuevo
                snapshot = {"id": str(job_id), "status": fila["status"], "progress": copy.deepcopy(nuevo)}
                return resultado, copy.deepcopy(nuevo), snapshot

    class Descartes(logging.Handler):
        def __init__(self):
            super().__init__(level=logging.WARNING)
            self.registros: list[str] = []

        def emit(self, record):
            self.registros.append(record.getMessage())

    class ProgresoEnMemoria:
        def __init__(self):
            self.almacen = AlmacenEnMemoria()
            self.eventos: list[tuple[str, dict]] = []

        def publicar(self, job_id, evento, datos):
            self.eventos.append((evento, datos))

        def job(self, job_id=None, status="running"):
            job_id = job_id or _uuid.uuid4()
            self.almacen.jobs[job_id] = {"status": status, "progress": None}
            return djp.JobProgress(job_id, self.almacen, publish=self.publicar)

        def estado(self, job_id, status):
            self.almacen.jobs[job_id]["status"] = status

        def guardado(self, job_id):
            return self.almacen.jobs[job_id]["progress"]

        def de(self, evento):
            return [d for e, d in self.eventos if e == evento]

    descartes = Descartes()
    registro = logging.getLogger(djp.__name__)
    registro.addHandler(descartes)
    try:
        yield ProgresoEnMemoria()
    finally:
        registro.removeHandler(descartes)
    assert descartes.registros == [], f"el coordinador descartó cambios: {descartes.registros}"


@pytest.fixture
def servidor_smtp(monkeypatch):
    """Servidor SMTP mínimo en loopback (S5.6): sin TLS ni login, como Mailpit.

    Deja las variables ``SMTP_*`` apuntando a él y guarda cada mensaje recibido:

        servidor_smtp.mensajes[0]["Subject"]
        servidor_smtp.mensajes[0].get_body(("html",)).get_content()

    ``servidor_smtp.mudo = True`` acepta la conexión y no responde nunca (tiempo agotado);
    ``servidor_smtp.rechazar = True`` responde 550 al destinatario.
    """
    import email
    import socketserver
    import threading
    import time
    from email import policy

    class Estado:
        def __init__(self):
            self.mensajes: list = []
            self.sobres: list[dict] = []
            self.conexiones = 0
            self.mudo = False
            self.rechazar = False
            self.lock = threading.Lock()

    estado = Estado()

    class Manejador(socketserver.StreamRequestHandler):
        def _enviar(self, linea: str) -> None:
            self.wfile.write(linea.encode() + b"\r\n")

        def handle(self):
            with estado.lock:
                estado.conexiones += 1
            if estado.mudo:
                time.sleep(3)
                return
            self._enviar("220 localhost ESMTP pruebas")
            sobre: dict = {"from": None, "to": []}
            while True:
                linea = self.rfile.readline()
                if not linea:
                    return
                orden = linea.decode(errors="replace").strip()
                verbo = orden.split(" ", 1)[0].upper()
                if verbo == "EHLO":
                    self._enviar("250-localhost")
                    self._enviar("250 8BITMIME")
                elif verbo == "HELO":
                    self._enviar("250 localhost")
                elif verbo == "MAIL":
                    sobre = {"from": orden[10:].strip("<> "), "to": []}
                    self._enviar("250 OK")
                elif verbo == "RCPT":
                    if estado.rechazar:
                        self._enviar("550 buzón inexistente")
                        continue
                    sobre["to"].append(orden[8:].strip("<> "))
                    self._enviar("250 OK")
                elif verbo == "DATA":
                    self._enviar("354 fin con <CRLF>.<CRLF>")
                    crudo = []
                    while True:
                        parte = self.rfile.readline()
                        if parte in (b".\r\n", b".\n", b""):
                            break
                        crudo.append(parte[1:] if parte.startswith(b"..") else parte)
                    with estado.lock:
                        estado.mensajes.append(
                            email.message_from_bytes(b"".join(crudo), policy=policy.default)
                        )
                        estado.sobres.append(sobre)
                    self._enviar("250 OK en cola")
                elif verbo == "QUIT":
                    self._enviar("221 adiós")
                    return
                else:
                    self._enviar("250 OK")

    class Servidor(socketserver.ThreadingTCPServer):
        daemon_threads = True
        allow_reuse_address = True

    servidor = Servidor(("127.0.0.1", 0), Manejador)
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    monkeypatch.setenv("SMTP_HOST", "127.0.0.1")
    monkeypatch.setenv("SMTP_PORT", str(servidor.server_address[1]))
    monkeypatch.setenv("SMTP_SECURITY", "none")
    monkeypatch.setenv("SMTP_FROM_EMAIL", "dossier@example.com")
    monkeypatch.setenv("SMTP_TIMEOUT_SECONDS", "5")
    monkeypatch.delenv("SMTP_USERNAME", raising=False)
    monkeypatch.delenv("SMTP_PASSWORD", raising=False)
    try:
        yield estado
    finally:
        servidor.shutdown()
        servidor.server_close()
