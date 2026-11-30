# Log de sesiones

Orden cronológico inverso: lo más reciente arriba.

Cada sesión que toca el repositorio deja una entrada. El formato está en
[handoff.md](handoff.md), sección 5. Las cuatro secciones importan, pero **«Lo que hay que
saber»** es la que ahorra horas: es lo que descubriste y no está escrito en ningún otro lado.

### 2026-11-30 · CHORE-2026-11-30-02 · Avance de la generación de un dossier más claro · DG (agente)

**Hecho.** Solo frontend, con los datos de progreso que ya llegan (sin cambio de backend ni de
contrato). La tarjeta «Generando» de Personas ya no tiene una barra indeterminada: dice
«Paso X de N: etapa», tiene una barra por etapas resueltas (la actual late), el tiempo transcurrido
desde `started_at` (o `created_at`) y el enlace «Ver el detalle paso a paso» al panel
(`#avance-dossier`). El panel «Avance y resultados» no repite ese resumen mientras se genera; al
terminar lo muestra con la barra completa y la duración (`completed_at`). En la lista de etapas, la
activa va destacada (fondo, borde y pastilla «En curso») con una frase de qué está pasando
(`progress.hint.*`); las pendientes van atenuadas; «Sin coincidencias», «Omitido» por búsqueda
nueva, caché, plan o modalidad, «no se usó en el informe final» y el plan B llevan una frase de qué
significa para el dossier (`progress.explain.*`). El estado en curso ya no repite la etapa: se
retiró `progress.status.running_ai_report` («Elaborando informe con IA») de los seis catálogos con
texto propio. Voseo corregido en `es` en la tarjeta «Generando» (Personas y Empresas) y en los
mensajes de resultado de Personas. Helper puro en `lib/progress-steps.ts`; componente
`PersonProgressSummary` exportado desde `PersonResearchProgress.tsx`.

**Pruebas.** Primero en rojo: `lib/progress-steps.test.ts` (7), 6 nuevas en
`PersonResearchProgress.test.tsx` y la tarjeta en `page.test.tsx` (CA15). Las dos expectativas de
CA15 que pedían «Elaborando informe con IA» pasan a «En curso»: cambio de especificación pedido en
esta tarea, no un ajuste para que pase. Vitest 923 en verde (69 archivos), eslint 0 errores (el
aviso de `register/page.test.tsx` es anterior), `qa.py --full` en verde con build. En el navegador,
con un backend simulado en el scratchpad (puertos 8011 y 3011, datos ficticios, sin tocar la
instancia de 3000/8000): en curso en escritorio y móvil, y terminado. El «antes» es la captura de DG.

**Lo que hay que saber.**
- «Paso X de N» cuenta las etapas que declara el servidor, en su orden; si no corre ninguna y
  faltan, el paso actual es la primera pendiente. No hay estimación de cuánto falta: el backend no
  la manda y un porcentaje inventado mentiría (CA15 prohíbe `%`).
- En PDL algunas etapas pasan a «Omitido» al final (p. ej. el plan B): la barra puede saltar.
- Calendario usa `PersonResearchProgress` por asistente, así que gana el resumen y las
  explicaciones; sin tiempo, porque cada asistente no tiene fechas propias. El aviso flotante usa
  la variante compacta, que ya no dice «Elaborando informe con IA» sino «En curso».
- Empresas manual no tiene progreso por etapas (`progress` es `null` en `corporate_manual`): su
  tarjeta solo cambió de texto. Ponerle tiempo transcurrido es una mejora aparte.
- Quedan textos con voseo en `es` fuera de este flujo (Calendario y Resumen: «Conectá», «Tocá»,
  «actualizá», «Reiniciá», «Pegá»).
- En el worktree, `next build` necesitó `npm ci` (con `node_modules` enlazado falla Turbopack).
- Segunda vuelta, a pedido de DG tras verlo en su instancia: todo el avance va en **una sola caja**.
  «Generando dossier de…», el aviso de conexión, el paso actual con la barra y el tiempo,
  «Reconectar»/«Cancelar», las etapas y los perfiles viven en el panel «Avance y resultados»
  (`#avance-dossier`); en el formulario solo queda el enlace «Ver el detalle paso a paso». El panel
  aparece apenas empieza a generar, aunque todavía no haya progreso por etapas (barra indeterminada).
  Además se quitó la **vista previa del informe** en Personas (`showReport={false}`, la misma prop que
  ya usaba Calendario): el informe se lee en el dossier guardado. Los perfiles se mantienen porque son
  lo que queda si el informe falla (CA16). Calendario no cambia. Pruebas de `page.test.tsx` (CA9,
  CA14, CA15, CA18) actualizadas primero en rojo: cambio de especificación pedido por DG.
- Tercera vuelta, a pedido de DG («tiene mucha info, deja solo lo necesario»): se quitaron los
  subtítulos. Ya no hay frase bajo la etapa activa (`progress.hint.*`) ni explicación bajo los estados
  (`progress.explain.*`): se borraron `stageHint`, `stageExplanation`, sus 21 textos en los seis
  catálogos y la prueba que los pedía. También sale el texto «Puedes quedarte aquí…» del panel de
  Personas (la clave sigue: la usan Empresas y el detalle corporativo). Se mantiene la línea de
  modalidad («Web pública / sin búsqueda web en vivo»), que exige CA15.

**Pendiente.** Revisión del segundo integrante. Sin push ni PR (no se pidió).

**Rama.** `feat/CHORE-2026-11-30-02-avance-dossier` · **Estado.** claimed

---

### 2026-11-30 · CHORE-2026-11-30-01 · Google Noticias Chile como fuente de prensa en todos los planes · DG (agente)

**Hecho.** Nueva fuente `google_noticias_cl` («Google Noticias Chile»): RSS de búsqueda de Google
Noticias en español para Chile (`hl=es-419`, `gl=CL`), sin clave, activa por defecto. Sin ajustes
guardados vale para empresas y personas, todos los planes, profundidad básica, 0 créditos extra y sin
límite diario. No hubo que cablear nada: persona, empresa, calendario y `/news-sources/applicable`
eligen las fuentes con `fuentes_aplicables`, que lee el registro. Aparece en Administración → Fuentes
de noticias. Cliente en `news/client.py::search_google_noticias_cl` (timeout `(3.0, 6.0)`, 429 sin
reintento, XML con `defusedxml`), adaptador en `news/proveedores/google_noticias_cl.py`. GDELT sigue.
Sin cambio de esquema, de API ni de textos de interfaz.

**Pruebas.** Primero en rojo: `test_news_google_noticias_cl.py`, `integration/test_google_noticias_cl_integration.py`,
`stress/test_google_noticias_cl_estres.py` y dos en `integration/test_fuentes_noticias.py` (panel y
aplicables en cada plan). Suite backend sin Postgres: 1577 en verde, 528 omitidas; `integration` y
`stress` contra Postgres local: 611 en verde. mypy sin hallazgos; ruff sin hallazgos en lo tocado
(los 24 de `qa.py` son anteriores, en scripts y pruebas ajenas). Contra el RSS real con «Codelco»:
0,67 s, 5 notas (BioBioChile, La Tercera, Reporte Minero, El Mostrador). No se generó un dossier completo.

**Lo que hay que saber.**
- No es una API oficial: si Google cambia el XML, la fuente falla como `ProveedorNoticiasError` y,
  tras dos fallos seguidos, queda en pausa 10 min como cualquier otra.
- Los enlaces son `news.google.com/rss/articles/...` que redirigen a la nota; no se resuelven (sería
  otra llamada por nota).
- Google agrega « - Medio» al titular; el adaptador lo quita cuando coincide con `<source>`, para que el
  nombre del medio no cuente en el filtro de homónimos. La `<description>` es HTML con enlaces, no una
  bajada: `resumen=None`, y el resumen genérico no cuenta para homónimos.
- Usa `SourceType.news_provider` (sin tipo nuevo): así la cita lleva el nombre legible y el frontend,
  que muestra `source_name`, no necesita etiquetas nuevas en los catálogos.
- `defusedxml` ya estaba instalado como dependencia indirecta; ahora va fijado en `requirements.txt`.
- Las pruebas escritas para GDELT/NewsAPI con las fuentes por defecto usan el fixture
  `google_noticias_sin_notas` (`tests/conftest.py`); las de Postgres de `test_fuentes_noticias.py`
  apagan Google desde el panel para quedarse solo con GDELT.
- Filtro de homónimos de persona (pedido por DG tras probar un dossier real): el dossier salía sin
  prensa porque Google trajo 10 notas que decían «Jean Paul Luksic» y el filtro exigía también el
  apellido materno. Ahora `filtrar_homonimos(..., persona=True)` acepta el nombre sin su última
  palabra cuando quedan tres o más (con dos no se recorta: quedaría el nombre de pila). Empresas
  sin cambio. Con la misma consulta pasan 5 de 10; las otras no traen el nombre completo en el
  titular. La consulta a las fuentes sigue llevando el nombre completo entre comillas: NewsAPI
  devuelve 0 con él; probar `"nombre completo" OR "nombre sin materno"` queda como mejora.
  Pruebas: 6 en `test_news_homonimos.py` y `test_person_prensa_homonimos.py`, primero en rojo.
- El worktree no trae `.venv` ni `node_modules`: se enlazaron a los del checkout principal (ignorados).

**Pendiente.** Revisión del segundo integrante. Sin push ni PR (no se pidió).

### 2026-11-27 · CHORE-2026-11-27-01 · La prensa ya no frena el dossier cuando GDELT está saturado · DG (agente)

**Hecho.** La búsqueda de prensa tiene un plazo total de 8 s para todas las fuentes (antes, 25 s por
fuente). GDELT usa 3 s para conectar y 6 s para leer, no reintenta un 429 y lleva el turno de 1 consulta
cada 5 s en todo el proceso: la consulta antes de tiempo se omite sin salir a la red. Una fuente que
falla dos veces seguidas (error o plazo agotado) queda en pausa 10 minutos: no se consulta ni se cobra
y el registro de fuentes la muestra con el motivo del último fallo. Sin cambio de esquema, de API ni de
textos de interfaz (los motivos son los de siempre). Guía actualizada: `docs/tecnica/agregar-fuente-noticias.md`.

**Pruebas.** Primero en rojo: `test_news_agent_plazos.py` (nueva), `test_news_client.py`,
`integration/test_news_agent_integration.py` y `stress/test_news_agent_estres.py`. Suite backend sin
Postgres: 1544 en verde y 528 omitidas; ruff y mypy sin hallazgos. Contra los proveedores reales, con
una consulta neutra: la prensa tarda 3,3 s con GDELT caído y 0,5-1 s cuando ya está en pausa; NewsAPI
entrega igual sus 10 menciones. No se generó un dossier completo con esta rama.

**Lo que hay que saber.**
- Diagnóstico del 2026-11-27: GDELT tardaba 7 s en aceptar la conexión TCP y 12-25 s en el TLS, y
  respondía 429 aun con 6 s entre consultas. Desde la misma red, NewsAPI, OpenAI y Google completan el
  TLS en 0,1-0,2 s. En 7 de 9 dossiers de persona la prensa se quedaba en 25 s; las 4 menciones
  guardadas en la base vienen de NewsAPI, ninguna de GDELT.
- `requests` aplica un `timeout` de un solo número a cada fase (conexión, lectura), no al total. Por eso
  `timeout=20` más el reintento tras 429 (5,5 s) podía pasar de 45 s, y el hilo seguía vivo después de
  que el agente dejara de esperarlo. Se borraron `test_gdelt_429_espera_y_reintenta_una_vez` y
  `test_gdelt_429_dos_veces_es_un_limite_del_proveedor`: el requisito cambió (un 429 ya no se reintenta);
  los reemplaza `test_gdelt_429_es_un_limite_sin_esperar_ni_reintentar`.
- La pausa y el turno de GDELT viven en memoria del proceso. `tests/conftest.py` los limpia antes y
  después de cada prueba (`prensa_sin_estado_entre_pruebas`); una prueba que llame dos veces a GDELT
  necesita avanzar `client._reloj`.
- Un 429 o el turno omitido no cuentan como fallo para la pausa: si contaran, dos dossiers seguidos
  dejarían GDELT apagado 10 minutos sin que estuviera caído.
- Un timeout de `requests` llega como `ProveedorNoticiasError` y se anota `provider_error`; solo el
  plazo del agente da `provider_timeout`.
- La plantilla `_plantilla.py` sigue con 20 s; la guía pide bajarlo.

**Pendiente.** Revisión del segundo integrante. Fuera de alcance: caché de prensa por consulta y correr
la prensa en paralelo con PDL. La rama de medición del LLM (CHORE-2026-11-25-01) no está en `main`.

### 2026-11-24 · sin ID · El aviso amarillo del dossier de persona dice la causa real · DG (agente)

**Hecho.** El detalle mostraba «No se encontró información adicional» siempre que había 0 perfiles.
Ahora «Web pública» no muestra aviso (nunca consulta PDL), PDL sin coincidencias conserva el de siempre
y PDL con falla muestra el motivo: acceso, configuración, créditos, límite, espera o error. El backend
emite un texto público por causa (`PDL_FAILURE_WARNINGS`); el detalle del proveedor ya no llega al
navegador. Seis catálogos (`en-gb` hereda). Sin cambio de esquema ni del formulario de búsqueda.

**Pruebas.** Primero en rojo: `test_pdl_aviso_sin_perfiles.py`, `person-enrichment-notice.test.ts` y
`CorporateDossierDetailView.test.tsx`. Backend contra Postgres: 2.057 en verde y 2 omitidas; Vitest: 910.
ruff (`src` y la prueba nueva), mypy, eslint, `tsc` y build sin errores. No se vio en el navegador.

**Lo que hay que saber.**
- PDL responde 404 en `person/search` cuando no hay filas, y 400 en `person/enrich` con pocos datos:
  ninguno es una falla. Antes, créditos agotados en enrich (402) más ese 404 se leía como «no hay
  información».
- El frontend reconoce los avisos por su texto exacto. Si cambias `PDL_FAILURE_WARNINGS`, cambia
  también `translate-pdl-warning.ts` y su prueba.
- `translateBackendWarning` descartaba un aviso cuyo texto en español coincide con el del servidor. Se
  corrigió para las fallas de PDL; los demás avisos de PDL siguen igual.
- Los dossiers guardados antes también muestran el motivo: se reconocen los textos antiguos.

**Pendiente.** Revisión del segundo integrante.

### 2026-11-23 · sin ID · La sincronización ya no regenera lo fallido ni lo borrado · DG (agente)

**Hecho.** `sync_calendar_events_for_integration` ya no reprograma cada minuto un evento `failed` ni uno
omitido por «Dossier eliminado por el usuario». Un evento fallido se reintenta una vez por cada cambio
de la reunión (asunto, descripción, asistentes, inicio o fin), comparado con `event_snapshot`. Un
dossier borrado por el usuario no se regenera nunca solo. Si la generación no guardó ningún dossier, el
evento queda `failed` y no `completed`. Sin cambio de esquema.

**Pruebas.** Primero en rojo (17 y después 2, de 27): `integration/test_calendario_sin_reintentos.py`
(Postgres). Suite completa contra Postgres: 2.043 en verde y 2 omitidas; ruff (`src` y la prueba nueva) y mypy sin
hallazgos. `ruff check .` da 24 hallazgos en otras pruebas, anteriores a este cambio.

**Lo que hay que saber.**
- `persist_calendar_dossiers` devuelve siempre `{"persons": []}`, que no es vacío: con la empresa fallida
  y sin persona, el evento quedaba `completed` sin dossiers y `_requeue_completed_without_dossiers` lo
  repetía cada dos ciclos. Ahora mandan los ids (`saved_dossier_ids`). Una prueba que simule el guardado
  con `{}` no ve este defecto: las cinco últimas usan la generación y el guardado reales.
- Cada llamada a la IA ya se reintenta hasta 4 veces por errores pasajeros (`llm/client.py`). La reunión
  completa no: DG decidió que, si falla el dossier de empresa, quede fallido sin más intentos.
- El dossier de persona que falla se guarda como `failed` con el evento `completed`, y no se repite. Era
  así y no se tocó.
- Otra sala, otro orden de asistentes o el mismo horario en otra zona no cuentan como cambio.
- La retención marcaba sus borrados como «eliminado por el usuario». Ahora usa
  `MOTIVO_DOSSIER_VENCIDO`: una reunión pasada que se mueve a una fecha futura se genera otra vez.
  Las filas que la retención marcó antes de este cambio conservan el texto anterior y no se
  regeneran solas: no hay cómo distinguirlas.
- La protección va antes de la rama del plan Free: si no, Free → Pro borraba el motivo y regeneraba.
- Una fila `failed` antigua con varias personas pasa a `skipped` (UX-CAL-03).

**Pendiente.** Commit y revisión del segundo integrante. Dos defectos anteriores, confirmados con una
prueba desechable y sin tocar: (1) un evento `completed` cuya organización pasa a Free y vuelve a Pro
se genera otra vez; (2) si la relectura del evento lanza una excepción en `process_due_calendar_events`,
el evento queda en `processing` para siempre y se corta la vuelta.

### 2026-11-23 · sin ID · Aviso corto de reunión sin descripción · DG (agente)

**Hecho.** En el panel de la reunión, el aviso de descripción vacía queda en «Sin descripción en el
calendario.» y su equivalente en los demás catálogos (`overview.calendar_description_empty`). Ya no
explica el formato «Empresa:» / «Contacto:».

**Pruebas.** Primero en rojo (7): `CalendarEventDetails.test.tsx`. Vitest completo: 877 en verde;
eslint de lo tocado y `tsc` sin hallazgos. No se vio en el navegador.

**Lo que hay que saber.**
- `en-gb` no define la clave: la hereda de `en`.
- Los catálogos siguen en CRLF en `main`: no cambies su fin de línea en un commit funcional, porque el
  diff pasa a miles de líneas (`git diff --ignore-space-at-eol` lo evita al revisar).

**Pendiente.** Revisión del segundo integrante.

### 2026-11-23 · UX-CAL-03 · Reuniones con varias personas: se elige de quién es el dossier · DG (agente)

**Hecho.** Una reunión con varias personas ya no se genera sola (queda `skipped` con el motivo, sin
error y sin reprogramarse cada minuto). Al pulsar «Generar dossier» se abre un diálogo con una
casilla por persona y solo se puede marcar una. El servidor lo exige: `persona_id` en el POST y 422
`CALENDAR_PERSON_REQUIRED` / `CALENDAR_PERSON_NOT_FOUND`. Spec: `specs/proposals/UX-CAL-03-…`.

**Pruebas.** Primero en rojo: `test_meeting_people.py`, `integration/test_reunion_varias_personas.py`
(Postgres), `security/test_reunion_persona_elegida_seguridad.py`, `stress/…_estres.py`,
`CalendarEventDetails.test.tsx` y `dossier-api.persona-reunion.test.ts`. Visto además en el navegador
con Google y la IA simulados.

**Lo que hay que saber.**
- Causa del error original: sin «Empresa:», `extract_company_from_subject` toma el asunto entero por
  una empresa («Avance del proyecto»), y los correos de los asistentes no cuentan como personas.
  **Con una sola persona eso no se tocó.**
- Con persona elegida nunca hay dossier de empresa (lo decidió DG después): la de «Empresa:» o la del
  dominio va solo en `company_person`, para identificar a la persona. Cuesta 1 crédito, no 4 en Pro.
- Los normalizadores de Google y Graph suman `asistentes` (nombre, correo, `yo`). `participantes` en
  Outlook trae nombres sin correo: no sirve para identificar personas.
- La elección viaja en `reunion_snapshot["_persona_elegida"]`. Solo la pone el servidor;
  `coerce_reunion_payload` la descarta y `merge_reunion_payload` la conserva al releer el evento.
- Un evento en `failed` se vuelve a programar en cada sincronización (cada minuto) hasta que empieza
  la reunión. Es anterior a este cambio y no se tocó.
- Resumen (UX-KPI-01) también aplica la regla: con varias personas espera `ROL_UNA_PERSONA` (el
  dossier de cualquiera) y ninguno de empresa. `CalendarEntry.propios` lleva los correos del usuario
  porque Graph no lo marca entre los asistentes. En `test_meeting_prep_kpi.py` cambió el requisito de
  dos contactos, y los datos de prueba de Resumen ahora traen `asistentes`, como la lectura real.

**Sin terminar.** Falta probarlo con calendarios reales de Google y Outlook. En la copia de trabajo de
DG quedan sin commit cambios de otra tarea (respuesta no JSON, `errors.server_unavailable` y los seis
`i18n/messages/*.ts`, que pasaron de CRLF a LF).

**Estado.** review

### 2026-11-22 · Token de Google muerto ya no se reintenta cada minuto · DG (agente)

**Hecho.** En producción el sync de calendario registraba «Google token refresh error … Bad
Request» cada minuto por cada usuario con el `refresh_token` rechazado. Ahora, ante
`invalid_grant`, `google_calendar_token._marcar_para_reconectar` revoca la integración
(`revoked_at`, `is_enabled = False`, tokens borrados) y el sync deja de llamar a Google.
El log incluye el código de error de Google entre paréntesis.

**Pruebas.** `tests/test_google_calendar_token.py` (nuevo), primero en rojo.

**Lo que hay que saber.**
- Solo `invalid_grant` desconecta. Un 5xx o `invalid_client` (credenciales mal puestas en el
  servidor) siguen reintentando: no son culpa del token del usuario.
- Reconectar reactiva la integración: el flujo pide `prompt=consent` y Google entrega un
  `refresh_token` nuevo.
- Si los tokens mueren cada ~7 días, la app OAuth de Google Cloud está en modo «Testing».
- `microsoft_calendar_token.py` tiene el mismo patrón de reintento infinito; no se tocó.

**Rama.** `main` · **Estado.** review

### 2026-11-11 · Correcciones vistas al rehacer las capturas del informe final 2.6 · FD (agente)

**Hecho.** Rama `fix/detalles-informe-final`. Tres defectos:
- La fecha de las menciones de prensa salía en bruto («20261103T193800Z», formato de GDELT) en el
  informe y en el módulo Prensa de un dossier de persona. Ahora el agente de prensa la guarda en
  ISO 8601 (`news/agent._fecha_iso`), el informe la muestra como «2026-11-03» y el frontend entiende
  también la fecha compacta de los dossiers ya guardados (`ModuleCard.formatDay`).
- El PDF de un dossier de empresa decía «Dossier de persona». Ahora dice «Dossier de empresa» en los
  seis idiomas (`dossier_pdf`, según `dossier_data.pipeline`).
- La resolución automática en la SEC aceptaba trozos de palabra: «Lumière Logistique Démo SAS» se
  resolvía como Canadian Pacific Kansas City («SAS» dentro de «Kansas»), el dossier de calendario
  quedaba «solo EE. UU.» y se saltaba Europa. `find_sec_matches(..., estricto=True)` exige palabras
  completas y descarta formas jurídicas; lo usan el calendario y el agente de EE. UU. El buscador de
  Empresas sigue aceptando parte del nombre.

**Pruebas.** `tests/test_corporate_company_search.py` (nuevo), `test_executive_markdown.py` y
`test_dossier_pdf.py`, `test_news_agent.py` y `DossierModules.test.tsx`; primero en rojo.

**Rama.** `fix/detalles-informe-final` · **Estado.** review

### 2026-11-11 · UX-ADMIN-03 · Créditos al mes de cada plan, configurables · FD (agente)

**Hecho.** Rama `feat/creditos-por-plan`. Columna «Créditos al mes» en Administración → Límites
por plan (`plan_settings.monthly_credits`, Alembic `f1c3e5a7b9d2`). Se aplican al registrarse
(Free) y al cambiar de plan; `GET /billing/plans` alimenta las tarjetas de Configuración. También en
la rama: GDELT reintenta una vez ante 429 y el avance muestra el motivo real (`provider_rate_limit`).

**Lo que hay que saber.**
- El saldo de las organizaciones existentes no cambia al tocar la configuración: no hay
  renovación mensual (pendiente).
- En Enterprise lo configurado es el saldo inicial; el tope mensual sigue en 1.000.000, que el
  frontend muestra como «ilimitado».
- `ORG_SIGNUP_CREDITS` del `.env` sigue mandando en el registro si está definida.
- Demo: Gemini 3.8 Flash dejó de responder (colgaba la generación); la demo usa
  `gemini-flash-lite-latest`. El PostgreSQL de la demo se cayó por un error de Windows
  (`0xC0000142`) y se levantó con `pg_ctl`.

**Rama.** `feat/creditos-por-plan` · **Estado.** review

### 2026-11-11 · UX-ADMIN-02 · Fuentes de noticias enchufables y administrables · FD (agente)

**Hecho.** Rama `feat/fuentes-noticias-enchufables`. Pedido del cliente: dejar listo el camino para
conectar las APIs de noticias que Alloxentric quiera y controlarlas desde el panel.
- **Adaptadores** en `news/proveedores/` (GDELT y NewsAPI migrados; plantilla `_plantilla.py`).
  El registro los descubre solo y omite los inválidos sin romper el arranque.
- **Panel «Fuentes de noticias»:** activa, empresas/personas, profundidad mínima, planes,
  créditos extra (0–20), máximo de noticias y límite diario. Auditado. Claves solo en el entorno.
- **Créditos extra** solo por fuentes que respondieron; el trigger de cobro los suma
  (`dossier_data.news_extra_credits`, Alembic `d4f6a8c2e0b3`). Estimación máxima al encolar.
- **Prensa en personas** (Personas y Calendario): etapa `person.press_search`, nombre exacto más
  empresa (sin forma jurídica), filtro de homónimos, menciones a la IA como datos externos y
  tarjeta «Prensa».
- Guía: `docs/tecnica/agregar-fuente-noticias.md`.

**Lo que hay que saber.**
- Las fuentes se resuelven **con la sesión de quien llama** (`fuentes_aplicables(db, …)`), nunca
  con una conexión global: con el motor global las pruebas podían escribir en la base del `.env`.
- Sin `NEWS_API_KEY`, NewsAPI ya **no** figura como caída: no se consulta.
- La lectura de ajustes va en un SAVEPOINT: si la tabla falta, se usan los valores por defecto
  sin arrastrar la transacción del pedido.
- El cupo diario se anota antes de consultar y cuenta aunque la fuente falle después (la API ya
  lo descontó de su cuota).

**Rama.** `feat/fuentes-noticias-enchufables` · **Estado.** review

### 2026-11-11 · Informe de pruebas beta (2026-10-06) · Mejoras · FD (agente)

**Hecho.** Rama `fix/mejoras-informe-beta`. Defectos del informe beta que seguían vigentes:
- La acción rápida «Libreta de direcciones» abre esa sección (`?section=`).
- El tiempo estimado de Empresas pasa a 45–60 s (antes decía ~15 s y tardaba hasta 1 min).
- Personas muestra los créditos disponibles; «País / región» aparece como opcional.
- **Preferencias de notificación persistentes:** `users.notify_email` y `users.notify_browser`
  (Alembic `a2c4e6f8b0d1`). Sin correo no se envía el PDF automático; con navegador hay aviso del
  sistema operativo. Riesgo y resumen semanal quedan «Próximamente».
- **Empresas por la cola de trabajos**, con avance real por agente (`async_mode`, trabajo
  `corporate_manual`). Probado en vivo con los proveedores reales: el avance llega agente por agente
  y, sin saldo en DeepSeek, queda un dossier parcial sin cobro.

La libreta de direcciones y la importación de contactos **no se tocaron**, por decisión de FD.

**Lo que hay que saber.**
- `generar_dossier_corporativo` (en `api/dossier_routes.py`) la comparten la ruta síncrona y el
  worker. El worker la importa de forma diferida porque la ruta importa el servicio de trabajos.
- La prueba en vivo mostró que el **registro europeo falló** (`provider_error`) con «Tesco PLC»;
  queda por revisar si las API de Francia o Alemania están caídas o cambiaron.
- `jobsRef` del `DossierJobsProvider` ya no existe; `connectionsRef` se actualiza en un efecto
  (regla `react-hooks/refs`).

**Rama.** `fix/mejoras-informe-beta` · **Estado.** review

### 2026-11-11 · S7.6 · Documentación técnica · FD (agente)

**Hecho.** Rama `feat/S7.6-documentacion-tecnica` (sale de la de S7.2). Documento de entrada en
`docs/tecnica/README.md`: arquitectura, requisitos, instalación, despliegue, referencia de variables
de entorno, operación, pruebas, registro de decisiones y problemas conocidos. Remite a las guías
existentes (local, VPS, correo, OAuth). Se corrigió la cuenta de tablas en `local-setup.md` y en
`despliegue-vps.md` (25 tablas y 2 vistas, verificado en una base vacía) y se enlazó desde el README.

**Lo que hay que saber.**
- **La lista de variables salió del código** (`os.getenv`, `limit_from_env` y los nombres en
  variables). Al agregar una variable nueva hay que sumarla a `docs/tecnica/README.md` §5 y a
  `backend/.env.example`.
- **Hallazgo:** `PATCH /organization/plan` deja que el administrador de una organización la pase a
  Enterprise sin pago (no hay pasarela). Quedó como problema conocido en §9; no se cambió.
- El criterio del plan («un tercero instala y opera siguiendo solo el documento») requiere que otra
  persona lo pruebe: queda para la revisión.

**Rama.** `feat/S7.6-documentacion-tecnica` · **Estado.** review

### 2026-11-11 · S7.2 · Tolerancia a fallos por agente · FD (agente)

**Hecho.** Rama `feat/S7.2-tolerancia-fallos`. Pruebas de punta a punta con cada agente cayendo
por separado (`tests/integration/test_s7_2_tolerancia_fallos.py`). **Cuatro defectos
corregidos:** sin síntesis se perdía el dossier de empresa (ahora informe `partial`, sin cobro); un
informe parcial se habría cacheado; con PDL caído el error se guardaba como dossier completo y se
cobraba; el detalle técnico de las excepciones llegaba al prompt, a los avisos y al navegador.
Frontend: estado «Parcial» y mensajes en siete idiomas. Reporte en
`specs/reports/S7.2-tolerancia-fallos.md`.

**Lo que hay que saber.**
- **Nunca interpolar una excepción (`{e}`) en texto que vea el usuario o la IA:** el detalle va al
  log con `logger.exception`/`exc_info`. Las pruebas usan una «clave» falsa para detectarlo.
- `RuntimeError` en el pipeline de personas se usa como mensaje para el usuario y se reenvía tal
  cual. Para simular un fallo real de red o del proveedor, usar `ConnectionError`.
- `es_informe_cacheable` decide qué se cachea en los dos caminos corporativos (Calendario y
  Empresas): nada con «# Error» ni sin síntesis.
- El estado `partial` ya existía en el CHECK de `dossiers`; ahora se usa y el frontend lo muestra.

**Rama.** `feat/S7.2-tolerancia-fallos` · **Estado.** review

### 2026-11-11 · S7.3 · Créditos y aislamiento en el flujo completo · FD (agente)

**Hecho.** Rama `feat/S7.3-creditos-aislamiento`. Diez casos de punta a punta (API, worker real,
pipelines reales y trigger de cobro) en `tests/integration/test_s7_3_creditos_aislamiento.py` y
`tests/stress/test_s7_3_creditos_estres.py`. **Sin defectos.** Reporte en
`specs/reports/S7.3-creditos-aislamiento.md`.

**Lo que hay que saber.**
- En una reunión, un asistente sin datos genera un dossier **fallido con 0 créditos** y sin
  movimiento en `credit_ledger`. Es correcto: una prueba que espere un movimiento por dossier falla.
- Para procesar muchos trabajos en una prueba, se crean por ORM: por la API choca con el tope de
  dossiers a la vez (UX-ADMIN-01, Pro = 3).
- El fixture `mundo` (dos organizaciones y todos los dobles de proveedores) sirve para S7.2.

**Rama.** `feat/S7.3-creditos-aislamiento` · **Estado.** review

### 2026-11-11 · BUG-2026-11-11-01 · Trabajos de generación colgados tras una caída · FD (agente)

**Hecho.** Rama `fix/trabajos-colgados`, desde `docmac`. Columna `dossier_generation_jobs.heartbeat_at`
(Alembic `e1b5c9d3a7f2`). Mientras genera, un hilo actualiza el latido cada 30 s
(`_Latido` en `dossier_generation_job_service.py`). `services/dossier_job_recovery.py` marca
como `failed` los trabajos `running` sin latido en 180 s, con un mensaje claro. El worker lo
revisa al arrancar y cada 60 s. El cierre del trabajo ya no pisa un estado que no sea `running`.
El mensaje se traduce en siete idiomas.

**Lo que hay que saber.**
- **Créditos:** no hay nada que devolver; el débito ocurre al insertar el dossier y un trabajo
  cortado no llegó a insertarlo. Caso límite: si el servidor cae justo entre guardar el dossier y
  cerrar el trabajo, el dossier existe pero el trabajo queda como fallido.
- **Los trabajos `queued` no se tocan:** con el worker vivo se toman en segundos y una cola larga
  es legítima.
- **`translateDossierStatusMessage`** ahora traduce primero los estados conocidos. Antes, si la
  traducción al español coincidía con el texto del servidor, mostraba el mensaje genérico.
- Variables: `DOSSIER_JOB_STALE_SECONDS` (180, mínimo 60), `DOSSIER_JOB_HEARTBEAT_SECONDS` (30),
  `DOSSIER_JOB_RECOVERY_SECONDS` (60, mínimo 10).
- **Las pruebas de migración bajan a una revisión fija**, no a «-1». Al agregar esta migración,
  la prueba de UX-ADMIN-01 con «-1» quitaba la columna nueva y fallaba.
- La prueba de estrés de S5.2 dependía de la velocidad de la máquina y falló una vez con la suite
  completa. Se corrigió (cada stream vive 2 s). Suite completa: 1775 en verde, 2 omitidas.

**Rama.** `fix/trabajos-colgados` · **Estado.** review

### 2026-11-11 · S7.7 · Manual de usuario del dashboard · FD (agente)

**Hecho.** Rama `feat/S7.7-manual-usuario`, desde `docmac`. Traspasada de DG. No había un manual
previo en el repositorio: se escribió desde cero en `docs/manual-usuario/README.md`, con 14
secciones y 17 capturas en `docs/manual-usuario/img/`: acceso, pantalla principal, calendario,
generación, Mis Dossiers, lectura por secciones, compartir y correo, notificaciones,
configuración, roles, administración, planes y mensajes frecuentes.

**Lo que hay que saber.**
- **Se adelantó al congelamiento (S7.0, pendiente).** Hay que revisarlo cuando se congelen
  las funcionalidades.
- **Capturas con Chrome sin ventana**, controlado por su protocolo de depuración desde Python
  (`websockets`), con un perfil propio, contra `next dev` y la API local con `dossier_demo`. El
  panel del navegador no sirve si está oculto (sale en blanco).
- Para capturar páginas largas sin que se corra la barra lateral, se agranda la ventana virtual
  al alto de la página (`Emulation.setDeviceMetricsOverride`). La captura con
  `captureBeyondViewport` reacomoda el diseño. El indicador de desarrollo de Next.js se oculta
  con CSS.
- Los datos de las capturas son **ficticios** (Jane Doe, Acme Europe SA, registro 900123456).
  Para las capturas, el usuario de prueba se pasó temporalmente a Pro y a admin de plataforma, y
  después se revirtió.

**Rama.** `feat/S7.7-manual-usuario` · **Estado.** review

### 2026-11-11 · UX-ADMIN-01 · Dossiers a la vez por usuario según el plan · FD (agente)

**Hecho.** Rama `feat/UX-ADMIN-01-limites-por-plan`, desde `docmac`. Ampliación pedida por FD.
Tabla `plan_settings` (Alembic `c7e2a9d4f1b6`, Free 1 · Pro 3 · Enterprise 10);
`services/plan_limits.py` bloquea la fila del usuario y cuenta sus trabajos manuales activos de
los últimos 30 min al encolar Personas o Calendario (409 `CONCURRENT_DOSSIER_LIMIT`).
`GET`/`PATCH /admin/plan-settings` para admin de plataforma, con auditoría. Sección
«Límites por plan» en `/dashboard/admin` (`components/admin/PlanLimitsPanel.tsx`).
Reporte en `specs/reports/UX-ADMIN-01-limites-por-plan.md`.

**Lo que hay que saber.**
- **No hay recuperación de trabajos `running` colgados** tras una caída. La ventana
  `DOSSIER_CONCURRENCY_WINDOW_MINUTES` (30) evita que bloqueen al usuario. Recuperarlos al
  arrancar queda pendiente.
- El tope usa **409**, no 429: `translateApiError` convierte todo 429 en «espera N segundos».
- Calendario con varias reuniones: se comprueba el total antes de encolar (todo o nada) y cada
  encolado vuelve a comprobar con la fila bloqueada.
- Para dar admin de plataforma sigue haciendo falta SQL (`users.is_platform_admin`).
- Los catálogos de idiomas se editaron a nivel de bytes (finales de línea mixtos; ver S5.5).

**Rama.** `feat/UX-ADMIN-01-limites-por-plan` · **Estado.** review

### 2026-11-11 · S5.5, S3.5, S3.6 y S3.7 · El dossier por módulos · FD (agente)

**Hecho.** Rama `feat/S5.5-dossier-por-modulos`, desde `docmac`. Traspasadas de DG. Diseño
aprobado por FD: secciones por módulo con «Ver informe en texto» y backend aditivo.
Backend: el grafo corporativo guarda los registros europeos en `dossier_data.modulos`
(sin `datos_brutos`); `GET /dossiers/{id}` añade `modules` (`services/dossier_modules.py`).
Frontend: `components/dossier/modules/` (`DossierContent`, `DossierModules`,
`CorporateRecordsSection`, `PressSection`) y `lib/dossier-modules.ts`; 49 claves
`dossier_modules.*` en seis catálogos. Reporte en `specs/reports/S5.5-dossier-por-modulos.md`.

**Lo que hay que saber.**
- **Los catálogos `i18n/messages/*.ts` tienen finales de línea mixtos.** Reescribirlos con un
  script hace que git vea el archivo entero como cambiado; hay que conservar sus bytes.
- **Fixtures compartidos en `src/test/`**: importar un `*.test.ts` desde otra prueba duplica sus casos.
- La caché de Redis del dossier corporativo guarda solo el Markdown: un dossier servido desde la
  caché no trae `modulos` (sin registros europeos estructurados hasta la próxima generación).
- `modules.press_mentions` sale del contrato o de `dossier_media_mentions` (más reciente
  primero, tope 50). Las URL que no son `http(s)` se anulan en el backend y otra vez en el frontend.

**Rama.** `feat/S5.5-dossier-por-modulos` · **Estado.** review

### 2026-11-10 · S5.2 y S5.3 · Notificaciones por el canal en vivo y reconexión · FD (agente)

**Hecho.** Rama `feat/S5.2-S5.3-notificaciones-canal`, desde `docmac`. Traspasadas de DG.
Backend: `GET /dossier-notifications/stream` (`api/dossier_notifications_routes.py` +
`services/dossier_notifications_stream.py`), con la visibilidad de `GET /dossiers`. Frontend:
`NotificationsProvider` sin `setInterval` ni consulta al foco, sobre
`lib/dossier-notifications-stream.ts`; `lib/reconnect-backoff.ts` (1, 2, 4… hasta 30 s) en el canal
de notificaciones y en el de jobs. Reporte en `specs/reports/S5.2-S5.3-notificaciones-canal.md`,
con prueba en la aplicación en ejecución (aviso en 2 s; reconexión tras apagar la API).

**Lo que hay que saber.**
- **El `TestClient` no transmite en vivo**: devuelve el cuerpo completo al final. Los cambios que
  deben llegar por un stream se hacen desde otro hilo mientras el servidor genera.
- **El canal de S4.8 es síncrono** y ocupa un hilo del pool (40) por stream durante hasta 10 min.
  El nuevo es asíncrono (`run_in_threadpool` solo para cada lectura). Migrar el de S4.8 es deuda.
- Variables nuevas: `DOSSIER_NOTIFICATIONS_CHECK_SECONDS` (5, mínimo 1) y
  `DOSSIER_NOTIFICATIONS_MAX_SECONDS` (600).
- El servidor sigue leyendo la base cada 5 s por stream, pero solo una huella liviana (id, estado y
  carpeta de 25 filas) y comprueba la membresía. La lista completa se arma solo si cambia.

**Rama.** `feat/S5.2-S5.3-notificaciones-canal` · **Estado.** review

### 2026-11-10 · BUG-2026-10-19-09 · La hora de la reunión salía en UTC · FD (agente)

**Hecho.** Rama `fix/BUG-2026-10-19-09-hora-utc`, desde `docmac`. Traspasada de DG.
`lib/format.formatCalendarMeetingInstant` usaba `prefs.timezone || "UTC"`; ahora usa
`getEffectiveTimezone(timezone, timezoneFollowSystem)`. Prueba en `src/lib/format.test.ts`.

**Lo que hay que saber.**
- **Causa:** las preferencias por omisión traen `timezone: "UTC"` con `timezoneFollowSystem: true`.
  Cualquier formato de fecha debe pasar por `getEffectiveTimezone` (o usar `effectiveTimezone` del
  `PreferencesProvider`), nunca `preferences.timezone` a secas.
- El mismo arreglo corrige la campana de notificaciones y la etiqueta de los dossiers del
  calendario, que usan la misma función.
- Para probar zonas en Vitest: `vi.spyOn(Intl.DateTimeFormat.prototype, "resolvedOptions")`.

**Rama.** `fix/BUG-2026-10-19-09-hora-utc` · **Estado.** review

### 2026-11-10 · S7.5 · Deuda técnica final contra la línea base · FD (agente)

**Hecho.** Rama `feat/S7.5-deuda-tecnica-final`, desde `docmac`. Evidencias y comparación en
`docs/evidencias/fase2/deuda-final/README.md` (8 mediciones con `.txt` y `.png`).

Línea base S0.3 → final: pruebas del backend 130 (4 en rojo) → 1.618 en verde; cobertura 33 % →
72 %; ruff 192 → 0; mypy ~45 → 0; npm audit 3 críticas → 0; pip-audit 0 → 0; eslint 21 errores
→ 0. Frontend: 653 pruebas, 41 % de cobertura de líneas.

**Lo que hay que saber.**
- **La CI sin Postgres omite 315 pruebas** (sin `TEST_DATABASE_URL`: 1.303 en verde, 317
  omitidas). Es la deuda más concreta que queda (CHORE-2026-10-19-04).
- `docs/evidencias/fase2/_herramientas/ev.py` no acepta `--ok-codes` aunque su docstring lo
  mencione; el código de salida queda igual en el `.txt`.
- Los módulos con menos cobertura son integraciones externas y flujos de cuenta
  (`calendar_integrations` 12 %, `corporate_registry_context` 14 %).
- En la prueba de punta a punta del 10-11 la cuenta de DeepSeek de `backend/.env` respondió 402
  (sin saldo).

**Rama.** `feat/S7.5-deuda-tecnica-final` · **Estado.** review

### 2026-11-10 · S6.2 · Enlace de un solo uso en el correo · FD (agente)

**Hecho.** Rama `feat/S6.2-enlace-un-solo-uso`, desde `docmac`. Traspasada de DG. Diseño aprobado
por FD: solo ese dossier, en solo lectura, sin iniciar sesión; se gasta al pulsar «Ver dossier»;
vence en 24 h. Spec en `specs/proposals/S6.2-enlace-un-solo-uso.md`.

- Tabla `dossier_access_links` (Alembic `b4e8f2a6c0d3`, `schema_patches.ACCESS_LINK_PATCHES`):
  solo el SHA-256 del token; cae con el dossier y entra en la verificación de S6.5.
- `services/dossier_access_links.py` y `POST /dossier-access` (`api/dossier_access_routes.py`):
  canje atómico, 410 sin pistas, límite `ACCESS_LINK_RATE_LIMIT` y auditoría `ACCESS dossier_link`.
- Los tres correos (botón, Personas y reunión) y los reintentos de S6.4 crean el enlace al armarse.
- Frontend: página pública `app/acceso/page.tsx` (token en el fragmento) y textos en 7 catálogos.

Verificación en `specs/reports/S6.2-enlace-un-solo-uso.md`.

**Sin terminar.** No se revisó la página en la app en ejecución ni en un cliente de correo real.
S6.8 (pruebas de seguridad en la CI) ya no espera a S6.2, pero sí a que vuelva la CI.

**Lo que hay que saber.**
- **El token nunca va en una ruta ni en una query:** fragmento en el frontend (`/acceso#t=…`) y
  cuerpo del `POST` en la API. Así no queda en logs de acceso.
- `url_de_acceso_o_nada` crea el enlace en un savepoint: si falla, el correo usa el dashboard.
- En los reintentos de S6.4, `_enviar` va dentro de `db.begin_nested()`: si el envío falla, los
  enlaces creados se descartan.
- `audit_logs.ip_address` es INET: valida la IP antes de guardarla o el registro falla en silencio.
- Frontend: para leer algo de `window` sin desajuste de hidratación, `useSyncExternalStore`
  (el linter rechaza `setState` dentro de `useEffect`).

**Siguiente paso concreto.** Revisión y fusión a `docmac`. Probar el flujo en la app real: correo
→ `/acceso` → «Ver dossier».

**Rama.** `feat/S6.2-enlace-un-solo-uso` · **Estado.** review

### 2026-11-10 · BUG-2026-10-19-10 · El saneador HTML borraba un `<correo>` · FD (agente)

**Hecho.** Rama `fix/BUG-2026-10-19-10-correo-en-descripcion`, desde `docmac`. Traspasada de FO.
`utils/html_text.strip_html_to_text` escapa los correos entre ángulos antes de quitar etiquetas, y
`html.unescape` les devuelve los ángulos. Prueba en `tests/test_html_text.py`.

**Lo que hay que saber.**
- Se conservan los ángulos a propósito: el lector de participantes del calendario usa el formato
  «Nombre <correo>» (`_split_name_and_email`, BUG-2026-10-19-05).
- El patrón excluye comillas e `=`: `<img alt="x@y.z">` sigue siendo una etiqueta y se quita.
- El resultado es texto plano: donde se muestra como HTML (correos, frontend) se escapa.

**Rama.** `fix/BUG-2026-10-19-10-correo-en-descripcion` · **Estado.** review

### 2026-11-10 · BUG-2026-10-19-08 · Saldo repetido en `credit_ledger` · FD (agente)

**Hecho.** Rama `fix/BUG-2026-10-19-08-saldo-creditos`, desde `docmac`. Traspasada de FO.
Migración `a9d3e5f7b1c4`: el descuento de créditos pasa del trigger BEFORE al AFTER, que descuenta
con `UPDATE … RETURNING` y anota ese saldo. Prueba en
`tests/integration/test_bug_08_saldo_creditos.py` (antes: `[4, 4]` y `[11, 11, 11]`).

**Lo que hay que saber.**
- **Causa:** Postgres corre los triggers AFTER de fila al final de la sentencia. Lo que el AFTER lee
  de otra tabla ya tiene el efecto de todas las filas.
- El AFTER vuelve a comprobar el saldo (`AND credits_balance >= …`): con varias filas en una
  sentencia, el BEFORE ve el saldo de antes de todas y no basta.
- El despliegue corre `alembic upgrade head` (`docker-entrypoint.sh`): la corrección llega sola.

**Rama.** `fix/BUG-2026-10-19-08-saldo-creditos` · **Estado.** review

### 2026-11-10 · S6.4 · Reintento y registro de fallos de envío · FD (agente)

**Hecho.** En la rama `feat/S6.4-reintento-correo`, desde `docmac`. Traspasada de DG. Decisión de
FD: 3 intentos seguidos (2 s y 5 s) y después uno cada 10 minutos, hasta 1 hora. Spec en
`specs/proposals/S6.4-reintento-correo.md`.

- `email_service`: `EmailDeliveryError.transitorio` y `error_transitorio` (sin conexión y 4xx sí;
  5xx y credenciales no).
- `services/dossier_email_retry.py`: `enviar_con_reintentos`, la cola `dossier_email_retries`
  (migración `f3a7c1e9b5d2`) y el worker `dossier-email-retry-worker` (cada 60 s, de a una fila con
  `FOR UPDATE SKIP LOCKED`).
- `dossier_email._entregar`: los envíos automáticos de Personas y de reunión pasan por aquí.
- El botón de envío manual sigue intentando una vez.

Verificación en `specs/reports/S6.4-reintento-correo.md`.

**Sin terminar.** El worker no se probó corriendo en un hilo con su intervalo real.

**Lo que hay que saber.**
- **Tabla nueva:** `dossier_email_retries` (Alembic `f3a7c1e9b5d2`, DDL en
  `schema_patches.EMAIL_RETRY_PATCHES`, documentada al final de `db/Migracion.md`). Al desplegar,
  la app la crea sola al arrancar.
- **Variables nuevas:** `DOSSIER_EMAIL_RETRY_WORKER_ENABLED` (1) y
  `DOSSIER_EMAIL_RETRY_POLL_SECONDS` (60). `conftest.py` apaga el worker en las pruebas.
- `smtplib.SMTPRecipientsRefused` no trae `smtp_code`: los códigos van por destinatario.
- En pruebas, `dossier_email_retry._dormir` se reemplaza para no esperar 7 s por cada fallo.
- Para simular un servidor caído, un puerto cerrado (en Windows tarda ~2 s en rechazar).

**Siguiente paso concreto.** Revisión y fusión a `docmac`. Quedan del backend: BUG-08, BUG-10,
S6.2 y las pruebas de cierre (S7.2, S7.3, S7.5).

**Rama.** `feat/S6.4-reintento-correo` · **Estado.** review

### 2026-11-10 · S6.3 · Envío automático de los dossiers de una reunión · FD (agente)

**Hecho.** En la rama `feat/S6.3-calendario-correo`, desde `docmac` (depende de S6.5 y S6.6).
Traspasada de DG. Decisiones de FD: un solo correo por reunión, y la retención de los dossiers de
una reunión cuenta desde su inicio. Spec en `specs/proposals/S6.3-calendario-correo.md`.

- `dossier_email.build_meeting_email` y `deliver_meeting_dossiers`: un correo con el PDF de cada
  dossier completo, en 6 idiomas, solo al dueño del calendario; marca los dossiers y audita cada
  envío (`EMAIL dossier_auto`, `origen = calendario`).
- `calendar_automation._enviar_dossiers_de_la_reunion`: tras generar, si `auto_send_email` y hay
  SMTP. Un fallo de correo no cambia el evento.
- Retención: vence 24 h después de lo más tardío entre la creación y `calendar_events.starts_at`.
- Frontend: Configuración explica la regla; `createTranslator` ahora reemplaza todas las
  apariciones de un parámetro.

Verificación en `specs/reports/S6.3-calendario-correo.md`.

**Sin terminar.** No se probó con un calendario real ni con la IA real. `auto_send_email` no tiene
interruptor en la interfaz.

**Lo que hay que saber.**
- **Probar la automatización sin IA:** `tests/integration/test_calendario_correo_integracion.py`
  (fixture `generacion_simulada`) reemplaza `_reunion_for_processing`,
  `calendar_event_passes_filters`, `generate_dossiers_from_calendar_event` y
  `persist_calendar_dossiers` en el módulo `calendar_automation`. Sirve para cualquier prueba
  futura del ciclo completo.
- **`createTranslator` usaba `String.replace`:** un texto con el mismo parámetro dos veces dejaba
  el segundo sin llenar. Corregido con `split/join`.
- Los dossiers `calendar_manual` no guardan `calendar_event_id`; ni se envían solos ni cuentan la
  retención desde la reunión.

**Siguiente paso concreto.** Revisión y fusión a `docmac`. S7.1 (aceptación de punta a punta) ya no
espera a S6.3. Después: S6.4 (reintento de correos).

**Rama.** `feat/S6.3-calendario-correo` · **Estado.** review

### 2026-11-10 · S6.6 · Auditoría de envíos por correo y borrados por retención · FD (agente)

**Hecho.** En la rama `feat/S6.6-auditoria-correo-borrado`, creada desde `docmac` porque depende
de S6.5. Spec previa (`specs/proposals/S6.6-auditoria-correo-borrado.md`) y TDD.

- Envíos: `EMAIL dossier_manual` (ruta `POST /dossiers/{dossier_id}/email`) y `EMAIL dossier_auto`
  (`deliver_dossier_after_generation`), exitosos y fallidos, sin la dirección del destinatario.
  La ruta de envío entra además en `AUDITED_ROUTES` del middleware.
- Retención: `RETENTION dossier_deleted` (uno por dossier, en la transacción del borrado),
  `RETENTION jobs_deleted` y `RETENTION verification` (`success` = verificado).
- `docs/security/README.md` con la tabla de acciones y consultas SQL de ejemplo.
- Ya no queda ninguna prueba de seguridad omitida.

Verificación en `specs/reports/S6.6-auditoria-correo-borrado.md`.

**Sin terminar.** S6.1 (correo, DG) sigue en `review` aunque está en `main`: S6.6 se tomó igual
porque el código del que depende ya existe. La CI sigue sin correr.

**Lo que hay que saber.**
- **Envío y auditoría:** un fallo de auditoría no cambia el envío (`auditar_envio` nunca lanza).
  En la retención es al revés: sin registro no hay borrado.
- **Nunca el destinatario en `audit_logs`.** `evento_envio` guarda la clase del error, no su
  texto: el servidor SMTP repite la dirección en sus respuestas (por ejemplo, un 550).
- Tras un `rollback`, el dossier de la sesión queda expirado: `evento_envio` lo vuelve a leer, así
  que debe existir todavía. En una prueba, guarda los ids antes de borrar (si no,
  `ObjectDeletedError`).
- `tests/stress/test_ejemplo_estres.py` aún omite los esqueletos de S2.4 y S5.8, que ya están
  cerrados con sus pruebas propias: conviene retirarlos.

**Siguiente paso concreto.** Revisión y fusión a `docmac`. Después, S6.3 (envío automático desde el
calendario), que ya puede auditar con `evento_envio`.

**Rama.** `feat/S6.6-auditoria-correo-borrado` · **Estado.** review

### 2026-11-10 · S6.5 · Retención de 24 horas con borrado verificado · FD (agente)

**Hecho.** En la rama `feat/S6.5-retencion-24h`, con TDD y spec previa
(`specs/proposals/S6.5-retencion-24h.md`). Decisión de FD: **24 h fijas para todos**.

- `services/dossier_retention.py`: plazo único `DOSSIER_RETENTION_HOURS` (24 por omisión).
- `services/dossier_retention_worker.py`: borra todo dossier creado antes del corte y los jobs de
  generación terminados; después del `commit` verifica que no queden filas ni claves de Redis y
  devuelve `ResultadoRetencion`. Revisa cada 600 s.
- Caché: el TTL de Redis nunca supera la retención.
- API: `GET /auth/me` expone `dossier_retention_hours`; las preferencias ignoran
  `dossier_retention_days`.
- Frontend: Configuración → General muestra el plazo en lugar del selector, en los 7 catálogos.
- Las dos pruebas de seguridad que esperaban S6.5 ya corren; queda omitida solo la de S6.6.

Verificación en `specs/reports/S6.5-retencion-24h.md`.

**Sin terminar.** No se revisó la pantalla de Configuración en la app en ejecución. La CI sigue
sin correr (cuenta bloqueada por facturación). La rama se fusiona a `docmac`, no a `main`: FD
decide cuándo pasa a `main`.

**Lo que hay que saber.**
- **`backend/.env` rompe 7 pruebas de créditos.** Trae `DOSSIER_CHARGE_CREDITS=false` para demos.
  Corre la suite completa sin ese archivo (por ejemplo, en un worktree limpio): así pasa, igual
  que en la CI.
- **Varios procesos, un candado.** Cada proceso arranca su worker; el borrado toma
  `pg_try_advisory_xact_lock(6005240)`. Sin él, dos workers contaban dos veces los mismos dossiers.
- **El trigger `fn_debit_credits_on_dossier` cobra al insertar.** Para sembrar muchos dossiers en
  pruebas, usa `dossier_data = {"billing": "none"}` o se acaban los créditos de la organización.
- **Dos pruebas que usan `pg_vacia` sobre la misma base se pisan**: el fixture borra el esquema.
  No corras dos suites a la vez contra el mismo `TEST_DATABASE_URL`.
- `users.dossier_retention_days` quedó sin uso, sin migración. Retirarla es limpieza pendiente.
- Si el despliegue fija `DOSSIER_RETENTION_POLL_SECONDS=3600` (el ejemplo anterior), el borrado
  puede atrasarse hasta una hora; conviene dejarlo en 600 o quitarlo.
- S6.3 (calendario) debe generar dentro de la ventana de 24 h, o el dossier se borra antes de la
  reunión.

**Siguiente paso concreto.** Revisión de un segundo integrante y fusión a `docmac`. Después,
S6.6 (auditoría de correos y borrados), que ya puede usar `ResultadoRetencion`.

**Rama.** `feat/S6.5-retencion-24h` · **Estado.** review

### 2026-11-09 · S2.4–S2.7, S3.3 y S3.4 · Cierre de Europa y prensa · FO (agente)

**Hecho.** Las seis tareas pendientes de FO, en la rama `feat/FO-cierre-europa-prensa`, con TDD:

- **S3.3:** `filtrar_homonimos` en `news/agent.py`. Una mención entra solo si nombra al sujeto
  (todas sus palabras significativas, sin forma jurídica) y, si hay contexto, uno de sus términos.
  El nodo de prensa del grafo la aplica.
- **S2.4 y S2.5:** cada nodo del grafo informa `fuentes_consultadas` (fuente, jurisdicción,
  fecha y resultado). `services/corporate_dossier_telemetry.py` las convierte en
  `agents_activated`, `agents_failed`, `data_sources_used` y `dossier_data["fuentes_consultadas"]`
  en las dos rutas que guardan dossiers corporativos. El cliente europeo corta a 10 s.
- **S3.4:** `services/press_mentions_writer.py` llena `dossier_media_mentions`. No guarda una
  mención incompleta.
- **S2.6:** `tests/test_contraste_jurisdicciones.py`. Hallazgo: Francia era el único registro sin
  URL pública; ahora cita la ficha del Annuaire des Entreprises.
- **S2.7:** `docs/registros-europeos.md`.

Suite local: 1030 passed, 141 skipped; ruff y mypy sin errores.

**Sin terminar.** Las seis quedan en `review`: falta la revisión de un segundo integrante. La CI
no corre desde el 07-11-2026 («account is locked due to a billing issue»), así que el PR no tiene
verificación de GitHub.

**Lo que hay que saber.**
- Las rutas de guardado escribían listas fijas: `data_sources_used` decía «gemini» aunque el
  modelo es DeepSeek, y la generación manual descartaba los agentes fallidos del grafo. Si se
  agrega una fuente al grafo, basta con que su nodo devuelva `fuentes_consultadas`.
- Un dossier servido desde la caché de Redis no trae fuentes ni menciones nuevas: sus listas
  quedan vacías a propósito.
- Para correr las pruebas en este equipo con el Control de aplicaciones de Windows: un venv con
  `--system-site-packages` sobre el Python del sistema funciona; el `.venv` anterior (Python de
  uv) y un venv aislado quedan bloqueados.
- Se ajustó el dato de entrada de una prueba anterior
  (`test_titular_de_prensa_no_puede_fabricar_secciones_del_prompt`): su titular ahora nombra a la
  empresa, porque una mención que no la nombra ya no llega al prompt. Sus aserciones no cambian.

**Siguiente paso concreto.** Que DG o FD revisen el PR y, con la CI de vuelta, mezclarlo y pasar
las seis a `done`. S3.6 (vista de prensa, DG) ya puede leer `dossier_media_mentions`.

**Rama.** `feat/FO-cierre-europa-prensa` · **Estado.** review

### 2026-11-02 (noche) · S6.1 · Correo corto y ■ en el PDF · DG (agente)

**Hecho.** Segunda revisión de DG, que probó el envío desde Dokploy. Dos cambios:

- **Correo corto:** el informe ya no va en el cuerpo, solo la confirmación, la línea del PDF y el
  botón. Si el PDF fallara, el informe vuelve al cuerpo para que el correo no llegue vacío.
- **Sin ■ en el PDF:** usa DejaVu Sans incrustada en lugar de Helvetica.

Pruebas: backend 1106 passed con Postgres; CA7 y CA8 ajustados y CA27 nuevo.

**Lo que hay que saber.**
- **Causa del ■.** Las 14 fuentes estándar del PDF solo traen Windows-1252, y ReportLab dibuja ■
  para cualquier otro carácter. Los modelos escriben U+2011 (guion no separable) en rangos como
  «2010‑2014». La misma hoja de caracteres está antes y después en `specs/reports/S6.1-evidencia/`.
- **Helvetica escondida.** No basta con cambiar los estilos de párrafo. Las celdas de `Table` y la
  fuente inicial del documento también usan Helvetica por omisión; están fijadas con
  `_estilo_tabla` e `initialFontName`. La prueba
  `test_negrita_cursiva_y_codigo_tambien_usan_la_fuente_incrustada` falla si vuelve a aparecer una
  fuente estándar.
- **Origen de las fuentes.** Salen de la distribución de matplotlib (DejaVu 2.x) y su licencia está
  en `assets/fonts/LICENSE-DejaVu.txt`. Pesan 2,9 MB en el repositorio, pero el PDF solo incrusta
  los glifos usados.
- **El dossier que mostró el problema se generó en Dokploy.** No está en `dossier_local`. Dokploy
  tendrá el arreglo cuando despliegue esta rama o `main`.
- **Carrera de ReportLab con fuentes TrueType** (la CI del PR #46 la encontró). La fuente
  registrada es un objeto del proceso, y al guardar cada PDF ReportLab la recorta con un lector
  cuya posición vive en ella. Dos PDF a la vez fallan con `IndexError` o `KeyError` en
  `makeSubset`. Con Helvetica no pasaba, porque las fuentes estándar no se recortan. Ahora los PDF
  se construyen de a uno (`_CONSTRUCCION` en `dossier_pdf.py`). La prueba de estrés usa
  `sys.setswitchinterval(1e-6)` para que la carrera aparezca siempre; sin eso, en local casi nunca
  falla.

**Siguiente paso concreto.** Desplegar en Dokploy y generar otra persona para confirmar el correo
corto y el PDF sin ■. Después, la revisión del PR #45.

**Rama.** `feat/S6.1-envio-dossier-correo` · **Estado.** review

### 2026-11-02 (tarde) · S6.1 · PDF adjunto y envío automático · DG (agente)

**Hecho.** A pedido de DG, el correo del dossier lleva el **PDF adjunto**, con el formato del
detalle web: logo TraceLens, insignias, nombre, fechas, «Informe generado por IA», alertas y
«Página n de N». El código está en `services/dossier_pdf.py` (ReportLab). El envío de Personas es
ahora **automático**: el formulario ya no tiene casilla, sino un aviso. El diseño del correo se
conservó y suma una línea que menciona el adjunto. Empresas y Calendario siguen sin envío
automático, por decisión de DG.

Pruebas:

- Backend: 1096 passed con Postgres.
- Frontend: 619 passed.
- La app real se verificó con un receptor SMTP local, por el envío automático y por el manual.

**Lo que hay que saber.**
- **ReportLab y no WeasyPrint.** WeasyPrint pide Pango y Cairo del sistema, que el runtime de
  Render no tiene. Las fuentes estándar de ReportLab cubren Windows-1252: un emoji sale ■, sin
  romper el PDF.
- **El PDF nunca impide el correo.** Si falla, el correo sale sin adjunto y queda un `warning`.
  Una fila de tabla que no cabe en una página se escribe como «encabezado: valor»: ReportLab no
  parte filas y lanzaría `LayoutError`.
- **Se retiró `send_email`** de `PersonResearchRequest`, junto con sus pruebas: la del valor por
  omisión y la de la huella de deduplicación. Pydantic ignora el campo si un cliente viejo lo manda.
- **Pruebas que leen el PDF.** `pypdf` está en `requirements-dev.txt` para leer el PDF de vuelta.
  El logo para el PDF es una copia reducida en `src/dossier/assets/tracelens-logo.png`; si cambia
  el de `frontend/public/`, hay que regenerarla.
- **Datos de prueba.** En `dossier_local` quedó otro dossier sintético de `qa-s61@example.com`.

**Siguiente paso concreto.** El mismo de la entrada anterior: probar con la cuenta Gmail del
proyecto, abrir el PR y pedir la revisión.

**Rama.** `feat/S6.1-envio-dossier-correo` · **Estado.** review

### 2026-11-02 · S5.6 · S5.7 · S6.1 · Envío del dossier por correo (Gmail SMTP) · DG (agente)

**Hecho.** El dossier se puede enviar completo por correo con Gmail SMTP y una contraseña de
aplicación, a pedido de DG:

- **Servicio SMTP** (`services/email_service.py`).
- **Plantilla** (`services/dossier_email.py`): HTML y texto en seis idiomas.
- **Envío automático** al terminar un job de Personas con `send_email=true`.
- **Envío manual** con `POST /dossiers/{id}/email`.
- **Campos nuevos:** `email_delivery` en `GET /dossiers/{id}` y `email_delivery_available` en
  `GET /auth/me`.
- **Interfaz:** casilla en Personas, panel en el detalle del dossier y textos en los catálogos.

Pruebas:

- Backend: 1055 passed con Postgres local (unitarias, integración, estrés y seguridad).
- Frontend: 620 passed en Vitest.
- La app real se probó con un receptor SMTP local.
- Contrato: `specs/proposals/S6.1-envio-dossier-correo.md`. Verificación:
  `specs/reports/S6.1-envio-dossier-correo.md`.

**Sin terminar.** Falta probar contra Gmail real con la contraseña de aplicación del proyecto.
Siguen pendientes la revisión del segundo integrante y el PR.

**Lo que hay que saber.**
- **Sin `ENCRYPTION_SECRET`.** Hay una sola cuenta remitente por instancia, en `SMTP_*`. No se
  guardan credenciales en la base, así que no hace falta la variable que pedía la nota de S5.6.
  La tabla `email_integrations` sigue sin modelo.
- **`smtplib`, no `aiosmtplib`.** El worker y las rutas son síncronos. Está escrito en la
  actualización del ADR 0005.
- **El correo nunca rompe el job.** Se envía después del `commit` que deja el job `completed`.
  Si falla, el job y el dossier quedan igual y solo hay un `warning` en el log. El usuario puede
  reenviar desde el detalle.
- **Destinatario fijo.** Siempre es el usuario de la sesión, sin campo para elegirlo. Entre dos
  envíos manuales del mismo dossier hay 60 s. La fila se bloquea con `FOR UPDATE`, así que diez
  clics simultáneos mandan un solo correo (`tests/stress/test_dossier_email_estres.py`).
- **Servidor SMTP de prueba.** `tests/conftest.py` tiene la fixture `servidor_smtp`: un SMTP real
  en loopback que guarda los mensajes. Úsala para cualquier prueba futura de correo.
- **Carpeta de trabajo.** Desde que el proyecto pasó a `Fase_2/…`, el `.venv` y `node_modules`
  siguen en `backend/` y `frontend/` de la raíz del repositorio (sin seguimiento). En esta sesión
  se enlazaron con symlinks, excluidos en `.git/info/exclude`. Turbopack no acepta el enlace:
  usa `npm run dev`, que pasa `--webpack`.
- **Datos de prueba.** En `dossier_local` quedaron el usuario `qa-s61@example.com`, su
  organización «QA S6.1» y un dossier «Ana Prueba Ficticia». Para pruebas con Postgres se creó la
  base local `dossier_test` (`TEST_DATABASE_URL=postgresql://localhost/dossier_test`).

**Siguiente paso concreto.** Poner `SMTP_USERNAME` y `SMTP_PASSWORD` de la cuenta Gmail del
proyecto en `backend/.env` y enviar un dossier desde el detalle (`docs/dev/correo-gmail.md`).
Después, abrir el PR y pedir la revisión.

**Rama.** `feat/S6.1-envio-dossier-correo` · **Estado.** review (S5.6, S5.7, S6.1)

### 2026-10-22 · Validación de los PR del 2026-10-19 · FO (agente)

**Hecho.** Se validaron y mezclaron en main los 12 PR abiertos (#17–#19, #21–#23, #25–#29, #33)
y se cerraron las 11 tareas ad hoc que estaban en `review` (BUG-2026-10-19-01 a 07,
CHORE-2026-10-19-01 a 03, DOC-2026-10-19-01). Por indicación de FO, la revisión la hicieron
agentes independientes en lugar del segundo integrante. Además, se corrió la suite completa
sobre la integración de los 12: backend 851 passed, frontend 606 passed, eslint sin errores y
tsc limpio. La CI quedó en verde en cada PR hacia main.

**Lo que hay que saber.**
- Correcciones hechas durante la revisión, con su prueba:
  - #17: regresión con un único «Contacto 1:» y un «Email:» sin número (commit `2db0559`).
  - #27: dominios de prueba `acme.test` y guía para deshacer con los dos campos.
  - #21: el conflicto add/add de `calendar-meeting-format.test.ts` con el PR #30 se resolvió
    conservando las dos suites.
- #21 reintroducía en una prueba el nombre de una persona real que el PR #30 había quitado. Se
  reemplazó por «Valeria Ruiz Prueba». Revisa los nombres de las pruebas antes de abrir un PR.
- Las pilas (#17→#27 y #21→#28→#29) se mezclaron desde la cima hacia main. Ninguna rama se
  borró.
- Hallazgos menores que quedan anotados en `notes` de cada tarea. Los que conviene tomar
  primero:
  - BUG-2026-10-19-06: «Contactos: Ana Pérez, CEO» crea una persona «CEO», que puede consumir
    créditos de PDL.
  - BUG-2026-10-19-07: la marca de correo ajeno todavía no se muestra en la interfaz.

**Siguiente paso concreto.** Registrar como tareas los dos seguimientos de arriba, si el equipo
los acepta. Sincronizar la copia pública con `scripts/sincronizar_repo_publico.sh --push`.

**Rama.** `chore/harness-validacion-2026-10-22` · **Estado.** done (11 tareas)

### 2026-10-19 (tarde) · Retroalimentación docente, repo público y tareas nuevas · FO (agente)

**Hecho.**
- **PR #25–#29 abiertos.** Sus cinco tareas pasaron a `review`, con el PR en `evidence`:
  - PR #28 · BUG-2026-10-19-05, apilado sobre #21.
  - PR #29 · BUG-2026-10-19-06, apilado sobre #28.
  - PR #27 · BUG-2026-10-19-07, apilado sobre #17.
  - PR #25 · CHORE-2026-10-19-03.
  - PR #26 · DOC-2026-10-19-01.
- **PR #30 mezclado** (datos personales): el PDF de la Guía Fase 1 sin RUT, `SEC_USER_AGENT` sin
  correo real y ejemplos con datos ficticios.
- **Copia pública** [`Xamppy/Project-Dossier-public`](https://github.com/Xamppy/Project-Dossier-public):
  0 RUT en todo el historial, gitleaks solo con falsos positivos y la CI pública en verde.
- **Evidencias de la Fase 2** en `docs/evidencias/fase2/`: #31 (interfaz), #32 (técnicas) y #35
  (GitHub), los tres mezclados.
- **Informe v2** en `docs/documentos-capstone/` (PR #34).
- **Tareas nuevas** (`pending`, sprint 2, vencen el 2026-11-01 salvo DOC-2026-10-19-02, que
  vence el 2026-10-26):
  - SEC-2026-10-19-01 (FD): actualizar `pyjwt` y `next` por vulnerabilidades conocidas.
  - CHORE-2026-10-19-04 (FO, y FD para la protección de rama): redespliegue en Dokploy,
    PostgreSQL en la CI y protección de `main`.
  - BUG-2026-10-19-08 (FO): `credit_ledger.balance_after` repetido con dos dossiers en la misma
    sentencia.
  - BUG-2026-10-19-09 (DG): el aviso flotante de generación muestra la hora en UTC.
  - BUG-2026-10-19-10 (FO): el saneador HTML borra un `<correo>` escrito tal cual.
  - CHORE-2026-10-19-05 (FO): el script de sincronización del repo público falla en Git Bash.
  - DOC-2026-10-19-02 (FD): validar el texto sobre su avance en el informe de la Fase 2.
- **«cinco idiomas» en `.harness/`:** corregido en `PROMPT.md` y en el título de S3.7, a «seis
  idiomas (siete catálogos, con en-gb como variante)».
- **`AGENTS.md` no se tocó:** el PR #33 ya añade la fila «Copia pública» en la tabla de temas.
- **Estados:** antes había 49 `done`, 43 `pending` y 6 `review` (98 tareas). Ahora hay 49 `done`,
  45 `pending` y 11 `review` (105 tareas). `next.py --check` da OK.

**Sin terminar.**
- Revisión del segundo integrante de los PR #17–#19, #21–#23 y #25–#29. Ninguno se mezcló.
- El PR #33 (procedimiento de la copia pública) sigue sin mezclar.
- Faltan respuestas del equipo sobre la fecha de corte, el plazo de S0.15, el texto de FD en el
  informe e ISO 25010.

**Lo que hay que saber.**
- **Por qué existe la copia pública:** el PDF original de la Guía Fase 1, con los RUT de los
  integrantes, quedó en el historial del repo privado. Además, GitHub guarda los `refs/pull/*`,
  que no se pueden borrar sin el soporte de GitHub. Por eso se publica una copia con el
  historial reescrito en lugar de limpiar el privado.
- **Cómo sincronizarla:** `scripts/sincronizar_repo_publico.sh` clona `main` del privado, lo
  filtra con `git filter-repo`, revisa RUT en todo el historial (también dentro de PDF y DOCX) y
  corre gitleaks. Con `--push` hace push forzado al público. Los SHA cambian en cada
  sincronización. El procedimiento está en `docs/dev/repo-publico.md` (PR #33). En Git Bash el
  script falla hoy (CHORE-2026-10-19-05).
- **GitHub cuenta a «claude» como contribuidor** por los `Co-Authored-By` de los commits.
- **gitleaks marca `ClaveFicticia-2026`** en
  `docs/evidencias/fase2/_herramientas/registrar_usuario_ficticio.py`. Es un falso positivo: es
  la contraseña de una cuenta ficticia de prueba.
- **Vitest con cobertura en Windows** necesita un `testTimeout` mayor que el de omisión.
- **Una prueba de estrés falla si la máquina está cargada.** Antes de tratarla como regresión,
  hay que repetirla con la máquina libre.
- **Agentes en worktrees aislados:** usan junctions a `node_modules` y a `backend/.venv` del
  worktree `mako`.
- **PR apilados:** #28→#21, #29→#28 y #27→#17. Hay que mezclarlos en orden. Al mezclar la base,
  hay que cambiar la base del PR siguiente a `main`.

**Siguiente paso concreto.** Revisar en este orden: #18, #23, #17→#27, #21→#28→#29 y después el
resto. Luego sincronizar la copia pública.

**Rama.** `chore/harness-traspaso-2026-10-19-b` · **Estado.** 5 tareas más en `review` y 7
nuevas en `pending`

---

### 2026-10-19 · Correcciones en paralelo (6 PR) · FO (agente)

**Hecho.** Las seis tareas abiertas en la entrada anterior tienen PR y pasaron a `review`, con el
PR en `evidence`. Cada una la trabajó un agente en su propio worktree.

- PR #19 · BUG-2026-10-19-01: límite de 72 bytes de bcrypt al cambiar la contraseña.
- PR #17 · BUG-2026-10-19-02: PDL se consulta con el correo de cada asistente.
- PR #22 · BUG-2026-10-19-03: armazón del dashboard adaptable a 375 px, con menú lateral en móvil.
- PR #21 · BUG-2026-10-19-04: «Contacto 1:» ya no da el falso «sin contacto».
- PR #23 · CHORE-2026-10-19-01: `agentRules: false` y `.gitignore` para lo que genera `next dev`.
  Se rebasó sobre `main`: chocaba en `AGENTS.md` con el #20 y se conservaron ambas partes.
- PR #18 · CHORE-2026-10-19-02: Vitest compatible con Node 26.
- **Tareas nuevas** (`pending`, sprint 2, vencen el 2026-11-01): BUG-2026-10-19-05, -06 y -07
  (FO), CHORE-2026-10-19-03 (FD) y DOC-2026-10-19-01 (EQ). BUG-2026-10-19-07 depende de -02.
- **Estados:** antes había 49 `done`, 38 `pending` y 6 `in_progress` (93 tareas). Ahora hay
  49 `done`, 43 `pending` y 6 `review` (98 tareas). `next.py --check` da OK.

**Sin terminar.** Los seis PR esperan la revisión del segundo integrante; ninguno se mezcló. La
CI de los PR quedó en cola: hay que confirmarla en Actions.

**Lo que hay que saber.**
- **#19:** `NewPassword`, en `backend/src/dossier/schemas/auth.py`, es el único sitio del límite
  de 72 bytes. Todo campo futuro que fije contraseña, como el restablecimiento, debe usarlo.
  - Dentro del `Annotated`, `Field` va antes de `BeforeValidator`, o el mínimo cambia el `type`
    del error.
  - bcrypt 5 rechaza más de 72 bytes también al verificar, y `verify_password` lo convierte en
    `False`. Una cuenta antigua con contraseña larga, hasheada cuando se truncaba, no podría
    entrar. Es un riesgo latente que no se observó.
  - Las pruebas de ruta de `/auth/me/*` corren sin Postgres sustituyendo `get_current_user` y
    `get_db_if_configured`.
- **#17:** la causa estaba en `calendar_event_dossiers.py`. Al asistente sin correo se le asignaba
  el primer correo corporativo del evento, y el guardado usaba `parsed["person_email"]`. Ahora,
  con varios asistentes, quien no declara `Email N:` se busca solo por nombre, empresa y país:
  puede haber menos aciertos, pero los de antes eran de otra persona. Los dossiers ya guardados no
  se corrigen (BUG-2026-10-19-07).
- **#21:** la fuente de verdad es el backend (`calendar_meeting_labels.py`), y hay una prueba de
  paridad de etiquetas entre el frontend y el backend. `NUMBERED_CONTACT` pasó a llamarse
  `NUMBERED_CONTACT_PATTERNS`, una tupla. `business_signal_patterns` ahora reconoce «Contacto 1:».
  Los defectos de etiquetas que siguen abiertos están en BUG-2026-10-19-05 y -06.
- **#22:** no animar `visibility` al abrir el cajón, o `focus()` falla; jsdom no lo detecta. La
  campana de notificaciones (`fixed z-50`) queda por encima del fondo del cajón en móvil.
- **#18:** `execArgv` solo aplica con `pool: "forks"`; si se cambia a `threads`, vuelve el fallo.
  La opción es condicional porque Node 20 la rechaza, y la CI usa Node 20. `npm ci` con el npm de
  Node 26 no ejecuta los scripts de instalación de las dependencias.
- **#23:** `next dev` solo genera `AGENTS.md`/`CLAUDE.md` si detecta un agente en el entorno
  (`CLAUDECODE`, `AI_AGENT`). Hasta que entre el #18, la suite de esa rama necesita
  `NODE_OPTIONS=--no-experimental-webstorage`.
- **Agentes en worktrees aislados:** no tienen `backend/.venv` ni `node_modules`. Se usaron
  junctions hacia los del worktree `mako`, o `npm ci`. `qa.py` hay que correrlo con el Python
  del venv.

**Siguiente paso concreto.** Revisar y mezclar en este orden: #18 primero (desbloquea Vitest en
Node 26), después #23 y luego los demás. Los PR #17 y #21 tocan el mismo archivo sin conflicto.

**Rama.** `chore/harness-traspaso-2026-10-19` · **Estado.** 6 tareas en `review` y 5 nuevas en
`pending`

---

### 2026-10-19 · Cierre de revisiones y hallazgos (harness) · FO (agente)

**Hecho.** Se actualizó el harness por indicación de FO, que informó que las revisiones del
segundo integrante ya se hicieron y quedaron aprobadas. Se trabajó sobre `main` en `4e55155`.

- **Integrado hoy en `main`:** PR #13 (S5.1), #14 (S5.10), #15 (S5.4) y #16 (BUG-2026-10-14-01).
  Las cuatro tareas quedaron `done`, con su PR en `evidence`.
- **Revisión aprobada, de `review` a `done` (18):** S1.6, S1.8, S1.9, S2.1, S2.2, S2.3, S3.1,
  S3.2, S4.1–S4.7, BUG-2026-10-05-01, UX-AUTH-01 y UX-CAL-02. No había otras en `review`.
- **Abandonadas, verificadas en `main` y cerradas (5):**
  - UX-CAL-01: los tres documentos de `evidence` existen, y UX-CAL-02 ya está en `main`.
  - UX-KPI-01: `GET /dashboard/summary` y sus tarjetas están en `main`. Backend: 73 passed y 36
    skipped (integración sin Postgres). Frontend: 47 en verde.
  - BUG-2026-09-24-01: `TimezoneSelect` está en `main`, con 2 pruebas en verde.
  - BUG-2026-09-26-01: `CountrySelect` está en `main`, con 3 pruebas en verde.
  - DOC-2026-10-04-01: el `.docx` de `evidence` está en `main`.
- **Tareas nuevas** (sprint 2, responsable FO, vencen el 2026-10-26, `in_progress`). Sus ramas
  las trabajan otros agentes:
  - BUG-2026-10-19-01: bcrypt al cambiar la contraseña.
  - BUG-2026-10-19-02: PDL consultado con el correo de otro asistente.
  - BUG-2026-10-19-03: armazón del dashboard a 375 px.
  - BUG-2026-10-19-04: falso «sin contacto» con «Contacto 1:».
  - CHORE-2026-10-19-01: `AGENTS.md` y `CLAUDE.md` que genera `next dev`.
  - CHORE-2026-10-19-02: Vitest con Node 26.
- **Estados:** antes había 22 `done`, 39 `pending`, 18 `review` y 8 `in_progress` (87 tareas).
  Ahora hay 49 `done`, 38 `pending` y 6 `in_progress` (93 tareas).
- **`next.py --check` da OK.** Fallaba por «DG (agente)» con tres tareas a la vez; al cerrarlas,
  se resolvió sin tocar el script.
- **`CLAUDE.md` y `AGENTS.md`:** se corrigió lo que había dejado de ser cierto, que era la CI,
  Alembic, ruff y mypy, eslint, los conteos de pruebas, `gemini/` y `dossier_data`.

**Sin terminar.** S0.15 no se tocó, porque exige un acuerdo por escrito con el docente guía.
No quedó ninguna tarea abandonada sin cerrar.

**Lo que hay que saber.**
- **El espejo de Trello no se actualizó.** Hay que reflejar a mano los 27 cierres y las seis
  tareas nuevas en el tablero.
- **La CI de los PR #13–16 quedó en cola al mezclar.** Hay que comprobar en Actions que pasó
  sobre `main`.
- **Cada tarea nueva lleva su propio `owner_session`** («FO (agente, BUG-2026-10-19-01)», etc.).
  Con «FO (agente)» en las seis, `--check` falla de nuevo, porque cuenta las `claimed`/`in_progress`
  por sesión. Se siguió el mismo criterio que DG en S5.4 y S5.10.
- **Las pruebas de integración de UX-KPI-01 no se corrieron con Postgres.** Las 36 se omiten sin
  `TEST_DATABASE_URL`, así que el cierre se apoya en las unitarias, de estrés y de seguridad.
- **Conteos verificados hoy en `main`:**
  - Backend: 659 passed y 121 skipped sin Postgres. De las omitidas, 109 piden
    `TEST_DATABASE_URL` y 12 esperan S2.4, S3.9, S4.10, S5.8, S6.5, S6.6 y S6.7.
  - Frontend: 522 pruebas en 40 archivos.
  - ruff, mypy y eslint: 0 errores. eslint deja 1 advertencia en `register/page.test.tsx`.
- **Vitest con Node 26 falla sin `NODE_OPTIONS=--no-experimental-webstorage`.** Se comprobó con
  `localStorage.clear` indefinido. La CI usa Node 20 y no lo sufre.
- **El dashboard tiene siete idiomas, no cinco** (`it` y `pt` en `frontend/src/i18n/messages/`).
  `CLAUDE.md` («dashboard en cinco idiomas») y la tabla de `AGENTS.md` aún dicen cinco. No se
  corrigió porque queda fuera de «Estado real del repositorio».

**Siguiente paso concreto.** Reflejar los cambios en Trello, revisar la CI de `main` en Actions
y revisar los PR de las seis tareas nuevas a medida que se abran.

**Rama.** `chore/harness-cierre-revisiones` · **Estado.** 27 tareas `done` y 6 nuevas en
`in_progress`

---

### 2026-10-16 · S5.4 (frontend) · DG (agente Claude, S5.4)

**Hecho.** Avance real y resultados parciales en Calendario (Google/Outlook) y Personas (Registros PDL y Web pública), consumiendo el ADR 0009 y los 8 ejemplos de S5.10 sin pedir cambios de contrato.

- **Reducer** (`lib/dossier-job-progress.ts`) y **clasificación** (`lib/dossier-job-outcome.ts`) puros.
- **Eventos** por la única suscripción de S5.1, sin streams en componentes ni GET por evento.
- **Componentes:** `DossierAgentProgress`, `PersonResearchProgress`, `PersonResearchPartialResults`, `DossierJobProgressDetails` y `JobOutcomeNotice`.
- **Pantallas:** paneles en el detalle de la reunión y en Personas; lista compacta en los avisos de Calendario.
- **Personas recuerda la ejecución consultada** aunque termine, al navegar y al recargar.
- **Idiomas:** 85 textos nuevos en seis idiomas (en-gb hereda de en).

Son 216 pruebas nuevas (509 en verde); eslint y tsc, limpios. La demostración en navegador, con backend real y proveedores simulados, encontró dos defectos que ya están corregidos. Reporte: `specs/reports/S5.4-resultados-parciales-agentes.md`, con capturas en `specs/reports/S5.4-evidencia/`.

**Sin terminar.** Push y PR (esperan la autorización de DG), revisión del segundo integrante y evidencia en Trello. S5.4 queda en `in_progress`.

**Lo que hay que saber.**
- **Cadena de ramas:** `feat/S5.4-resultados-parciales-agentes` sale de S5.10 (`5b1ce9e`), que sale de S5.1. Ninguna está en `main` ni tiene PR: el orden natural es S5.1 → S5.10 → S5.4.
- **`next dev` 16.3 escribe `frontend/AGENTS.md` y `frontend/CLAUDE.md`** al arrancar (función `agentRules`), y el texto pide commitearlos. No se commitearon y se borraron. Conviene decidir: gitignore, `agentRules: false` o versionarlos.
- **Hallazgo de backend, sin tocar:** en Calendario con varios asistentes, PDL se consultó para el segundo con el correo del primer participante (`{"email": "ana@example.com"}` para Beto). Con PDL real podría traer el perfil de otra persona y cobrarlo. Merece tarea propia.
- **El lanzador de vistas previas del navegador integrado se quedó en «starting» sin salida**, con backend y frontend. Los servidores de la demo se levantaron por terminal: backend en :8010 contra `dossier_s54_test` (creada y borrada) y frontend en :3010. Los servidores de DG en :3000 y :8000 no se tocaron.
- **Para simular Calendario sin Google** hay que parchear en el módulo `dossier.api.app` (no en el objeto FastAPI):
  - `_google_token_for_calendar_route`
  - `listar_reuniones_google_rango`
  - `_filter_reuniones_for_app_user`
  - `obtener_reunion_google_por_id`

  `import dossier.api.app` devuelve el objeto `app`; hay que usar `importlib.import_module`. La URL de base va por `_database_url_for_sqlalchemy` (psycopg 3, no psycopg2).
- **uvicorn espera a los streams al recibir SIGTERM**, así que el worker termina el job antes de cerrar. Para simular un corte de red hace falta `kill -9`.
- **La síntesis estructurada valida el esquema:** un `conversation_starters` con textos sueltos no valida y dispara el respaldo Markdown. Así se vio en vivo el caso «recuperado con el plan B».
- **El armazón del dashboard no es adaptable a 375 px** (`main` con `ml-64`), y la página se desplaza en horizontal. El panel nuevo no desborda dentro de su contenedor. Defecto previo, documentado aparte.
- **El aviso «No se detecta contacto en la descripción» es un falso positivo** con «Contacto 1:» (expresión regular de `CalendarEventDetails`). Defecto previo, sin tocar.
- **`next.py --check` sigue fallando** solo por el problema previo de «DG (agente)» con tres tareas.

**Siguiente paso concreto.** DG decide el push y los PR en orden (S5.1, S5.10, S5.4) y pide la revisión del segundo integrante. Después, una tarea para el correo cruzado de asistentes en Calendario y otra para el armazón móvil.

**Rama.** `feat/S5.4-resultados-parciales-agentes` · **Estado.** S5.4 `in_progress`

---

### 2026-10-15 · S5.10 (seguimiento backend de S5.4) · DG (agente Claude, S5.10)

**Hecho.** Contrato adoptado en el [ADR 0009](../docs/architecture/decisions/0009-contrato-progreso-por-scopes.md) y backend instrumentado de punta a punta:

- **Modelo y coordinador:** progreso por scopes guardado en `result_payload["_progress"]`, con una transacción por cambio, el job bloqueado y la publicación después del commit.
- **Grafo corporativo:** cada agente informa su inicio y su terminal reales, y Europa, prensa y síntesis publican vista previa.
- **Personas:** PDL y Web pública emiten sus etapas reales, y el parcial de perfiles sale antes del LLM.
- **Wrappers:** el de Personas y el de Calendario informan caché y guardado.
- **Worker y cancelación:** fusionan y cierran el progreso; `serialize_job` expone `progress`.
- **Stream:** dos pestañas sobre el mismo job ya no se quedan colgadas.
- **Fixtures para S5.4:** 8 escenarios en `specs/fixtures/S5.10-progreso/`.

Son 149 pruebas nuevas. La suite backend da 737 passed con Postgres de prueba y 646 sin él, y `qa.py --full --since 03d76c6` está en verde. BE2 en un proceso: máximo 7,67 ms con Postgres local. Reporte: `specs/reports/S5.10-progreso-etapas-parciales.md`.

**Sin terminar.** Push, PR, revisión del segundo integrante y tarjeta de Trello de S5.10, que DG tiene que crear. S5.10 queda en `in_progress` hasta abrir el PR. El frontend de S5.4 no se empezó.

**Lo que hay que saber.**
- **La rama `feat/S5.10-progreso-etapas-parciales` sale de la de S5.1 (`03d76c6`), no de `main`.** S5.10 solo existe allí. Hay que integrar primero S5.1, o rebasar.
- **`agent_progress` cambió de forma.** El de S4.9 (solo fallos, al final, con el job ID en `dossier_id`) ya no se emite; se borraron su función y sus 2 pruebas.
- **No hay vista previa de UK ni de USA.** `build_uk/us_corporate_context_markdown` intercalan diagnósticos internos («Error al analizar el documento: …») aun cuando el agente termina bien. Para publicarlos hace falta una proyección pública propia.
- **Cómo pasan los nodos el motivo y la vista previa.** Un nodo del grafo puede devolver la clave privada `_progreso`; el envoltorio de `build_corporate_dossier_graph` la retira antes de LangGraph. Llamar al nodo suelto la devuelve, y las pruebas existentes lo toleran porque leen por clave.
- **Las pruebas pueden leer el código fuente.** `test_person_depth_alignment.py` inspecciona `run_person_research_and_persist`: extraer el guardado a otra función la rompe. Por eso `persistence_error` de Personas lo marca el worker cuando el pipeline lanza con `person.persist` en curso.
- **Un error de proveedor no activa el respaldo Markdown.** `StructuredSynthesisError` hereda de `RuntimeError`; el respaldo solo corre con JSON inválido. Un `requests.Timeout` de PDL se sigue propagando y hace fallar el job, como antes; ahora la etapa queda `failed (provider_timeout)`.
- **El bus podía dejar colgado un segundo stream.** Su `forget()` reinicia la numeración. Si otra pestaña entregaba el terminal y limpiaba el bus, este stream esperaba hasta los 600 s. Ahora la consulta a la base le entrega el terminal.
- **Fixtures.** `backend/scripts/generar_fixtures_progreso.py` las regenera contra una base `…test…` (borra su esquema). `test_progress_fixtures.py` las valida sin base.
- **Base de prueba.** Para las pruebas con Postgres se creó `dossier_s510_test` y se borró al terminar. No se tocó `dossier_local` ni se llamó a ningún proveedor real.
- **Cancelar durante el guardado del Calendario** deja el job `completed`, como antes, con `person.persist` en `skipped (not_reached)`. Documentado como límite.

**Siguiente paso concreto.** DG decide el push y el PR de S5.10. Si S5.1 entra antes en `main`, conviene rebasar S5.10 sobre `main`. Después viene el frontend de S5.4 con las fixtures y el ADR 0009, sumando `progress` a `DossierGenerationJobApi`.

**Rama.** `feat/S5.10-progreso-etapas-parciales` · **Estado.** S5.10 `in_progress`

---

### 2026-10-15 · S5.1 (push), S4.9 (revisión) y alta de S5.10 · DG (agente Claude)

**Hecho.** Tres decisiones de DG, en este orden. **S5.1:** la rama está en origin sin PR, por decisión de DG; queda anotado en S5.1, que sigue `in_progress`. **S4.9 (FO):** revisada y aprobada por DG como segundo integrante. Cumple el criterio del plan de trabajo: con un agente forzado a fallar, el canal emite el fallo y la generación continúa con los datos parciales. Pasan las 20 pruebas de S4.9 y otras 64 de S4.8 y del grafo de cinco nodos, contra un Postgres de prueba; la suite backend da 590 passed y 12 skipped; ruff y mypy, limpios. Una verificación de extremo a extremo, no commiteada (worker y grafo reales, agente UK forzado a fallar, stream SSE con un cliente conectado), recibió `job_status` queued → running → `agent_progress` de `agent_corporate_uk` → `job_completed`, y el dossier corporativo quedó `complete` con `agents_failed`. **S5.10:** creada a nombre de DG, «Instrumentar progreso por etapas y resultados parciales para S5.4 (backend)», con `depends_on` S4.9 y `blocks` S5.4; S5.4 la suma a sus dependencias y el plan de S5.4 la nombra en la secuencia, en B0, en ambos prompts y en su registro.

**Sin terminar.** El PR de S5.1, cuando DG lo indique; S5.1 pasa a `review` al abrirlo. La tarjeta de Trello de S5.10: el navegador de la sesión no tiene sesión de Trello, así que la crea DG. La evidencia de S5.1 en su tarjeta. S5.10 no se reclamó ni se empezó.

**Lo que hay que saber.**
- **La aprobación de S4.9 y la tarea S5.10 solo existen en `feat/S5.1-dashboard-canal-estados`, todavía no en `main`.** La sesión que tome S5.10 debe partir de esa rama o esperar a que se integre. Desde `main`, `next.py` no muestra S5.10 y sigue viendo S4.9 en `review`.
- La carpeta principal del repo estaba en `codex/fix-register-password-bytes` (BUG-2026-10-14-01). Esta sesión trabajó en un worktree de la rama de S5.1 para no tocarla.
- **Lo que S4.9 no hace y S5.10 tiene que cubrir:**
  - `agent_progress` solo se publica para fallos, y después de que vuelve el grafo completo, no al iniciar ni al cerrar cada nodo. Solo ocurre en jobs de calendario.
  - Los nombres son los de los nodos (`agent_corporate_uk`), no los del ADR 0006 (`uk_corporate`), y el campo `dossier_id` lleva el job ID.
  - Un cliente que conecta después del evento no lo recibe: al conectar solo se le envía el último evento, y el reenvío solo funciona con `Last-Event-ID` dentro del buffer.
  - El evento `partial_result` que el ADR 0006 atribuía a S4.9 no existe ni era criterio de la tarea; queda en S5.10.
- La evidencia original de S4.9 hablaba de 28 pruebas: el commit `41b762e` añadió 20 (7 unitarias, 10 de integración y 3 de estrés).
- **Las pruebas contra Postgres se omiten sin `TEST_DATABASE_URL`**, y en local no existe ninguna base de prueba: hay que crear una cuyo nombre contenga «test», porque `pg_vacia` borra su esquema. Para esta revisión se creó `dossier_s49_test` y se borró al terminar.
- **Para probar un job de calendario de punta a punta sin red:**
  - Con `external_event_id` nulo, `_refresh_reunion_for_job` usa el snapshot sin llamar a Google ni a Microsoft.
  - Con alcance `dual` también corren los nodos de Europa y prensa, así que hay que simular `eu_registry.agent.run_eu_registry_agent` y `news.agent.collect_press_mentions`, además de UK, USA, el LLM y `resolve_corporate_brief`.
  - La organización no puede tener plan `free`, que omite el corporativo.
- En esa prueba, aun con la lista de participantes vacía, se guardó además una fila de persona en `failed` (`agents_failed = ['deepseek_person_analysis']`), y el job terminó `completed`. No se investigó el origen; es relevante para el caso «dossier guardado con ID pero en failed» de S5.4.
- `next.py --check` ya fallaba antes de esta sesión porque «DG (agente)» tiene tres tareas `in_progress`: BUG-2026-09-24-01, BUG-2026-09-26-01 y UX-KPI-01. No se tocaron.
- La sección «Dependencia backend» de la spec de S5.4 todavía dice que FO/equipo debe registrar la tarea y que no se tomen S4.8/S4.9 en `review`. Quedó desactualizada: mandan el plan y `feature_list.json`.

**Siguiente paso concreto.** DG: abrir el PR de S5.1 cuando quiera, crear la tarjeta de Trello de S5.10 y adjuntar la evidencia de S5.1. Después, S5.10 en su propia sesión, con el prompt backend del plan de S5.4 y partiendo de esta rama.

**Rama.** `feat/S5.1-dashboard-canal-estados` · **Estado.** S4.9 `done`; S5.1 `in_progress`; S5.10 `pending`

---

### 2026-10-14 · BUG-2026-10-14-01 · DG (Codex)

**Hecho.** Tras auditar el defecto y recibir autorización del usuario, se conservó
bcrypt y se agregó validación de 72 bytes UTF-8 al esquema del registro. El exceso
responde 422 con tipo estable `password_too_long_bytes`; el formulario lo bloquea y
traduce también el error de la API en los siete idiomas. Sin truncar ni cambiar hashes.
Spec, documentación y reporte de verificación actualizados. TDD comprobado en rojo
(18 backend y 10 frontend fallidas) y después 44 pruebas nuevas en verde (31/13).
`qa.py --full` con PostgreSQL temporal: salida 0, backend 621 passed/12 skipped,
Vitest y build aprobados. Tsc/mypy limpios; Ruff en código y pruebas modificadas limpio.

**Sin terminar.** Push, PR, revisión de un segundo integrante, evidencia Trello y
despliegue. Tarea en `in_progress`; no se marca done por el autor.

**Lo que hay que saber.** bcrypt 5.0.0 rechaza más de 72 bytes, aunque el esquema
admitía 128 caracteres. La validación corre antes del límite de caracteres para que
incluso 129 ASCII devuelvan el mensaje acordado. Se probaron 72/73 bytes, tildes,
emojis, cuentas personales/empresa, login y ausencia de filas parciales. Invitaciones
comparten la validación: se probó rechazo sin consultas a DB. Los otros flujos de
credenciales no se modificaron. QA conserva 25 hallazgos Ruff en archivos ajenos a
la tarea y ESLint un warning. Entorno existente Python 3.14.7; no repetido en 3.12.
No se usó `.env` ni datos reales; PostgreSQL de pruebas separado, detenido al terminar.

**Siguiente paso concreto.** Revisar el diff de esta rama y el reporte
`specs/reports/BUG-2026-10-14-01-registro-bcrypt.md`; integrar mediante PR y revisión
del segundo integrante antes de desplegar.

**Rama.** `codex/fix-register-password-bytes` · **Estado.** `in_progress`

---

### 2026-10-13 · S4.8 (revisión) y S5.1 · DG (agente Claude)

**Hecho.** DG revisó S4.8 como segundo integrante y la marcó `done` (21 pruebas del canal en verde, ruff limpio); **CA2 `agent_progress` se trasladó a S5.4**, que ya lo cubre. Después se implementó S5.1: `DossierJobsProvider` deja el `setInterval` de 3 s y sigue cada job remoto activo (Calendario Google/Outlook, Personas PDL/Web pública) por `GET /dossier-generation-jobs/{id}/stream` con `@microsoft/fetch-event-source` 2.0.1. Adaptador en `frontend/src/lib/dossier-job-stream.ts`; la página de Personas muestra cortes y «Reconectar». 78 pruebas nuevas (293 en total), lint, tsc y `qa.py --full --since d0ae752` en verde. Demostración integrada con backend y `next dev` locales: 0 lecturas periódicas de jobs (antes, 80 en 60 s con 4 activos). Reporte: `specs/reports/S5.1-dashboard-canal-estados.md`.

**Sin terminar.** Push, PR, revisión del segundo integrante y evidencia en Trello. S5.1 queda `in_progress` hasta abrir el PR.

**Lo que hay que saber.** La librería, por defecto, reintenta cada segundo para siempre (solo para si `onerror` lanza) y corta y reabre la conexión en cada `visibilitychange` (salvo `openWhenHidden`); el adaptador anula ambas cosas. Los heartbeats `: ping` le llegan a `onmessage` como mensajes vacíos. Si se pasa `Accept` con mayúscula la librería añade otro `accept`: usar minúsculas. El servidor corta el stream a los 600 s sin evento terminal: hoy eso se ve como «Se perdió la conexión» hasta que el usuario reconecta (S5.3 debe tratarlo como reconexión normal). La señal de cambio de sesión/organización que ya existía es `AUTH_ME_CHANGED_EVENT` de `hooks/useAuthMe.ts`; el proveedor la escucha. `sessionStorage` solo se escribe tras la restauración inicial: escribirlo antes (o dentro de los updaters de `setJobs`) borra los IDs por restaurar con StrictMode. Para probar en local sin gastar en PDL/DeepSeek/Gemini (el `.env` tiene claves reales), insertar jobs en `running` —el worker solo toma `queued`— y cambiarles el estado por SQL: el stream lo publica en ≤ 10 s por su respaldo de base. En `dossier_local` quedaron el usuario `qa-s51-9807cc0e@example.com` y tres jobs «Demo S5.1 · …». `email-validator` rechaza dominios `.test`; usar `example.com`.

**Siguiente paso concreto.** Push de `feat/S5.1-dashboard-canal-estados`, abrir el PR contra `main`, pasar S5.1 a `review` con el enlace y adjuntar el reporte a la tarjeta https://trello.com/c/4wewW4BW. Luego S5.3 (reconexión con retroceso) y S5.2 (notificaciones), que ya están desbloqueadas.

**Rama.** `feat/S5.1-dashboard-canal-estados` · **Estado.** S4.8 `done`; S5.1 `in_progress`

---

### 2026-10-13 · Ampliación de planificación S5.1/S5.4 a Personas · DG (Codex)

**Hecho.** Actualizados los cuatro documentos existentes: specs y planes/prompts de S5.1/S5.4. S5.1 exige estado general por SSE para Calendario y Personas en PDL/gemini_web (CA13–CA15 nuevos). S5.4 incluye detalle y parciales de ambos módulos, con etapas personales propias, scopes por asistente/ejecución, procedencia real, BE8–BE13 y CA14–CA24 nuevos. Se amplían dependencias backend, archivos, estados de UI, matriz de pruebas y los tres prompts. La unidad de esta sesión es exclusivamente esta ampliación documental; la implementación mantiene una tarea por sesión/PR. Esta entrada sustituye la restricción anterior de S5.4 a calendario.

**Sin terminar.** Implementación, adopción/revisión del contrato y registro/asignación con FO de la dependencia backend ampliada, pruebas funcionales, PR y evidencia Trello. No se reclaman tareas ni cambian estados: S5.1/S5.4 siguen pending; S4.8/S4.9, review. Corporativo manual sigue para después; no se confunde con person_manual remoto. S5.2 y S5.3 mantienen notificaciones y reconexión automática respectivamente.

**Lo que hay que saber.** Inspección en `dario@d0ae752`: PDL hace enrich por estrategias, search condicional, normalización y síntesis JSON con respaldo Markdown solo ante fallo estructurado. La rama contextual corre sin perfiles, en gemini_web o con ALWAYS; si hay perfiles puede ejecutarse antes de síntesis y no usarse en el informe. «Web pública» llama a DeepSeek **sin búsqueda web en vivo** (`person_gemini_web_research.py`); el flag gemini_google_search_used no acredita navegación. Personas hoy solo publica estado general y resultado final. Puede haber perfiles PDL útiles con job failed por falta/fallo de informe; conservar su proyección parcial sin declarar éxito. Caché puede devolver profiles=[] con profiles_count>0. Calendario comparte run_person_research, pero sus wrappers de caché/guardado son distintos y la modalidad viene de PERSON_RESEARCH_PROVIDER. La página Personas limpia activeJobId al terminal y carece de panel de parciales; el plan requiere selección independiente para conservar/restaurar contenido. La cancelación del worker personal se comprueba después del wrapper que puede guardar: no prometer rollback de efectos confirmados.

**Siguiente paso concreto.** Usar el prompt actualizado de S5.1 tras habilitar dependencias. Registrar y acordar con FO el seguimiento backend que cubra Calendario, Personas/PDL y Personas/gemini_web; no basta instrumentar el grafo corporativo. Después, implementar S5.4 con fixtures por modalidad y pruebas de ambos módulos. Los documentos incluyen una sección explícita de cambios respecto al alcance anterior.

**Validación de esta entrega.** `python3 scripts/qa.py` en verde para documentación, `git diff --check` limpio; comprobados enlaces, bloques Markdown, JSON de ejemplos y harness, numeración continua de 15 CA en S5.1, 24 CA en S5.4 y 13 BE. `git diff HEAD -- backend frontend` sin cambios. Estados, responsables, dependencias y evidencias de implementación preservados; solo se ampliaron notas del harness. No se ejecutaron suites funcionales al no cambiar código.

**Rama.** `dario` · **Estado.** ampliación de planificación preparada; sin cambios de código ni tareas terminadas.

---

### 2026-10-13 · Planificación S5.1/S5.4 inicial · DG (Codex, solo documentación)

**Alcance histórico.** La ampliación posterior de esta misma fecha agrega Personas y sustituye la restricción a calendario descrita en esta entrada; se conserva como registro de la decisión inicial.

**Hecho.** Preparadas dos especificaciones y dos planes con prompts ejecutables: `specs/proposals/S5.1-dashboard-canal-estados.md`, `specs/proposals/S5.4-resultados-parciales-agentes.md` y sus planes homónimos en `docs/exec-plans/active/`. La única unidad de esta sesión fue planificar la continuidad; la ejecución se separa en S5.1, seguimiento backend y S5.4, una tarea/sesión/PR cada una. Darío confirmó que S5.4 debe incluir avance real por agente y que la primera entrega cubre calendario; la migración del corporativo manual se deja para después.

**Sin terminar.** Implementación de S5.1/S5.4, registro y asignación con FO del seguimiento backend, revisión de las specs y dependencias, pruebas funcionales, PR y evidencia Trello. S5.1/S5.4 permanecen `pending`; no se reclamaron ni se modificaron los estados de S4.8/S4.9. El detalle remoto de Trello no fue accesible por la herramienta web; los criterios son propuestas derivadas del código, harness y solicitud, no una transcripción de las tarjetas.

**Lo que hay que saber.** Base inspeccionada `dario@d0ae752`. El SSE real está en `/dossier-generation-jobs/{job_id}/stream`, no en las rutas propuestas en el ADR histórico. `job_failed` incluye cancelación; el payload manda. El `agent_progress` legado solo publica fallos corporativos después de generar y llama `dossier_id` al ID del job. Falta instrumentar inicio/éxito/omisión, publicar parciales y conservar un snapshot recuperable. Los IDs SSE se reinician y el buffer se olvida al terminar: no sirven como versión persistente. `corporate_manual` usa UUID local y petición síncrona. La UI actual tiene siete idiomas y ya existen CI, análisis backend y migración Alembic de la cola; no rehacerlos por seguir advertencias antiguas del índice. S5.2 y S5.3 siguen separadas; estas dos tareas no cierran por sí solas B4.

**Siguiente paso concreto.** Revisar el plan S5.1, confirmar dependencias y base de integración según `handoff.md`, y usar su prompt en una sesión de implementación. Registrar con FO la dependencia de progreso del calendario y adoptar su contrato antes de ejecutar el prompt backend. Después, ejecutar S5.4 sobre ambas entregas revisadas. S5.3 es necesaria antes de declarar lista la resiliencia de producción.

**Validación de esta entrega.** `python3 scripts/qa.py` en verde para cambios exclusivamente documentales, `git diff --check` sin errores, enlaces locales y bloques Markdown comprobados, JSON válido. Se verificó que solo cambiaron las notas de S5.1/S5.4 y la fecha del harness: estados, responsables, dependencias y evidencias de implementación se conservaron. No se ejecutaron suites funcionales, porque no cambió código.

**Rama.** `dario` · **Estado.** planificación preparada; tareas de implementación sin iniciar. Solo documentación y notas del harness; sin cambios de código de aplicación.

---

### 2026-10-05 · UX-AUTH-01 · FO (agente, inicio de sesión con Google)

**Hecho.** El botón Google del login inicia sesión de verdad: `GET /auth/google/login` → Google → `GET /auth/google/callback` → `/auth/google#token=…` en el front, que guarda el JWT y entra al dashboard. Correo sin cuenta: se crea usuario sin contraseña con espacio personal y créditos de alta. Correo con cuenta: se vincula en `oauth_accounts`. El botón Microsoft queda deshabilitado («Próximamente»). Contrato en `specs/proposals/UX-AUTH-01-login-google.md`. Pruebas: 5 unitarias, 9 de seguridad, 4 de integración con Postgres; 6 de Vitest. Suite: 588 passed con Postgres; `qa.py --full` en verde (ruff solo avisa por errores previos en `tests/`).

**Sin terminar.** Probarlo en producción con una cuenta Google de prueba tras añadir la URI de redirección.

**Lo que hay que saber.**
- Hay que añadir `https://<dominio>/api/auth/google/callback` a las URIs autorizadas del **mismo** cliente OAuth del calendario. No hace falta variable nueva: la URI se calcula con `request.url_for`, que respeta `--root-path /api` y `X-Forwarded-Proto`. `GOOGLE_LOGIN_REDIRECT_URI` la fija si no coincide.
- `oauth_accounts` existía en la migración base pero no en el ORM; se añadió el modelo con solo las columnas que se usan (no hay cambio de esquema).
- El `state` es un JWT con `purpose=google_login` + `nonce` duplicado en una cookie HttpOnly. El `state` del calendario (`purpose=google_oauth`) está firmado con la misma clave y se rechaza a propósito (hay prueba).
- Vincular una cuenta con correo no verificado anula su contraseña (pre-hijacking: alguien pudo registrar un correo ajeno). Los JWT ya emitidos siguen vigentes hasta caducar; escrito en la spec.
- Los usuarios creados por Google no tienen contraseña: `/auth/login` los rechaza con el mensaje genérico; pueden usar «Olvidé mi contraseña».

**Siguiente paso concreto.** Segundo integrante: revisar el PR y marcar `done`.

**Rama.** `FO` · **Estado.** review

---

### 2026-10-04 · DOC-2026-10-04-01 · DG (Codex, resumen documental)

**Hecho.** Preparado y corregido `docs/informes/Resumen_avances_ultimos_20_commits_2026-10-04.docx`: cuatro páginas en lenguaje simple, exclusivamente sobre Felipe Orellana y Felipe Docmac. El usuario precisó que no quería sus propios cambios; la selección final es los últimos 20 commits de los compañeros en el historial local (8 de Xamppy/FO y 12 de Felipe Docmac/FD, del 23 al 26 de septiembre de 2026). Se eliminaron del informe los avances de Darío, incluidos calendario visual, indicadores y selector de países. Incluye aportes por compañero, beneficios, límites, evidencia histórica y documentación enlazada.

**Sin terminar.** Revisión documental por otro integrante e integración del artefacto; no se abrió PR ni tarjeta de Trello. No se modifican estados de las tareas de implementación analizadas.

**Lo que hay que saber.** Las pruebas citadas son resultados históricos de los autores, no nuevas ejecuciones. Se preservaron los cambios locales previos en el harness y no se cambió código de aplicación. Se renderizó el Word y se revisaron sus cuatro páginas. La tabla coincide con los 20 commits filtrados por autores; todos los commits enlazados pertenecen a FO/FD y los documentos enlazados existen en la versión referenciada. No se acredita despliegue ni aprobación remota.

**Siguiente paso concreto.** Leer y compartir el documento para revisar los pendientes señalados con los compañeros.

**Rama.** `codex/UX-KPI-01-indicadores-resumen` · **Estado.** in_progress (documento listo para revisión, sin PR)

---

### 2026-10-04 · UX-KPI-01 · DG (agente, enmienda «Créditos para preparar»)

**Hecho.** A pedido del usuario, la tercera tarjeta de Resumen pasó de «Reuniones preparadas a tiempo» a «Créditos para preparar» (créditos estimados para generar lo que falta en las reuniones de los próximos 7 días, con aviso si supera el saldo y «Sin costo» explicado en Enterprise o con el cobro desactivado). Spec, plan, ADR 0008 y reporte actualizados primero; pruebas en rojo antes del código. Backend 388 verdes con Postgres real; frontend 199 verdes (falla solo `TimezoneSelect.test.tsx`, preexistente). Verificado visualmente con datos ficticios, tema oscuro y claro, español e inglés.

**Sin terminar.** Revisión del segundo integrante, PR y evidencia Trello. Sin validar con Google/Microsoft reales.

**Lo que hay que saber.**
- **El aviso de cambio de esquema de la entrada del 2026-10-03 queda anulado**: se retiró la evidencia histórica (tablas `dossier_generation_facts` y `prep_evidence_meta`, migración `c5a9e3b7d1f2`, relleno, registro en la generación, enlace manual con el evento interno, purga). UX-KPI-01 ya no toca `models.py`, `schema_patches.py`, `Migracion.md` ni Alembic. Si alguien aplicó la migración en una base local, `alembic downgrade b7e2d4f1a9c3` antes de cambiar de rama la deshace; la cabeza vuelve a ser S4.5.
- La versión retirada sigue en el historial de la rama (`0871e80`, `99c328c`) por si un día se quiere medir puntualidad.
- Una API arrancada antes de esta rama responde 404 en `/dashboard/summary` y las tarjetas muestran «No se pudieron cargar los indicadores»: hay que reiniciarla (`main.py` no usa `--reload`).
- `exceeds_balance` se calcula con el saldo de cada petición, fuera de la caché; el resto del resumen sí se cachea 60 s.
- `StatCard` solo colorea la línea `trend`: las advertencias van ahí, no en `details`.

**Siguiente paso concreto.** Segundo integrante: revisar, `TEST_DATABASE_URL=... python scripts/qa.py --full --since d90a78e`, abrir PR y adjuntar evidencia.

**Rama.** `codex/UX-KPI-01-indicadores-resumen` · **Estado.** in_progress (listo para `review` al abrir el PR)

---

### 2026-10-03 · UX-KPI-01 · DG (agente, implementación terminada, pendiente de revisión)

**Hecho.** Las cuatro tarjetas de Resumen usan datos reales. Backend: lectura por rango con metadatos (iCalUID, correos, rechazo), lógica pura de elegibilidad/preparación/puntualidad, tablas `dossier_generation_facts` y `prep_evidence_meta` con migración `c5a9e3b7d1f2` y relleno, registro de evidencia al persistir (manual/automático, corrida idempotente), marca de borrado, purga, `GET /dashboard/summary` con caché e invalidación. Frontend: cliente tipado, `useDashboardSummary`, `OverviewKpiCards`, `StatCard` ampliado, siete idiomas. 155 pruebas de backend y 47 de frontend nuevas; backend 434 verdes con Postgres real, mypy limpio. Verificado visualmente con datos ficticios y un servidor real. Reporte por CA1–CA14: `specs/reports/UX-KPI-01-indicadores-resumen.md`; decisiones: `docs/architecture/decisions/0008-evidencia-de-preparacion-de-reuniones.md`.

**Sin terminar.** Revisión del segundo integrante, PR y evidencia en Trello (no se marca `done`). Sin validar contra Google/Microsoft reales ni contra la base de despliegue.

**Lo que hay que saber.**
- **`dossier_generation_jobs` no existe ni en `Migracion.md` ni en Alembic**: solo como modelo ORM, y lo crea `create_all` en desarrollo. Con `DATABASE_AUTO_CREATE_TABLES=0` y solo Alembic, los jobs fallan. Las pruebas de registro la crean a mano. No se corrigió aquí.
- Las pruebas de Postgres se **omiten sin `TEST_DATABASE_URL`** (una base cuyo nombre contenga «test»): 71 de las nuevas. No hay CI que la levante.
- Si ya hay un `next dev` en `frontend/`, un segundo falla en silencio (cerrojo de Next 16): para verificar contra otra API se copió `frontend/` a un directorio temporal con `node_modules` enlazado.
- El `.env` real del backend fija `CORS_ORIGINS`; un servidor de pruebas que lo cargue necesita `CORS_ORIGINS` explícito y `DATABASE_URL` propio (`load_dotenv` no pisa lo ya definido).
- El ORM aplica el valor por defecto (30) a `User(dossier_retention_days=None)`; para «sin retención» hay que escribir NULL con SQL.
- `Migracion.md` §17 documenta las tablas; `docs/sql/schema_project_dossier.sql` es una copia antigua y no se actualizó.
- El shell de `/dashboard` no es responsive (barra lateral fija). No se tocó.
- Alembic pasó a tener cabeza `c5a9e3b7d1f2`; `test_dossier_entities_schema.py` se adaptó a «cadena lineal, una cabeza».
- Una carpeta residual `src/dossier/gemini/` (solo `__pycache__` ignorado) hacía fallar `test_gemini_dir_no_existe`; se eliminó.

**Siguiente paso concreto.** Segundo integrante: revisar, correr `TEST_DATABASE_URL=... python scripts/qa.py --full`, abrir el PR y adjuntar la evidencia. Si se despliega, ejecutar `alembic upgrade head` y revisar «Historial parcial» durante 30 días.

**Rama.** `codex/UX-KPI-01-indicadores-resumen` · **Estado.** in_progress (listo para `review` al abrir el PR)

---

### 2026-10-03 · UX-KPI-01 · DG (agente, implementación) · AVISO DE CAMBIO DE ESQUEMA

**Hecho.** Tarea reclamada (`claimed`) y rama `codex/UX-KPI-01-indicadores-resumen` creada desde `codex/UX-CAL-01-calendario-visual` (hereda los helpers de lectura por rango de UX-CAL-02, que aún no están en `main`). Implementación en curso con TDD.

**Cambio de DB previsto (aviso previo, handoff §4).** Dos tablas nuevas, ninguna columna existente cambia:
`dossier_generation_facts` (un hecho por resultado exitoso: usuario, org, proveedor, evento externo, rol `corporate`/`person:N`, origen manual/automático, finalización real, inicio de la reunión, conjunto esperado, `dossier_deleted_at`; sin cuerpos, nombres ni correos) y `prep_evidence_meta` (una fila: desde cuándo se registra). Migración Alembic `c5a9e3b7d1f2` (encima de `b7e2d4f1a9c3`) con DDL en `schema_patches.PREP_EVIDENCE_PATCHES` (el mismo patrón de S4.5: `_PATCHES` no se toca porque la línea base lo importa en vivo) y relleno desde dossiers vigentes. Documentado en `db/Migracion.md` §17. Nada se aplica sobre bases reales.

**Sin terminar.** Todo lo demás de la tarea.

**Lo que hay que saber.** Antes de cambiar nada, línea base medida: backend 268 pasan y 1 falla (`test_gemini_dir_no_existe`: queda una carpeta `src/dossier/gemini/` con solo `__pycache__` ignorado por git; es un residuo local, no un defecto del código); frontend 149 pasan y 1 falla (`timezones.test.ts`, depende del ICU de Node local); eslint limpio (0 errores: la advertencia de «21 errores» ya no vale).

**Siguiente paso concreto.** Pruebas en rojo de la lógica pura (elegibilidad, conjunto esperado, preparación, a tiempo), luego evidencia y migración, endpoint, tarjetas.

**Rama.** `codex/UX-KPI-01-indicadores-resumen` · **Estado.** in_progress

---

### 2026-10-02 · UX-KPI-01 · DG (agente, planificación)

**Hecho.** Preparados `specs/proposals/UX-KPI-01-indicadores-resumen.md` y `docs/exec-plans/active/UX-KPI-01-indicadores-resumen.md`. El usuario amplió el plan visual para que las cuatro tarjetas tengan datos reales: reuniones por preparar, cobertura próxima, preparación manual a tiempo y créditos. Registrada la tarea adicional en feature_list, conservando los cambios previos del harness.

**Sin terminar.** Implementación, migraciones, pruebas runtime, PR, revisión de segundo integrante y evidencia Trello. Esta pasada entrega planificación; no cambia código de aplicación ni consulta calendarios reales.

**Lo que hay que saber.** Resumen calcula sobre 80 dossiers como máximo y agrupa carpetas. Los clientes de calendario actuales no completan páginas y la automatización sincroniza solo tres días. El job manual pasa `trigger_source=manual` pero no `calendar_event_id` al persistir; el JSON conserva proveedor/id externo para recuperación verificable. Una retención de 7/14 días impide reconstruir 30 días completos desde dossiers vigentes: el plan requiere evidencia estadística mínima y un período fiable explícito para históricos ya purgados. La generación a tiempo exige finalización anterior al inicio, no `updated_at`. UX-CAL-01 también necesita lectura por rango: compartir helpers, sin implementar su calendario visual dentro de esta tarea.

**Siguiente paso concreto.** Reclamar implementación conforme al handoff y la consolidación de Sprint 1; fijar la migración mínima a partir de la spec y comenzar con pruebas en rojo de rango/paginación, identidad y completitud. El alcance de interfaz sigue limitado a las cuatro tarjetas informativas de Resumen.

**Estado.** borrador documentado; implementación pendiente.

---

### 2026-10-02 · UX-CAL-02 · DG (agente, implementación)

**Hecho.** Calendario visual en `/dashboard/automation` (FullCalendar 7.1.0) con lectura por intervalo en el backend. Backend: `desde`/`hasta` en los tres GET de eventos, paginación de Google y Graph con tope de 10 páginas, 20 s y aviso `completo:false`, día completo de Outlook como fecha civil, `nextLink` validado. Frontend: Día/Semana/Mes, filtros con etiqueta, detalle accesible, caché por sesión, respuestas tardías descartadas, jobs por proveedor, reglas en bloque plegable. 99 pruebas nuevas de backend y 129 de frontend. Reporte con evidencia por CA1–CA11: `specs/reports/UX-CAL-02-calendario-visual.md`.

**Sin terminar.** Revisión de un segundo integrante y tarjeta de Trello. Validar con Outlook real un día completo en zona no UTC (H3), generación real desde el panel y lector de pantalla.

**Lo que hay que saber.**
- FullCalendar 7 no comparte API con la 6: `daygrid`/`timegrid` 6.x siguen siendo `latest` en npm; en la 7 las vistas salen de subrutas de `@fullcalendar/react` y el evento usa `className` (no `classNames`). Eso lo detectó la revisión visual, no las pruebas de jsdom.
- **El shell del dashboard no es responsive** (`Sidebar` fija `w-64` y `main ml-64`): a 375 px cualquier página queda recortada. El calendario elige Día y funciona, pero el uso móvil real depende de arreglar el shell (tarea aparte).
- `backend/.venv` no traía `pytest` ni `alembic`; hay que instalar `requirements-dev.txt`. Los puertos 8000 y 3000 pueden estar ocupados por otros procesos.
- Dos fallos preexistentes ajenos: `test_gemini_dir_no_existe` (backend) y `TimezoneSelect` (frontend, "GMT" vs "GMT+0").
- Las pruebas de seguridad y estrés del backend se escribieron con el código ya hecho; se validaron por mutación.
- La vista inicial (Semana/Día) se decide por el **ancho del calendario** (≥ 640 px → Semana), no del viewport: a 768 px con el menú lateral solo quedan ~414 px y la semana no se lee. `ruff` y `mypy` quedaron limpios sobre los archivos nuevos del backend; 11 avisos de `ruff` en pruebas ajenas son preexistentes.
- `next.py --check` ya avisaba que DG tenía dos tareas activas; durante UX-CAL-02 fueron tres por instrucción expresa del usuario; en `review` vuelven a las dos previas.

**Siguiente paso concreto.** Revisar el PR; validar H3 con una cuenta de Outlook de prueba; decidir la tarea de shell responsive.

**Rama.** `codex/UX-CAL-01-calendario-visual` · **Estado.** review

---

### 2026-10-02 · UX-CAL-01 · DG (agente, evaluación y planificación)

**Hecho.** Revisado el módulo de calendario de punta a punta y comparadas FullCalendar, Schedule-X y React Big Calendar con documentación oficial. Propuesta: FullCalendar Standard, semana/mes/día y detalle con generación de dossier. Creada ADR 0007 propuesta, especificación `specs/proposals/UX-CAL-01-calendario-visual.md` y plan `docs/exec-plans/active/UX-CAL-01-calendario-visual.md`. Solo documentación; se conservan los cambios previos del harness.

**Sin terminar.** Implementación no iniciada; sin instalación de dependencias, validación runtime, PR ni tarjeta Trello. La entrada nueva queda pendiente de revisión/priorización; no acredita una función terminada.

**Lo que hay que saber.** `AutomationCalendarPreview` solicita 14 eventos por proveedor; el backend limita `top` a 50 y no recorre páginas. Una cuadrícula sin lectura por rango mostraría meses incompletos. Graph ya tiene helper de rango. Su normalizador fuerza UTC, por lo que día completo necesita revisión específica. Los listados no aplican los filtros de reuniones de trabajo de la automatización. El frontend tiene siete locales y Next 16.3.6, aunque documentación histórica mencione cinco y 16.2.6. Jobs buscan id sin proveedor; planificar aislamiento de esa asociación.

**Siguiente paso concreto.** Revisar alcance y prioridad, validar la versión de FullCalendar con Next/React y asignar implementación conforme al protocolo de handoff y la consolidación de Sprint 1. Estimación inicial 5–7 días de desarrollo, sin fecha comprometida.

**Rama.** `dario` (documentación local) · **Estado.** borrador, implementación pendiente

---

### 2026-10-01 · S0.11 · DG (agente, resumen documental)

**Hecho.** Creado `docs/architecture/resumen-conexion-frontend-backend.md` a petición del usuario para compartir con el equipo y los encargados: conexión HTTP/JSON actual, polling, SSE existente y evaluación de WebSockets. Registrada la referencia en `feature_list.json`, sin cambiar estados de tareas.

**Sin terminar.** Integración SSE en frontend y validación del despliegue, fuera del alcance de este resumen.

**Lo que hay que saber.** El canal SSE ya existe, aunque parte de la documentación histórica afirma lo contrario. Sigue sondeando PostgreSQL cada segundo por conexión y no publica progreso por agente. El resumen mantiene la recomendación del ADR 0006, sin adoptar una nueva decisión técnica. Solo documentación; no se ejecutaron pruebas de aplicación para este cambio.

**Siguiente paso concreto.** Compartir el resumen y acordar la prioridad de estabilizar e integrar SSE, conforme a S4.8 y S5.1–S5.4.

---

### 2026-09-26 · BUG-2026-09-26-01 · DG (agente)

**Hecho.** En `person-research`, el campo de texto País / región se reemplazó por un selector accesible con los 249 países y territorios ISO 3166-1 alpha-2, con nombres localizados para los siete idiomas de la interfaz. Los nombres de país se convierten al nombre inglés antes de construir `country` en el payload; los prefills de dossiers convierten nombres habituales y localizados a su código ISO.

**Sin terminar.** PR, revisión por un segundo integrante y evidencia en Trello. La suite backend no se pudo ejecutar en este entorno: el `.venv` no tiene `pytest` y no se pudo ejecutar la validación runtime. El contrato se comprobó en el esquema fuente y no se modificó código backend. ESLint de los archivos nuevos pasa; la página ya reporta dos errores de `react-hooks/set-state-in-effect` en efectos que no se modificaron. Build de Next no verificado porque hay otro proceso de Next activo en el workspace.

**Lo que hay que saber.** `PersonResearchRequest.country` es opcional, texto de hasta 120 caracteres; PDL lo consume como texto en `location_country`. El selector envía nombres en inglés como `United Kingdom` para seguir el formato de la entrada previa. El locale `en-gb` usa la traducción inglesa compartida mediante el fallback existente.

**Siguiente paso concreto.** Revisar el diff, abrir PR, pedir revisión y adjuntar evidencia en Trello.

**Rama.** `dario` · **Estado.** in_progress

---

---

### 2026-09-24 · BUG-2026-09-24-01 · DG (agente)

**Hecho.** Corregida la hidratación de `TimezoneSelect` en `/register` y en ajustes. El HTML inicial usa etiquetas estables; después de hidratar, muestra los offsets y la zona detectada por el navegador. Dos pruebas reproducen la divergencia `GMT`/`GMT+0` y la diferencia de zona del sistema; la primera falló antes del cambio y ambas pasan ahora. `npx tsc --noEmit` y ESLint de los dos archivos tocados pasan.

**Sin terminar.** PR, revisión por un segundo integrante y evidencia en Trello. `python3 scripts/qa.py` falla por los 21 errores ESLint preexistentes en otros archivos; la suite Vitest pasa.

**Lo que hay que saber.** El formato `Intl.DateTimeFormat(..., { timeZoneName: "shortOffset" })` varía entre entornos, y `getBrowserTimezone()` depende del dispositivo. No calcular estos textos en el primer render si el componente participa en SSR. El cambio previo del usuario en `frontend/src/app/register/page.tsx` (eliminación de `mode_caption`) se conservó sin modificar.

**Siguiente paso concreto.** Revisar el diff, resolver el bloqueo de ESLint previsto en S1.3 y abrir PR con revisión y evidencia en Trello.

**Rama.** `dario` · **Estado.** in_progress

---

### 2026-10-05 · BUG-2026-10-05-01 · FO (agente)

**Hecho.** `dossier_generation_jobs` entra al esquema versionado. El DDL idempotente está en
`schema_patches.JOB_QUEUE_PATCHES` (copiado del que genera el ORM); la app lo aplica al
arrancar y la migración `c4d8a2f6b1e9` lo reutiliza (patrón de S4.5). Sobre las bases reales,
que ya tienen la tabla porque la creó `create_all`, no hace nada. Suite: 558 passed con
Postgres.

**Lo que hay que saber.**
- **Cada tarea de esquema agrega su propia tupla en `schema_patches.py` y su migración**,
  que la reutiliza. No se agregan sentencias a las tuplas anteriores: sus migraciones las leen
  en vivo y dejarían de ser fijas. Hay una prueba que vigila esto.
- **La prueba de S4.5 que exigía que su migración fuera la cabeza se reescribió**: ahora exige
  una cadena lineal. Cada migración nueva debe probar lo mismo, sin fijar la cabeza.
- **`local-setup.md` ya estaba desactualizado**: decía 19 tablas y Alembic creaba 21. Ahora
  dice 22, con el desglose para que el número no vuelva a desfasarse sin que se note.
- `downgrade` de `c4d8a2f6b1e9` borra la tabla con sus trabajos.

**Rama.** `FO` · **Estado.** review

---

### 2026-10-05 · S2.2 y seguimiento de S4.8 (SSE) · FO (agente)

**Hecho.**
- **S2.2.** El grafo corporativo corre en paralelo cuatro agentes: UK, USA, Europa (FR/DE) y
  prensa. Hay un alcance nuevo, `eu_only`, y `agents_skipped` (CA1 y CA3 de S0.12). Europa y
  prensa reciben `empresa_objetivo`: la API la toma de la resolución o de la consulta, y el
  calendario de la empresa del evento. Verificado contra el registro francés, GDELT y NewsAPI
  reales con «Danone».
- **Seguridad (prompt injection).** Una revisión automática del commit 3c328bf detectó que
  los textos de prensa y registros entraban crudos al prompt. Ahora se pasan a una línea, sin
  marcas de bloque y acotados, y el sistema los declara dato no confiable (26cbb5c).
- **SSE, solo backend.** S5.1, el frontend, queda para DG por decisión del usuario. El
  worker publica cada cambio de estado en el bus y el stream lo espera; la base queda como
  respaldo cada 10 s (4ee1198). Se corrigieron tres defectos de S4.8: retención de conexiones
  del pool, CA1 para clientes nuevos y `Last-Event-ID` tras reinicio.

Suite: 549 passed con Postgres; `qa.py --full` en verde.

**Sin terminar.** S5.1 (DG): conectar `DossierJobsProvider` al stream. El backend ya entrega
el estado al conectar y en tiempo real.

**Lo que hay que saber.**
- **`dossier_generation_jobs` no existe en el esquema de Alembic** (ni en Migracion.md ni en
  los parches): solo la crea el ORM con `create_all` al arrancar. Una base creada con
  `alembic upgrade head` y `DATABASE_AUTO_CREATE_TABLES=0` (lo que recomienda
  `docs/dev/local-setup.md`) **no tiene la cola de trabajos**, así que la generación asíncrona
  falla. Es la única tabla del ORM en esa situación. No se corrigió aquí: necesita su propia
  migración y es el frente de S1.1 (FD).
- **La búsqueda francesa es difusa**: con «Danone» devolvía empresarios individuales homónimos
  («OLIVIA DANON»). El nodo europeo filtra por palabras del nombre. Un filtro con más
  señales es S3.3.
- **OffeneRegister.de (Alemania) devolvía 502** durante la verificación; el nodo lo tolera y
  lo indica con «Sin respuesta de: DE».
- **El bus SSE sigue siendo de un solo proceso.** Si el servicio escala a varios procesos, el
  tiempo real entre procesos baja a la latencia del respaldo (10 s), hasta que haya Redis
  pub/sub.
- **Los conectores de claude.ai, entre ellos Trello, están desactivados en las sesiones de
  Claude Code** porque hay un `ANTHROPIC_API_KEY` u otra credencial definida, que tiene
  prioridad sobre el login de claude.ai. Por eso no se pudo actualizar el tablero.

**Siguiente paso concreto.** Revisión de S2.2 y del seguimiento de S4.8. Después: la
migración de `dossier_generation_jobs` (FD) y S5.1 (DG).

**Rama.** `FO` · **Estado.** review

---

### 2026-09-28 · S2.1, S2.3, S3.2, S4.4, S4.6, S4.7, S4.9 · FO (agentes Sonnet en paralelo)

**Hecho.** Siete tareas, cada una ejecutada por un subagente en un worktree aislado e
integrada en `FO` con un commit por tarea:

| Tarea | Qué quedó | Commit |
|---|---|---|
| S4.6 | `dossier_entities_writer.py`: el pipeline guarda las `risk_alerts` en `dossier_alerts` y los `conversation_starters` en `dossier_ice_breakers`, en la misma transacción que el dossier; al regenerar, reemplaza las filas | `2f03b34` |
| S3.2 | `news/agent.py::collect_press_mentions`: GDELT y NewsAPI en paralelo, tolera la caída de uno, deduplica por URL normalizada y por titular+medio, devuelve `PressMention` | `a69aea5`, `d267acb` |
| S2.3 | `companies_house/converters.py` y `sec_edgar/converters.py`: salida actual → `RegistroCorporativo` + `CorporateRecordCitation` (aditivo) | `432d706` |
| S2.1 | `eu_registry/agent.py::run_eu_registry_agent`: Francia y Alemania en paralelo, deduplica y reporta errores por país | `f87e48b` |
| S4.4 | `parse_dossier_payload` nunca falla (payload válido → estructurado; histórico o corrupto → Markdown); `GET /dossiers/{id}` agrega `content_kind` y `executive_payload` | `a48942b` |
| S4.7 | `source_provenance.py`: las citas del payload y del Markdown usan la fuente y la hora reales de la consulta a PDL | `70c0496` |
| S4.9 | Grafo corporativo con `agents_failed`/`agents_succeeded` (reducer); se persisten en `dossiers.agents_failed` y se emiten como eventos SSE (S4.8) | `41b762e` |

Suite integrada: 298 passed con Postgres; mypy 0; `qa.py --full` en verde; ruff 25
(uno preexistente corregido de paso).

**Sin terminar.**
- **Nada nuevo está conectado todavía al grafo ni al pipeline**: el agente de noticias
  (S3.2), el europeo (S2.1) y los conversores UK/US (S2.3) son funciones listas para usar.
  Conectarlos es S2.2 (europeo y conversores en el grafo) y, para noticias, un nodo nuevo
  según S0.12. Hasta entonces, `press_mentions` sigue saliendo vacío.
- El frontend no usa aún `content_kind` ni `executive_payload` (S4.4).

**Lo que hay que saber.**
- **Los worktrees de subagentes se crean desde `main` del repo principal, no desde la rama
  actual.** Los 7 partieron de `203e61e`, 27 commits detrás de `FO`, y hubo que rebasarlos.
  Al lanzar agentes con worktree, indícales primero `git merge-base --is-ancestor FO HEAD` o
  crea tú los worktrees desde `FO`.
- **S4.7 descarta afirmaciones que citan fuentes no consultadas** (por ejemplo, una alerta que
  cita prensa cuando no se consultó prensa), en vez de "arreglarles" la cita. Conserva la URL
  del modelo si el tipo de fuente coincide: una URL inventada con tipo `pdl` sobreviviría.
  Endurecerlo queda pendiente.
- **`normalize_person_report_text` reemplaza "People Data Labs" por "registros
  profesionales"** en el Markdown (no en el JSON). Tenlo en cuenta al escribir aserciones.
- **S4.6: `dossier_ice_breakers` no tiene modelo ORM** (se escribe con SQL directo) y solo
  guarda `suggested_opener`; `topic` y `rationale` siguen solo en `executive_payload`. Hace
  falta un `db.flush()` explícito antes del INSERT crudo. Una base creada solo con
  `create_all` no tendría la tabla, pero tampoco la extensión `uuid-ossp` que exigen los
  parches: toda base real sale de Migracion.md o de Alembic.
- **S2.1: el mapeo alemán es provisional** hasta verificar en vivo el esquema real de
  OffeneRegister.de. La prueba reservada «un proveedor lento respeta el tiempo límite»
  quedó cubriendo solo que un país lento no retrasa al otro; el límite de tiempo real
  corresponde a S2.4.
- **S2.3: SEC no entrega estado, forma jurídica, fecha de constitución ni domicilio**, y
  Companies House no trae directivos (falta el endpoint `/officers`). El modelo S1.9 alcanzó
  para todo.
- **S4.9: en el camino corporativo del calendario, el respaldo `agents_failed=["synthesize_llm"]`
  para Markdown con error ya era código muerto**, porque `_markdown_is_persistable` descarta
  antes todo `# Error`. Se dejó así para no mezclar limpieza con el cambio funcional.
- En `FO`, ruff exige `datetime.UTC` (regla UP017), no `timezone.utc`.

**Siguiente paso concreto.** Revisar S4.1 → S4.2 → S4.3 → las 7 de esta entrada (todas se
tomaron con su dependencia en `review`). Después, S2.2: conectar al grafo corporativo el
agente europeo, los conversores UK/US y el agente de noticias.

**Rama.** `FO` · **Estado.** review (las 7)

---

### 2026-09-26 · S4.3 (recomendación y confianza) · FO (agente)

**Hecho.** A pedido del usuario, el informe vuelve a traer las secciones 7 («Conclusión y
recomendación») y 8 («Nivel de confianza») del Markdown anterior. Se agregaron al contrato
(`FinalRecommendation` y `ConfidenceAssessment`) con la spec S0.9 ampliada (CA5 y CA6), y se
renderizan en los 6 idiomas. Suite: 180 passed con Postgres. Con DeepSeek real: 1 llamada
(19 s) y ambas secciones completas.

**Lo que hay que saber.**
- **Opcionales en el contrato, obligatorios al sintetizar.** Los payloads ya guardados siguen
  validando (CA5). La síntesis valida contra `_PayloadSintetizado`, una subclase con los dos
  campos obligatorios: si el modelo los omite, el reintento asistido los pide (CA6).
- **Cambia qué cuenta como respuesta válida del LLM.** Por eso se actualizaron, a propósito,
  los helpers `_payload_json` y `_respuesta_valida` de las pruebas de S4.2 y S4.3. Las pruebas
  de S4.1 no se tocaron y siguen en verde.
- **El modelo real escribió «Datos proporcionados» como fuente**, en vez de «People Data
  Labs». Exigir fuentes precisas corresponde a S4.7.
- Ojo al generar código con `\n` desde un heredoc de bash en esta máquina: aparece como salto
  de línea real y rompe las cadenas. Usa el editor.

**Rama.** `FO` · **Estado.** review

---

### 2026-09-26 · S4.3 · FO (agente)

**Hecho.** Los dossiers de persona (vía PDL) ahora se generan con **una sola llamada JSON**
(S4.2). El Markdown que ve el dashboard se renderiza por código desde ese JSON
(`services/executive_markdown.py`, títulos en los 6 idiomas). `dossier_data` suma
`executive_payload` (el contrato validado) y conserva `format: "markdown"`, `body` y
`billing`. El frontend no cambió. La caché de Redis y el camino del calendario conservan el
payload, porque todo pasa por `run_person_research`.

12 pruebas nuevas; la suite da 168 passed con Postgres y 158 sin él. De punta a punta, con
DeepSeek real, un perfil ficticio y `dossier_test`: 1 llamada (30 s), status `complete`,
`billing: charged` y el trigger descontó el crédito (10 → 9).

**Sin terminar.**
- El dashboard todavía no **aprovecha** el JSON: muestra el Markdown derivado. Una vista
  estructurada (tarjetas de alertas, línea de tiempo) sería trabajo de frontend nuevo.
- La búsqueda por IA (`gemini_web`) y el grafo corporativo siguen generando Markdown directo,
  sin payload.
- No verifiqué el dashboard en el navegador con un dossier nuevo: habría requerido una
  búsqueda PDL de una persona real o sembrar datos en la base de desarrollo.

**Lo que hay que saber.**
- **Se apartó de §3 del diseño (con acuerdo del usuario: lo más económico y simple).** No hay
  `format: "structured_json"` ni `legacy_markdown_body`; el payload va **al lado** del
  Markdown. Está documentado en `estrategia-migracion-modelo-datos.md` §3. Consecuencia para
  S4.4 (compatibilidad de lectura): un dossier nuevo **sigue siendo** `format == "markdown"`,
  así que `parse_dossier_payload` lo trata como histórico. Quien quiera el contrato debe leer
  `dossier_data["executive_payload"]` cuando exista.
- **Respaldo a Markdown solo ante JSON inválido** (`StructuredSynthesisError`), con un aviso en
  `warnings`. Si el proveedor está caído no hay respaldo: la segunda llamada fallaría igual y
  solo sumaría espera.
- **El informe se volvió más corto y estructurado** que el Markdown de 8 secciones anterior:
  ya no hay "nivel de confianza" ni recomendación final. Si el equipo extraña algo, el lugar
  para agregarlo es el contrato de S4.1 más el renderizado, no el prompt.
- El pipeline devuelve el dossier guardado en `result["saved_dossier"]`, no en `"saved"`.

**Siguiente paso concreto.** Revisar S4.1 → S4.2 → S4.3 en ese orden (se tomaron
encadenadas, con la anterior en `review`). Luego, en un navegador, generar un dossier de
prueba y confirmar cómo se ve el Markdown derivado.

**Rama.** `FO` · **Estado.** review

---

### 2026-09-26 · S4.2 · FO (agente)

**Hecho.** La síntesis puede emitir el contrato de S4.1 validado.
`llm/structured_synthesis.py:synthesize_executive_payload()` hace cuatro cosas:
- pide a DeepSeek modo `json_object` (nuevo parámetro `json_mode` en `chat_completion`);
- inyecta un **ejemplo de instancia** más el JSON Schema;
- valida con Pydantic;
- si no valida, hace un reintento asistido que le devuelve al modelo los errores concretos
  (acotados a 20 errores y 8.000 caracteres de eco).

Si aun así falla, lanza `StructuredSynthesisError`. Para persona está
`analyze_person_profile_bundle_structured()`. Hay 18 pruebas nuevas (unitarias, integración y
estrés) y la suite da 147 passed. Validado contra DeepSeek real con datos ficticios, en español
y en inglés: 1 llamada cada uno y payload válido.

**Sin terminar.** No está conectado al pipeline: `person_research_pipeline.py` sigue
persistiendo `{"format": "markdown"}`. Hacer ese cambio es S4.3. Tampoco cubre el grafo
corporativo (`graphs/corporate_dossier_graph.py`), que tiene su propia síntesis.

**Lo que hay que saber.**
- **Se tomó con S4.1 todavía en `review`**, por decisión del usuario (ruta crítica del MVP).
  `next.py --claim` la rechazaba; se marcó con `--set` y quedó anotado. Si la revisión de S4.1
  cambia el contrato, hay que ajustar el ejemplo de `executive_payload_example()`. Ese ejemplo
  se construye con los propios modelos, así que una prueba lo detecta.
- **Las pruebas con el doble del LLM no bastan aquí; hay que probar contra el proveedor.** El
  primer diseño reutilizaba los prompts del informe Markdown, más el esquema crudo. Pasaba las
  15 pruebas, pero con DeepSeek real devolvía el **JSON Schema copiado seguido del informe en
  Markdown**, incluso en modo `json_object`. Hubo dos correcciones, cada una con su prueba de
  regresión:
  1. Prompts propios, sin las instrucciones de secciones `##` (`person_structured_system_prompt`).
  2. Un ejemplo de instancia además del esquema, con la advertencia de no copiarlo.
- **El idioma tiene que ir también en el mensaje de usuario.** Con la directiva solo en el
  sistema, una corrida en inglés salió en español.
- **Una corrida en inglés tardó 143 s y no se repitió** (la siguiente tardó 14 s, con una sola
  llamada). No quedó claro si fue latencia de DeepSeek o los reintentos internos de
  `chat_completion`. Conviene medir esto en S4.3 con datos reales de volumen.
- **Una prueba de integración se reescribió a conciencia**, según la política §2, regla 1.
  Exigía reutilizar el prompt de sistema Markdown, y el proveedor real demostró que ese
  requisito estaba mal. Además, el doble del SDK de OpenAI ahora descarta los argumentos `omit`,
  igual que el SDK real. Así se envía `response_format` solo cuando se pide, sin romper mypy.
- **Una prueba sobre el proveedor real no puede quedar en la suite**, porque `sin_red` lo
  bloquea y costaría tokens en cada PR. El script del smoke test está en la conversación de
  esta sesión, no en el repositorio; si se quiere repetir, conviene que viva en `scripts/`.

**Siguiente paso concreto.** S4.3: en `person_research_pipeline.py:189`, usar
`analyze_person_profile_bundle_structured` y guardar el payload con la estructura v2.0 de
`estrategia-migracion-modelo-datos.md` §3. Hay que conservar `"billing"` en la raíz, porque de
eso depende el trigger de cobro, y mantener `legacy_markdown_body` mientras el frontend lea
Markdown.

**Rama.** `FO` · **Estado.** review

---

### 2026-09-26 · S4.5 · FO (agente)

**Hecho.** Las entidades de alertas, trayectoria y menciones de prensa cubren el contrato de
S4.1 (`schemas/dossier_executive_payload.py`). DDL idempotente en
`db/schema_patches.py:DOSSIER_ENTITIES_PATCHES`, migración Alembic `b7e2d4f1a9c3` (reutiliza
esa tupla, igual que la línea base con `_PATCHES`) y modelos ORM `DossierAlert`,
`DossierMediaMention` y `DossierCareerEntry`. 21 pruebas nuevas (unitarias, integración y
seguridad); suite completa 138 passed con Postgres. Verificado también contra la base local
de desarrollo: al reiniciar la API aparecen las columnas y el CHECK ampliado.

Antes, en la misma sesión: se trajo `docmac` a `FO` por fast-forward, se reinstalaron las
dependencias y se commiteó un fix de hidratación en el selector de zona horaria
(`lib/timezones.ts`: Node y Chrome formatean distinto el offset de UTC).

**Sin terminar.** Nada de S4.5. Falta quien **escriba** en estas tablas: hoy ningún código
persiste el payload estructurado en ellas. Eso cae en el pipeline de S4.x/S3.x, no en S4.5.

**Lo que hay que saber.**
- **Se desvió del diseño aprobado de S0.10, con acuerdo del usuario.** El documento proponía
  crear `dossier_risk_alerts`, `dossier_career_positions` y `dossier_press_mentions`, pero la
  línea base ya trae `dossier_alerts`, `dossier_career_entries` y `dossier_media_mentions`
  con el mismo propósito, cascada hacia `dossiers` y cero uso en el código. Se extendieron
  esas. La tabla de correspondencia contrato → columnas está en
  `docs/architecture/estrategia-migracion-modelo-datos.md` §2. FD revisó ese diseño: conviene
  que lo vea.
- **`dossier_alerts.level` mezcla dos vocabularios a propósito**: `critical/warning`
  (heredado) y `low/medium/high` (contrato). El CHECK acepta los cinco. El `downgrade` de
  `b7e2d4f1a9c3` **borra** las alertas con niveles del contrato antes de restaurar el CHECK
  original; no hay equivalencia honesta entre ambos.
- **El esquema tiene dos caminos y S4.5 cubre ambos.** Tu base local no tiene
  `alembic_version`: la extiende `apply_schema_patches` al arrancar (ahora aplica
  `_PATCHES + DOSSIER_ENTITIES_PATCHES`). Una base nueva la extiende `alembic upgrade head`.
  **No metas parches nuevos en `_PATCHES`**: la migración de línea base la itera en vivo y
  dejaría de ser una foto fija. Cada tarea que toque el esquema debería tener su propia tupla
  y su propia migración, como aquí.
- **Nuevos fixtures en `tests/conftest.py`: `pg_vacia`, `alembic_cfg` y `sembrar_dossier`.**
  Corren contra el Postgres de `TEST_DATABASE_URL`, que se define en la terminal y no en
  `.env`. Recrean el esquema `public` en cada prueba, así que se niegan a correr si el nombre
  de la base no contiene «test». En esta máquina existe `dossier_test`. S6.5 y S6.7 pueden
  reutilizarlos tal cual.
- **La CI no levanta Postgres**, así que ahí esas 9 pruebas se saltan. Es un hueco real en S1.5:
  la integración de base de datos solo corre en local.
- **`db/Migracion.md` no se tocó**, siguiendo la convención de los parches anteriores
  (`dossier_shares`, `org_invites` tampoco están ahí). Hoy la fuente de verdad del esquema es
  Migracion.md, más `schema_patches.py`, más las migraciones.
- **Ruff marca 26 errores preexistentes** (scripts, `alembic/env.py`, pruebas antiguas). No
  se corrigieron para no mezclar análisis estático con un cambio funcional. Detalle: como existe
  `backend/alembic/`, ruff trata `alembic` como paquete local y exige importarlo después de
  `sqlalchemy`.

**Siguiente paso concreto.** Revisión de S4.5 por otro integrante (FD, por el cambio de
diseño). Después, S6.5 (retención de 24 h) y S6.7 (aislamiento entre organizaciones) quedan
desbloqueadas y pueden apoyarse en la cascada ya probada en
`tests/security/test_dossier_entities_seguridad.py`.

**Rama.** `FO` · **Estado.** review

---

### 2026-09-23 · S1.3 (frontend, omision cerrada) · FD (agente)

**Hecho.** El commit `af49943` (S1.3) solo corrigio el backend; los 21 errores y 6 avisos de
`npm run lint` en el frontend, documentados desde la auditoria del 07-09-2026 y con la nota
explicita "se corrigen en S1.3" en `fix_plan.md`, habian quedado sin tocar. Detectado al
preguntar si "los cientos de errores del principio" ya estaban en el informe de cierre de A3.
Corregido en 17 archivos:

- **21 errores `react-hooks/set-state-in-effect`** (regla nueva de eslint-plugin-react-hooks
  que marca cualquier `setState` sincrono dentro del cuerpo de un `useEffect`). Todos son
  patrones legitimos y repetidos en el codebase (cargar datos al montar, sincronizar con
  localStorage, reflejar el estado de un job rastreado por un provider, recortar un valor
  fuera de rango). Sin suite de pruebas E2E que cubra estos componentes, refactorizarlos de
  verdad (mover a estado derivado, `useSyncExternalStore`, etc.) es riesgo de romper
  comportamiento sin forma de verificarlo en esta sesion -- mismo criterio que los 23 BLE001
  del backend en S1.3: se documentaron con `eslint-disable-next-line` y una razon puntual por
  linea, no se suprimio la regla globalmente.
- **2 `no-unused-vars` reales**: `enEntries` en `scripts/sync-i18n-keys.mjs` (variable y
  funcion `extractEntries` sin ningun uso, eliminadas) y `handleRegeneratePerson` en
  `CorporateDossierDetailView.tsx` (funcion completa sin conectar a ningun boton -- el flujo
  de "regenerar" para personas navega a `/person-research` con precarga, no reenvia el job
  desde esta vista; eliminada junto con los 4 imports que quedaron huerfanos).
- **2 `react-hooks/exhaustive-deps`**: en `CorporateDossierGenerateView.tsx` se agrego `t` a
  las dependencias (fix real: sin esto, el mensaje de error traducido podia quedar en el
  idioma anterior si el usuario cambiaba de idioma con un job activo). En
  `PreferencesProvider.tsx` se dejo `eslint-disable-next-line` justificado: la lista de
  dependencias es parcial a proposito (solo los campos que viajan al backend), agregar el
  objeto `preferences` completo dispararia el debounce en cada cambio de UI que no le importa
  al servidor.
- **2 `jsx-a11y/alt-text`** en `BrandLogo.tsx`: falso positivo -- el `alt` ya se pasaba via
  `{...shared}` pero eslint no lo rastrea a traves de un spread. Se agrego `alt={shared.alt}`
  explicito en cada `<Image>`, mismo valor, cero cambio de comportamiento.

**Sin terminar.** Nada -- `npm run build` corrio en la maquina de FD el mismo dia y
confirmo: 0/0, compilo, paso TypeScript, genero las 14 rutas. El primer intento fallo por una
razon aparte: el `node_modules` de `frontend/` habia quedado con una instalacion a medias
(`@next/swc` seguia en 16.2.6 mientras `next` ya estaba en 16.3.6 desde S1.4) -- mismo tipo de
corrupcion en carpeta de red que ya se habia visto con `sharp-win32-x64`. Se resolvio con
`Remove-Item -Recurse -Force node_modules` + `npm install` limpio.

**Lo que hay que saber.** `npm run lint` y `npm test` (14/14) si se pudieron correr completos
y quedaron en verde. El patron de "solo el primer `setState` de un `useEffect` se reporta,
los siguientes en el mismo efecto no" costo una vuelta extra: un `eslint-disable-next-line`
en la segunda ocurrencia del mismo efecto queda como "unused eslint-disable directive"
(warning), hay que quitarlo. Tambien: `eslint-disable-next-line` solo desactiva la linea
inmediatamente siguiente -- un comentario de justificacion envuelto en dos lineas hace que la
directiva "salte" a la segunda linea del comentario en vez de a la linea de codigo real; hay
que escribir la razon completa en una sola linea.

**Siguiente paso concreto.** Ninguno para S1.3. Correr `npm run build` como verificacion final
antes de comitear.

**Rama.** `main` (sin comitear aun -- a peticion de FD, que hace los commits el mismo).
**Estado.** done.

---

### 2026-09-23 · Hallazgo sin tarea S · FD (agente)

**Hecho.** Investigadas y corregidas las 4 pruebas rojas preexistentes en
`test_credit_policy.py` (listadas en `fix_plan.md` como hallazgo sin tarea asignada, no
tocadas en S1.3 a propósito por ser corrección funcional y no análisis estático). Causa
raíz: `dossier/api/app.py` llama `load_env()` a nivel de módulo (línea de import, no dentro
de una función), y pruebas como `tests/integration/test_dossier_stream_route.py` y
`tests/security/test_dossier_stream_seguridad.py` importan ese módulo durante la
*recolección* de pytest — antes de que corra el fixture `autouse` de `conftest.py`. Eso
cargaba el `backend/.env` real del desarrollador (con `DOSSIER_CHARGE_CREDITS=false`,
legítimo para demos locales) directo a `os.environ`, y ahí quedaba para el resto de la
sesión de pytest. Por eso las 4 pruebas pasaban solas (`pytest tests/test_credit_policy.py`)
pero fallaban dentro de la suite completa — dependía de qué otro archivo se hubiera
importado antes en esa ejecución. Fix de una línea en `tests/conftest.py`:
`os.environ.pop("DOSSIER_CHARGE_CREDITS", None)` al inicio del fixture, para garantizar el
"sin fijar" que el docstring del fixture ya prometía, sin importar quién la haya fijado
antes. Ningún cambio en código de producción (`config.py`, `credit_policy.py` intactos).
Verificado con la suite completa: **117 passed, 0 failed, 13 skipped** (antes: 113 passed,
4 failed, 13 skipped). Commit `b3455dc`.

De paso, se detectó y corrigió que el contenido real de **S1.4** (`requirements.txt`/
`requirements-dev.txt` fijados con `==`, `next.js` 16.2.6→16.3.6) y de **S1.7**
(`docs/sql/schema_project_dossier.sql` repoblado, `docs/dev/local-setup.md`, `README.md`)
se había documentado como evidencia en el commit `e4b3347` pero nunca se había comiteado de
verdad — quedaba como cambios sin confirmar en el árbol de trabajo. Comiteados ahora por
separado: `b90ae4a` (S1.4) y `168e9c1` (S1.7). El estado `review` de esas dos tareas en
`feature_list.json` seguía siendo correcto (el trabajo estaba hecho y probado), pero no
estaba realmente en el historial de git hasta esta sesión.

**Sin terminar.** Nada de esto específicamente.

**Lo que hay que saber.** Vale la pena revisar `git log` vs. `git status` después de cerrar
evidencia en `feature_list.json`/`progress.md`: el commit de harness (`e4b3347`) documentaba
trabajo que técnicamente seguía sin comitear. No volvió a pasar aquí, pero es un paso fácil
de saltarse cuando se cierran varias tareas seguidas.

**Siguiente paso concreto.** Ninguna tarea `S` pendiente de Sprint 1 para `FD`. Quedan
abiertos, sin tarea asignada: la actualización de `vitest`/`@vitest/coverage-v8` (2 críticas
+ 6 altas, solo dev, necesita disco local no montado por red para probar con seguridad) y
`db/models.py` desincronizado de `db/Migracion.md` (ver `fix_plan.md`).

**Rama.** `main` (commits locales directos, sin rama, sin push). **Estado.** done.

---

### 2026-09-23 · S1.7 · FD (agente)

**Hecho.** `docs/dev/local-setup.md`: guía completa de arranque (prerrequisitos, backend,
base de datos —con Alembic o SQL a mano—, frontend, verificación y problemas conocidos).
De paso, corregido un hallazgo que arrastraba el proyecto desde la auditoría del
07-09-2026: `docs/sql/schema_project_dossier.sql` estaba vacío (0 bytes) pese a que el
README lo cita como el SQL a aplicar — repoblado con el DDL completo de `Migracion.md`.
README.md actualizado para enlazar la guía nueva y no apuntar a un archivo vacío.

**Sin terminar.** Nada de esta tarea específicamente.

**Lo que hay que saber.** El SQL vacío era exactamente el tipo de cosa que solo se nota al
intentar seguir la guía al pie de la letra — si alguien vuelve a tocar `docs/sql/` o
`Migracion.md`, hay que mantener ambos sincronizados a mano (no hay generación automática
entre ellos).

**Siguiente paso concreto.** Ninguno pendiente de esta tarea.

**Rama.** `main` (commit local directo, sin rama). **Estado.** review.

---

### 2026-09-23 · S1.5 · FD (agente)

**Hecho.** `.github/workflows/ci.yml`: job `backend` (ruff + mypy + pytest --cov) y job
`frontend` (eslint + vitest + next build), en `push`/`pull_request` a `main`, sin
`continue-on-error` en ningún paso. Posible recién ahora porque S1.3 dejó ruff y mypy en 0
errores — antes, la CI habría nacido fallando en cada commit.

**Sin terminar.** No se pudo probar corriendo de verdad en GitHub Actions (sesión local, sin
push, pedido explícito del dueño del repo). Tampoco se configuró la regla de protección de
rama en GitHub (Settings → Branches → Require status checks) que es la que de verdad
impide el merge con el check en rojo — eso requiere push y permisos de administrador en
GitHub, fuera del alcance de esta sesión.

**Lo que hay que saber.** El archivo es válido (verificado con PyYAML) pero nunca se ejecutó
contra runners reales de GitHub — quien haga el primer push debería revisar el primer run
completo por si algo del entorno de CI (versiones exactas de Python/Node en `ubuntu-latest`,
por ejemplo) se comporta distinto al venv local usado en esta sesión.

**Siguiente paso concreto.** Tras el primer push: revisar que el workflow corra en verde, y
configurar la regla de protección de rama en `main`.

**Rama.** `main` (commit local directo, sin rama). **Estado.** review.

---

### 2026-09-23 · S1.4 · FD (agente)

**Hecho.** `backend/requirements.txt` y `requirements-dev.txt` fijados a versiones exactas
(`==`), resueltas y ya probadas en el venv de S0.3. `frontend/package.json`: `next`
16.2.6 → 16.3.6, cerrando las 3 CVEs críticas medidas en S0.3 (confirmado con `npm audit`:
0 vulnerabilidades de `next` después del cambio).

**Sin terminar.** Quedan 2 críticas + 6 altas en `vitest`/`@vitest/coverage-v8` — pero son
dependencias de **testing**, no van a producción. No se forzó el upgrade (a vitest 5,
versión mayor) porque `npm install` sobre esta carpeta —montada en red desde Windows—
falla de forma intermitente (`ENOTEMPTY` al instalar paquetes con binarios nativos, p. ej.
`sharp`), y sin poder correr la suite de tests de forma confiable no había manera segura de
verificar que un cambio mayor de vitest no rompiera algo.

**Lo que hay que saber.** `frontend/package.json` ya usaba versiones exactas para
`next`/`react`/`react-dom`; el resto de dependencias sigue con `^`, pero el proyecto ya
tiene `package-lock.json`, que es el mecanismo real de reproducibilidad de npm — equivalente
a lo que a `requirements.txt` le faltaba (no tenía ningún lock file).

**Siguiente paso concreto.** Desde una máquina con el proyecto en disco local (no en red):
intentar `npm audit fix --force` (sube vitest a 5) y correr `npm test` para confirmar que
nada se rompió antes de aceptar el cambio.

**Rama.** `main` (commit local directo, sin rama). **Estado.** review.

---

### 2026-09-23 · S1.3 · FD (agente)

**Hecho.** `ruff check src/dossier`: 169 → 0 errores (167 automáticos con `--fix`; 23×
`BLE001` marcados `# noqa: BLE001` con una razón corta cada uno — son límites de
resiliencia deliberados: caché Redis que se degrada sin caer, llamadas a SEC/Companies
House/DeepSeek que no deben tumbar el flujo, parsers tolerantes de respuestas OAuth;
ninguno se reescribió a una excepción más específica porque angostarlo sí habría sido un
cambio de comportamiento). `mypy src/dossier`: 45 → 0 errores — se agregó el plugin
`pydantic.mypy` a `pyproject.toml` (resolvió 8 de un tiro: sin él, mypy no entiende los
defaults de `BaseModel` y marca argumentos opcionales como "faltantes"); el resto, firmas
corregidas donde el tipo declarado no reflejaba lo que la función realmente acepta/devuelve,
o `# type: ignore` puntual y justificado donde la librería externa es más estricta de lo
que el uso real requiere. `pytest` antes y después: idéntico, 113/4/13 — sin regresiones.

**Sin terminar.** Los 4 tests en rojo de `test_credit_policy.py` (ya estaban así desde
S0.3) quedan fuera a propósito — corregirlos junto con el análisis estático habría
mezclado análisis estático con cambio funcional en el mismo commit (regla de
`handoff.md` §8).

**Lo que hay que saber.** Quien toque de nuevo alguno de los archivos con `# noqa: BLE001`
o `# type: ignore` debería leer la razón en el propio comentario antes de "limpiarlo" — cada
uno está ahí porque el catch genérico o la imprecisión de tipo es deliberada, no un
descuido.

**Siguiente paso concreto.** Investigar y corregir los 4 tests en rojo de
`test_credit_policy.py` — no tiene tarea `S` asignada todavía en `feature_list.json`.

**Rama.** `main` (commit local directo, sin rama). **Estado.** review.

---

### 2026-09-23 · S1.1 · FD (agente)

**Hecho.** Alembic adoptado (`backend/alembic/`, `alembic.ini`, `env.py`) y migración de línea
base (`versions/a3f1c9e2b7d4_baseline_migracion_md.py`) escrita a mano desde el DDL completo de
`db/Migracion.md`: 19 tablas, 2 vistas, 9 triggers/funciones (incluye el trigger real de cobro de
créditos sobre `dossiers`), más los parches ya vigentes de `db/schema_patches.py` (reutilizando
ese módulo, no duplicando su texto). Probada de punta a punta contra un Postgres temporal
(`pgserver`, venv aislado 3.12 en `/tmp/audit-venv`): `upgrade` crea el esquema completo, un
insert de organización/usuario/dossier confirma que el trigger descuenta créditos y escribe el
ledger correctamente, `downgrade` limpia todo sin dejar tablas. Commit local `f5b3bf4`.

**Sin terminar.** No se generó por `alembic revision --autogenerate` — ver "Lo que hay que saber".
Falta correr la migración contra la base Postgres real del proyecto (no se pudo desde esta sesión:
el puente al dispositivo llega a un contenedor Linux separado, sin acceso al `localhost:5432` de
Windows donde corre la Postgres real). Alguien con acceso directo a esa base debe correr
`alembic upgrade head` y confirmar que coincide con el esquema ya existente (debería ser un no-op
si la base ya tiene el esquema de `Migracion.md` + `schema_patches.py` aplicado a mano).

**Lo que hay que saber.** Los modelos ORM (`db/models.py`) solo declaran ~10 de las 19 tablas
reales y cero triggers — confirmado cruzando con el SQL crudo que `account_service.py` ya hace
contra `credit_ledger`/`dossier_alerts` porque no hay modelo para esas tablas. `alembic/env.py`
usa `Base.metadata` (los modelos) como `target_metadata`. Mientras ese desfase no se corrija, un
futuro `alembic revision --autogenerate` comparará contra metadata incompleta y puede proponer
*borrar* las ~9 tablas y los 9 triggers que el ORM no conoce — **no correr `--autogenerate` a
ciegas**. Hallazgo completo en `fix_plan.md` → Hallazgos sin tarea asignada.

**Siguiente paso concreto.** Asignar tarea para sincronizar `db/models.py` con `Migracion.md`
(agregar las ~9 tablas y mapear los triggers, al menos como comentario/documentación ya que
SQLAlchemy no modela triggers de DB). Después de eso, correr `alembic upgrade head` contra la base
real para confirmarla como no-op.

**Rama.** `main` (commits locales directos, sin rama por tarea — sesión en modo simplificado
pedido por el dueño del repo, sin push). **Estado.** review.

---

### 2026-09-23 · S1.2 · FD (agente)

**Hecho.** `backend/pyproject.toml` con `[tool.ruff]` (select E,F,I,UP,B,BLE,SIM,C4,PIE,RUF;
ignore B008/E501/RUF001-003) y `[tool.mypy]` (`explicit_package_bases`, `check_untyped_defs`,
`ignore_missing_imports`, `warn_unused_ignores`, `warn_redundant_casts`). Corre limpio: `ruff
check` y `mypy src/dossier` ejecutan con esta config sin errores de configuración. Commit local
`664edc4`.

**Sin terminar.** Corregir lo que la config reporta (192 errores de ruff, ~44-45 de mypy) es
**S1.3**, deliberadamente fuera de esta tarea — no mezclar análisis estático con cambio funcional
en el mismo PR (regla del `handoff.md`, riesgo R4 de `fix_plan.md`).

**Lo que hay que saber.** Las cifras de ruff/mypy con esta config ya están medidas y quedaron como
evidencia de **S0.3**, así que S1.3 puede arrancar directo sobre la lista en vez de tener que
remedirla.

**Siguiente paso concreto.** S1.3: corregir los 192 errores de ruff y ~44-45 de mypy, en un commit
separado de cualquier cambio funcional.

**Rama.** `main` (commit local directo, sin rama). **Estado.** review.

---

### 2026-09-23 · S0.3 · FD (agente)

**Hecho.** Línea base de deuda técnica medida en sesión local (venv aislado Python 3.12, ya que
el backend requiere ≥3.11 y el entorno de la sesión traía 3.10): `pytest` → 130 pruebas (113 en
verde, 4 en rojo, 13 en espera), cobertura 33%; `mypy src/dossier` → ~44-45 errores en 14
archivos; `ruff check src/dossier` (con la config de S1.2) → 192 errores; `pip-audit --local` →
sin vulnerabilidades conocidas en las dependencias de Python resueltas; `npm audit` (frontend) →
**3 vulnerabilidades críticas** en `next@16.2.6` (variantes de RCE no autenticado / bypass de
middleware), fix disponible en `next@16.3.6`.

**Sin terminar.** Las cifras de pytest/mypy no cambiaron respecto a la auditoría del 07-09-2026
(misma base de código, sirve de validación cruzada). El hallazgo nuevo es la severidad *crítica*
de las CVEs de Next.js, que la auditoría anterior no había caracterizado así. No se actualizó
Next.js en esta sesión — queda como hallazgo urgente sin tarea propia (ver `fix_plan.md`).

**Lo que hay que saber.** Los 4 tests en rojo y el resto de esta línea base no se investigaron a
fondo (estaba fuera del alcance de "medir", no "arreglar"); quien tome una tarea que dependa de
S0.3 (**S1.4**, **S7.5**) debería revisar cuáles son los 4 antes de asumir que no le tocan.

**Siguiente paso concreto.** Decidir si la actualización de Next.js se hace como parte de **S1.4**
(fijar versiones) o se abre como tarea de seguridad aparte — es más urgente que el resto de esa
tarea.

**Rama.** `main` (commit local directo, sin rama). **Estado.** review.

---

### 2026-09-12 · S3.1 · FO (agente)

**Hecho.** Cliente HTTP del proveedor de noticias (ADR 0004): `backend/src/dossier/news/client.py`
con `search_gdelt_articles` (GDELT DOC 2.0, fuente base, sin API key, ventana de 30 días) y
`search_newsapi_articles` (conector secundario, requiere `NEWS_API_KEY`). Mismo patrón y misma
responsabilidad acotada que `eu_registry/client.py` (S1.8): solo fetch + parseo del JSON crudo,
sin normalizar. Deduplicar entre proveedores es S3.2, filtrar homónimos S3.3, registrar
procedencia completa S3.4 — ninguno de los tres toca este módulo.

9 pruebas nuevas (`tests/test_news_client.py`) siguiendo el estilo de
`test_eu_registry_client.py`: query vacía no llama a la red, error HTTP se traduce a
`ProveedorNoticiasError`, forma de respuesta inesperada es error, y NewsAPI sin
`NEWS_API_KEY` configurada es error explícito (no lista vacía silenciosa). Suite completa:
117 en verde, 13 en espera.

**Sin terminar.** Nada de esta tarea — el alcance es solo el cliente. Sin verificar en vivo
contra la red real (igual que S1.8 con Alemania): las pruebas mockean `requests.get`.

**Lo que hay que saber.**
- El query que exige el ADR (`'"Nombre" AND "Empresa"'`) se compone en el llamador, no en el
  cliente — mismo criterio que `eu_registry` (funciones toman `query: str` ya armado) y que
  `companies_house`/`sec_edgar`. Quien construya S3.2 arma esa cadena antes de llamar.
- `search_newsapi_articles` lanza error si falta `NEWS_API_KEY` en vez de devolver `[]`:
  deliberado, para que S3.2 pueda distinguir "no hay suscripción configurada" de "no hay
  resultados" y decidir si cae solo a GDELT o marca la fuente como no disponible.

**Siguiente paso concreto.** S3.2 (agente de noticias con deduplicación) — combina
`search_gdelt_articles` y `search_newsapi_articles`, dedup por URL/título.

**Rama.** `FO` · **Estado.** review

---

### 2026-09-12 · S4.8 · FO (agente)

**Hecho.** Canal SSE de estados progresivos, `GET
/dossier-generation-jobs/{id}/stream`, siguiendo `specs/proposals/S0.11-protocolo-estados-progresivos.md`
pero sobre la arquitectura real de hoy (worker en background thread, mismo proceso que la API,
sondeo de Postgres cada 2s — no hay Redis pub/sub ni cola de eventos):

- `services/dossier_progress_events.py`: bus de eventos en memoria por job (deque acotado a
  200, dedup por contenido). Documentado como válido para un solo proceso; si el servicio pasa
  a varios dynos hace falta Redis.
- `services/dossier_progress_stream.py`: generador de frames SSE puro, sin FastAPI ni DB
  (`fetch_job` es cualquier callable). Traduce cambios de `status` a `job_status` /
  `job_completed` / `job_failed`, heartbeat cada 15s (CA4), resincronización por
  `Last-Event-ID` sin duplicar el estado ya visto (CA3).
- `api/dossier_stream_routes.py`: reutiliza `get_current_user_and_org` y el mismo aislamiento
  404 (no 403) que `api/dossier_job_routes.py` ya usaba — desviación deliberada del "403" que
  dibujaba la spec, a favor de la convención real del repo (no revela que el job existe en otra
  organización).

**Infra nueva para todo el repo, no solo esta tarea:** arreglé `tests/conftest.py` — el fixture
`sin_red` bloqueaba también el socketpair de loopback que `asyncio` abre internamente en
Windows, así que **ninguna prueba con `TestClient` podía correr en este entorno**, con o sin
esta tarea. Ahora permite loopback (127.0.0.1/::1/localhost) y sigue bloqueando todo lo demás
(prueba propia: `test_sin_red_permite_loopback.py`). Esto habilita
`tests/integration/` (ya prevista en `docs/dev/testing-policy.md §3`, nadie la había usado) con
`TestClient` + `dependency_overrides`, sin necesitar Postgres real.

19 pruebas nuevas: unitarias del bus de eventos y del generador, integración (200 +
`text/event-stream` real), seguridad (401 sin token, 404 por organización ajena, 404 por
usuario ajeno en la misma organización, 404 por job inexistente), y estrés (buffer acotado con
10 000 eventos, 50 jobs publicando concurrentemente sin cruzarse, 20 streams concurrentes hasta
estado terminal). Suite completa: 108 en verde, 13 en espera.

**Sin terminar — brecha documentada, no resuelta.** **CA2 de la spec (`agent_progress`
por-agente, <500ms) no está implementado.** El pipeline LangGraph
(`corporate_dossier_graph.py`, `calendar_event_dossiers.py`, `person_research_pipeline.py`) no
publica progreso interno hoy: solo hay una fila de Postgres con `status` de
queued/running/completed/failed. Dar granularidad por agente exige instrumentar esos nodos para
llamar a `publish_if_changed`, que es un cambio bastante más grande que "el canal en sí" y toca
código que S4.9 ("emitir resultados parciales cuando un agente falla") también va a tocar.
Quien retome S4.9 o S5.1 debería decidir si instrumenta ahí o abre una tarea aparte.

**Lo que hay que saber.**
- **`db.expire_all()` antes de cada `db.get()` en el poll loop es obligatorio.** Sin eso,
  SQLAlchemy devuelve el objeto cacheado en el identity map y el stream nunca ve cambios de
  estado reales — un bug silencioso fácil de no notar porque los tests con `_FakeSession` no lo
  habrían detectado (no usan SQLAlchemy real). Si alguien reescribe `fetch_job`, no quitar esa
  línea.
- **El fix de `sin_red` es genérico, no específico de SSE**: cualquier tarea futura que necesite
  `TestClient` (probablemente S5.x de frontend/backend integrado, o S6.8 pruebas de seguridad
  en CI) ya lo tiene disponible.
- **La numeración de eventos se reinicia si el job llega a estado terminal y luego alguien
  vuelve a publicar para ese mismo `job_id`** (`forget()` limpia el contador). No pasa en la
  práctica porque un job terminal no debería volver a cambiar de estado, pero si algo lo
  reutiliza, un cliente con un `Last-Event-ID` viejo no notará el reinicio (ver
  `test_termina_en_estado_terminal_y_limpia_el_bus`).

**Siguiente paso concreto.** S3.1 (cliente del proveedor de noticias) — última tarea del orden
acordado para esta sesión.

**Rama.** `FO` · **Estado.** review

---

### 2026-09-12 · S4.1 · FO (agente)

**Hecho.** Implementado `DossierExecutivePayload` en
`backend/src/dossier/schemas/dossier_executive_payload.py`, siguiendo la spec ya aprobada
`specs/proposals/S0.9-esquema-json-dossier.md` (no hizo falta escribir spec nueva). Incluye
`SourceCitation`, `RiskAlert`, `ConversationStarter`, `CareerPosition`, `PressMention`, y el
envoltorio de compatibilidad `LegacyMarkdownDossier` + `parse_dossier_payload()` para dossiers
históricos `{"format": "markdown", "body": "..."}`.

**Desviación deliberada del diseño original:** en vez de duplicar el `CorporateRegistryRecord`
que la spec dibujaba, los registros corporativos reutilizan `RegistroCorporativo` (S1.9)
envuelto en `CorporateRecordCitation` (agrega la cita de origen obligatoria que CA3 exige;
`RegistroCorporativo` deja esa cita opcional a propósito porque también se usa suelto en otros
contextos, como el cliente `eu_registry`).

9 pruebas nuevas cubren las cuatro CA de la spec: payload completo válido, campos requeridos
faltantes (`executive_summary`, `conversation_starters`), tope de 3 rompehielos, 0 alertas
válido, `PressMention`/`CorporateRecordCitation` sin `source` fallan, y el dossier histórico se
normaliza sin error. Suite completa: 85 en verde, 13 en espera.

**Sin terminar.** Nada de S4.1. **No** se tocó el prompt de síntesis (S4.2) ni las columnas de
Postgres (S4.5): el pipeline sigue guardando `{"format": "markdown", ...}` como antes, este
esquema todavía no se usa en ningún lado del código de producción.

**Lo que hay que saber.**
- **Pydantic v2, no v1.** La spec S0.9 estaba escrita con `regex=` y `max_items=` (sintaxis v1);
  el proyecto ya usa Pydantic 2.13. Se tradujo a `pattern=` y `max_length=`. Si alguien copia
  código de esa spec literalmente para otra tarea, va a fallar igual.
- **`parse_dossier_payload()` es solo el detector de formato**, no un migrador. No convierte
  Markdown a la estructura nueva; eso seguiría siendo trabajo de S4.4 ("compatibilidad de
  lectura para dossiers históricos") si hace falta más que "no explotar al leerlo".

**Siguiente paso concreto.** S4.8 (canal de estados progresivos SSE).

**Rama.** `FO` · **Estado.** review

---

### 2026-09-12 · S1.8 · FO (agente)

**Hecho.** Cliente HTTP europeo en `backend/src/dossier/eu_registry/client.py`, mismo patrón
que `companies_house/cli.py` y `sec_edgar/cli.py`: solo fetch + parseo del JSON crudo, sin
normalizar a `RegistroCorporativo` (eso es S2.1/S2.3).

- `search_france_companies()` contra `recherche-entreprises.api.gouv.fr/search` — endpoint y
  forma de respuesta verificados en vivo (`results`, `siren`, `nom_complet`, `siege`,
  `dirigeants`, `etat_administratif`, `nature_juridique`, `date_creation`).
- `search_germany_companies()` contra la API SQL estilo Datasette de OffeneRegister.de.
- 7 pruebas nuevas (`tests/test_eu_registry_client.py`) con `respuesta_fija` + `monkeypatch`
  sobre `requests.get`, sin red real. Suite completa: 76 en verde, 13 en espera.

**Sin terminar.** Nada de S1.8 en sí, pero **Alemania queda con un riesgo documentado, no
resuelto**: el esquema exacto (nombre de base de datos/tabla, columnas) no se pudo verificar
en vivo porque `db.offeneregister.de` devolvió 502 al intentarlo. El cliente usa la convención
estándar de Datasette (`/<db>/<tabla>.json?columna__contains=...`) con nombres configurables
por `EU_REGISTRY_DE_API_BASE` / `_DATABASE` / `_TABLE`, pero son un valor por defecto
razonable, no un hecho confirmado.

**Lo que hay que saber.**
- **Quien retome S2.1 (agente europeo) debe reverificar Alemania antes de escribir el
  adaptador.** Si `db.offeneregister.de` sigue caído o cambió de esquema, hay alternativas
  comerciales (OpenRegister, handelsregister.ai) que ADR 0003 descartó por costo — repasar esa
  decisión si el Open Data gratuito ya no es viable.
- **Francia sí está verificado y es estable**: sin API key, JSON limpio, campos ya mapeados en
  la tabla de `specs/proposals/S1.9-modelo-comun-registro-corporativo.md`.

**Siguiente paso concreto.** S4.1 (esquema JSON estricto del dossier como modelos Pydantic).

**Rama.** `FO` · **Estado.** review

---

### 2026-09-12 · S1.9 · FO (agente)

**Hecho.** Definido `RegistroCorporativo` (`backend/src/dossier/schemas/corporate_registry.py`):
el esquema unificado que ADR 0003 nombraba pero no formalizaba. Submodelos
`DomicilioRegistrado`, `Directivo`, `Presentacion`; enum `JurisdiccionRegistro` con las cuatro
jurisdicciones del alcance firme (`uk`, `us`, `fr`, `de`); campo `datos_brutos` como escape
hatch para no perder información de la fuente mientras S2.3 decide qué migrar a campos
estructurados.

Especificación previa (era un contrato nuevo, exige SDD):
`specs/proposals/S1.9-modelo-comun-registro-corporativo.md`, con una tabla de mapeo de campos
por fuente (Companies House, SEC EDGAR, Recherche d'entreprises, Handelsregister) para que
S2.1 y S2.3 no repitan la investigación.

Prueba nueva `backend/tests/test_corporate_registry_schema.py` (9 casos): campos mínimos,
las cuatro jurisdicciones válidas, jurisdicción inválida rechazada, submodelos con forma real
de la fuente francesa (`dirigeants`) y de Companies House (filing history), serialización a
JSON. Suite completa: 69 en verde (60 previas + 9), sin regresiones.

**Sin terminar.** Nada de S1.9. Los adaptadores que conviertan las respuestas reales de cada
API a este modelo NO están hechos — es explícitamente S2.1 (agente europeo) y S2.3 (adaptar UK
y US). `corporate_dossier_graph.py` sigue usando Markdown crudo, no este modelo; conectarlo es
S2.2/S2.3, no S1.9.

**Lo que hay que saber.**
- **`companies_house/cli.py` no trae directores hoy.** Solo expone perfil + filing history; el
  endpoint de officers de Companies House no se consulta en ningún lado del pipeline actual.
  Si S2.3 quiere poblar `directivos` para UK, es un endpoint nuevo, no un campo que ya viene.
- **Francia y Alemania sí traen directivos "gratis".** ADR 0003 dice que la API francesa
  entrega `dirigeants` y que Handelsregister entrega directores en su JSON — por eso
  `directivos` existe en el modelo común desde ahora, aunque UK/US lo dejen vacío por ahora.
- **`fecha_constitucion` va a variar mucho en precisión por fuente** (CH: fecha exacta; Alemania:
  "variable por Land" según ADR 0003). Se dejó como `str | None`, no `date`, a propósito: forzar
  un tipo `date` habría exigido decidir ahora cómo tratar fechas parciales, que no es esta tarea.

**Siguiente paso concreto.** S1.8 (cliente HTTP de la fuente europea) — usa la tabla de mapeo
de esta spec para Francia (columna ya lista); Alemania puede quedar con menos campos si su API
entrega menos estructura, el modelo ya lo permite todo opcional salvo los cuatro campos base.

**Rama.** `FO` · **Estado.** review

---

### 2026-09-12 · S1.6 · FO (agente)

**Hecho.** Ejecutada la acción pendiente de ADR 0001 (línea LLM canónica).

- Eliminado `backend/src/dossier/gemini/` (shim); sus cinco importadores
  (`companies_house/cli.py`, `sec_edgar/cli.py`, `calendar_event_dossiers.py`,
  `person_research_pipeline.py`, `corporate_registry_context.py`) ahora leen directo de
  `dossier.llm.common` y `dossier.llm.document_analyze`.
- Eliminados `services/openai_dossier.py`, `DOSSIER_LEGACY_OPENAI` y la ruta
  `GET /generar-dossier`.
- Eliminados `security/legacy_routes.py`, `DOSSIER_ENABLE_LEGACY_OPEN_ROUTES` y
  `api/google_calendar.py` completo: su única ruta (`POST
  /calendario/generar-dossier-google`, sin JWT) no tenía llamador en el frontend ni en
  pruebas; el flujo real es `/calendario/generar-dossiers-google` (con JWT, ya existente).
- Renombrado `gemini_analysis_markdown` → `llm_analysis_markdown` (backend y frontend) y
  `_node_synthesize_gemini`/`"synthesize_gemini"` → `_node_synthesize_llm`/`"synthesize_llm"`
  en el grafo corporativo y en los reportes de agentes activados/fallidos.
- Prueba nueva `backend/tests/test_llm_canonical_line.py`: escanea `backend/src` y
  `frontend/src` en busca de los tokens retirados y verifica que las rutas/módulos legados
  no existan. Roja antes del cambio (13 fallos), verde después.
- Borrado `backend/tests/test_legacy_routes.py` (probaba el módulo que este commit elimina).

**Sin terminar.** Nada de S1.6. Verificado con la suite completa: 60 en verde, 13 en espera
(sin regresiones frente a las 49+13 previas). `qa.py` sin bloqueos, dos avisos preexistentes
(falta prueba en `tests/security/` para el cambio en `security/` —la baja de
`legacy_routes.py` sí tiene su prueba, pero `qa.py` no distingue eliminación de omisión— y
`frontend/node_modules` no instalado en este worktree).

**Lo que hay que saber.**
- **Este worktree no traía `backend/.venv`.** Lo creé desde cero
  (`python -m venv .venv` + `pip install -r requirements.txt -r requirements-dev.txt`) y
  faltaba `msal` en el entorno hasta instalarlo. Cada worktree nuevo necesita este paso;
  no es compartido entre `mako`, `main` y el checkout original.
- **No toqué las variables `GEMINI_*` de análisis de documentos** (`GEMINI_API_KEY`,
  `GEMINI_MODEL`, `gemini_google_search_used`, `PersonResearchSource.gemini_web`, el
  `"gemini"` en `data_sources_used`, las funciones `_gemini_*` de
  `corporate_registry_context.py`). Son la integración real con la API de Gemini para
  análisis de documentos/búsqueda web, una capacidad distinta de la línea de síntesis de
  texto que ADR 0001 reemplazó por DeepSeek. Confundirlas sería revertir una decisión que
  nadie tomó.
- **La rama `FO` ya traía Sprint 0 resuelto** (commits `a3c45b6` y `b27d168`): 13 de 14
  tareas en `done`, seis ADRs y las especificaciones de S0.9/S0.11/S0.12 ya escritas. Quien
  retome S1.8, S1.9, S4.1 o S4.8 puede partir de esos documentos en
  `docs/architecture/decisions/` y `specs/proposals/` sin rehacerlos.

**Siguiente paso concreto.** S1.9 (modelo común de registro corporativo UK/US/EU), después
S1.8 (cliente HTTP europeo) — en ese orden porque S1.8 va a usar el modelo que define S1.9.

**Rama.** `FO` · **Estado.** review

---

### 2026-09-12 · Revisión del Sprint 0 · EQ (agente, segunda sesión)

**Hecho.** Revisión de las 14 tareas de Sprint 0 en `review` (commit `a3c45b6`), contra el
código real, no contra lo que las ADRs dicen de sí mismas. Reporte completo en
`specs/reports/sprint0-verificacion.md`.

- **13 tareas → `done`**: S0.1, S0.2, S0.4 a S0.14. ADR 0001 verificada línea por línea contra
  el código y exacta. Argumento de SSE (ADR 0006) correcto: `new WebSocket()` no admite headers,
  por eso SSE con `Authorization: Bearer` es la elección sensata.
- **S0.15 → vuelve a `pending`**: su criterio exige acuerdo POR ESCRITO con el docente guía.
  Registrar el riesgo R1 no es acordarlo. No delegable a un agente.
- **ADR 0002 corregida**: precio de GPT-5.6 Luna no coincidía con la Guía de Fase 1 (0,20/1,20
  USD por millón). Se corrigió para no divergir del documento comprometido ante la comisión.
- **Cuatro hallazgos anotados** en las tareas que los heredan (no bloquean Sprint 0, pero hay
  que resolverlos al llegar a esas tareas):
  - **S2.4**: ADR 0003 menciona `agents_skipped`, columna que no existe en `models.py`
  - **S5.6**: ADR 0005 asume `ENCRYPTION_SECRET`, variable que no existe en el proyecto
  - **S4.10**: `Migracion.md:821-824` ya diseña campos de auditoría, nadie lo usó como base
  - **S4.3**: el más importante — el trigger de facturación (`dossier_data->>'billing'`) que
    `dossier_routes.py:91` menciona en un comentario **no aparece en ningún esquema
    versionado** (`Migracion.md`, `schema_patches.py`, `docs/sql/`). O vive solo en la base de
    producción fuera de control de versiones, o el comentario está obsoleto. Debe resolverse
    ANTES de empezar S4.3, no al llegar a ella: si se migra el contrato de `dossier_data` sin
    saber dónde vive ese trigger, el descuento de créditos puede romperse en silencio.

**Sin terminar.** S0.15 sigue pendiente de una reunión real con el docente guía. S0.3 (línea
base de deuda técnica) sigue en `pending`: sin ella, Sprint 0 no cierra del todo aunque el resto
esté en verde.

**Lo que hay que saber.** El patrón de esta sesión es el que vale para todo el proyecto: una
ADR bien escrita y bien argumentada puede aun así citar algo que no existe en el código. Verificar
contra el repositorio, no contra la prosa del documento, es lo que la fase 5 de SDD existe para
hacer. Ninguno de los cuatro hallazgos invalida las decisiones tomadas; todos son "falta
conectar esto antes de construir sobre ello".

**Siguiente paso concreto.** Agendar la reunión de S0.15. En paralelo, Sprint 1 ya puede
arrancar: S1.1 (migraciones Alembic) y S1.8 (cliente HTTP de la fuente europea, que no depende
de S0.15).

**Rama.** `FO` · **Estado.** listo para commit

### 2026-09-09 · Sprint 0 Diagnóstico, ADRs y Especificaciones · FO (agente)

**Hecho.** Completado el paquete completo de decisiones arquitectónicas y especificaciones del Sprint 0:
- Seis decisiones obligatorias del Sprint 0 (ADR 0001 a 0006) en `docs/architecture/decisions/`:
  * ADR 0001: Línea canónica DeepSeek; deprecación del shim Gemini y ruta monolítica OpenAI (S0.4).
  * ADR 0002: Modelo DeepSeek-V3 para síntesis con validación Pydantic estricta (S0.5).
  * ADR 0003: Fuente europea oficial abierta (Francia API Recherche d'entreprises y Alemania Handelsregister) cerrando el riesgo R2 (S0.6).
  * ADR 0004: Proveedor de noticias GDELT DOC 2.0 con filtro de homónimos y fallback NewsAPI (S0.7).
  * ADR 0005: Despacho de correo SMTP aiosmtplib + delegación OAuth Microsoft/Google (S0.8).
  * ADR 0006: Protocolo Server-Sent Events (SSE) para estados progresivos en tiempo real (S0.11).
- Especificaciones de arquitectura y propuestas SDD en `specs/proposals/`:
  * S0.9: Esquema JSON estricto del dossier ejecutivo con citas de fuente por afirmación.
  * S0.11: Contrato de eventos progresivos SSE y reanudación por `Last-Event-ID`.
  * S0.12: Arquitectura del orquestador LangGraph con ramas paralelas UK, US, EU y Noticias.
- Estrategia de migración de datos (`docs/architecture/estrategia-migracion-modelo-datos.md`, S0.10) preservando la clave `billing` para el trigger de créditos en PostgreSQL.
- Inventario completo de módulos (`docs/architecture/inventario-modulos.md`, S0.1) y criterios de aceptación formales por brecha (`docs/architecture/criterios-aceptacion-brechas.md`, S0.13).
- Creada la rama de desarrollo `FO`.

**Sin terminar.** Revisión por un segundo integrante del equipo (DG o FD) para pasar tareas a `done`. Quedan pendientes en Sprint 0 las mediciones de calidad de S0.3 (FD).

**Lo que hay que saber.**
- **Preservación del trigger de facturación:** Al migrar `dossier_data` a JSON estructurado (S4.3), la clave `'billing'` en la raíz del objeto JSONB no debe moverse; el trigger de PostgreSQL depende de `dossier_data->>'billing' != 'none'`.
- **Mitigación del riesgo R2:** La API francesa de `data.gouv.fr` no exige API key obligatoria y entrega JSON limpio con directores y SIREN/SIRET, lo que permite implementar el cliente en S1.8 inmediatamente sin barreras contractuales.
- **SSE vs WebSockets:** SSE evita la complejidad de mantener sockets stateful en Render y simplifica el paso del JWT en la cabecera `Authorization`.

**Siguiente paso concreto.** Revisión por segundo integrante. En Sprint 1: implementar S1.1 (migraciones Alembic) y S1.8 (cliente HTTP de la fuente europea).

**Rama.** `FO` · **Estado.** review

---

### 2026-09-07 · SDD y TDD · EQ (agente)

**Hecho.** Infraestructura de pruebas en las tres capas y la política que la gobierna.

- `docs/dev/testing-policy.md` — qué prueba exige cada tipo de cambio, incluida la eliminación
- `docs/dev/sdd-workflow.md` y `specs/` — especificación antes de codificar
- Backend: categorías automáticas por carpeta, `conftest.py` que apaga los trabajadores y
  bloquea la red, carpetas `stress/` y `security/` con plantillas vivas
- Frontend: Vitest configurado desde cero. **No había ningún runner de pruebas**
- `scripts/qa.py` — un comando antes de commit y push, que bloquea si cambias código sin pruebas
- `scripts/install-hooks.py` — ganchos pre-commit y pre-push

Verificado ejecutando: backend 49 en verde y 13 en espera de su tarea; frontend 14 en verde.

**Sin terminar.** Los ganchos **no están instalados**: el repositorio es un worktree y los ganchos
se comparten con los demás. Se dejó la decisión al equipo. Instalar con
`python scripts/install-hooks.py`.

**Lo que hay que saber.**
- **`npm run lint` da 21 errores y 6 avisos en 16 archivos**, todos preexistentes. Nadie los veía
  porque no hay CI. El más repetido es `react-hooks/set-state-in-effect`. Está en
  `PreferencesProvider.tsx:100`, que es **justo el archivo que S5.1 y S5.2 van a reescribir**:
  conviene corregirlo antes de esa migración, no después. Detalle en `fix_plan.md`.
- **Las pruebas de estrés no necesitan laboratorio.** Volumen, concurrencia y degradación se
  responden con pytest normal y corren en cada PR. La carga HTTP real ya existía en
  `scripts/load/` con k6 y sigue siendo manual.
- **k6 ya estaba en el repositorio** con dos escenarios reales (dedup async, límite de créditos).
  Se descartó añadir Locust por eso. Si escribes una prueba de estrés, mira primero si su
  escenario ya está en k6.
- **Cuidado al fijar variables de entorno en `conftest.py`.** Poner `DOSSIER_CHARGE_CREDITS=0`
  dejó en verde cuatro pruebas de `test_credit_policy.py` que precisamente verifican el cobro.
  Apagar una funcionalidad en el conftest puede volver verdes pruebas que no prueban nada.
- **Las pruebas con `skip` no son relleno.** Cada una nombra su tarea (S2.4, S5.8, S6.5…) y ya
  dice qué criterio debe cumplir. Al implementar esa tarea, se quita el `skip` y la prueba está
  escrita. Es TDD a escala de sprint.

**Siguiente paso concreto.** Decidir si se instalan los ganchos. Después, **S0.3** ya es más
barata: el entorno está montado en `backend/.venv` y la suite corre; falta medir cobertura y
ejecutar `pip-audit` y `npm audit`.

**Rama.** —  · **Estado.** pendiente de revisión

---

### 2026-09-07 · Harness inicial · EQ (agente)

**Hecho.** Estructura de harness creada: `AGENTS.md` como índice, `.harness/` con contexto,
protocolo de coordinación, plan de correcciones, log y `feature_list.json` con las 77 tareas
del plan enlazadas a sus tarjetas de Trello. Añadido `next.py` para consultar qué está
disponible. Creada la estructura `docs/architecture/`, `docs/security/` y
`docs/exec-plans/`.

**Sin terminar.** Nada de esta sesión. El harness está completo y usable.

**Lo que hay que saber.**
- Los documentos heredados de `docs/` (estructura, postgresql, sec_edgar, render-deploy,
  vercel-frontend, langgraph-dossier, auth-app, calendario-oauth-operaciones) **no se movieron**.
  `AGENTS.md` los indexa donde están. Si alguien reorganiza `docs/`, hay que actualizar el índice.
- `feature_list.json` es la fuente de verdad del estado. Trello es el espejo para las personas.
  Si divergen, gana el JSON: es el que los agentes leen.
- El tablero Trello vive en el espacio de trabajo personal de Felipe Orellana, no en el del
  equipo. El tablero original `Bc70DcAL` está en un espacio ajeno y el conector no lo alcanza.

**Siguiente paso concreto.** Arrancar **S0.6** (evaluación de la fuente europea). Es la
dependencia externa de plazo menos controlable y su fecha ya está adelantada a la semana 3.
En paralelo, **S0.3** para tener por fin números reales de deuda técnica.

**Rama.** —  · **Estado.** done

---

### 2026-09-07 · Auditoría y plan de trabajo · EQ (agente)

**Hecho.** Auditoría estática del repositorio contra la Guía de Fase 1. Confirmadas las cinco
brechas del alcance firme, ninguna implementada. Cuantificada la deuda técnica. Producido el
Plan de Trabajo Detallado (23 páginas) y cargado el backlog completo en Trello: 14 listas,
86 tarjetas.

**Sin terminar.** La migración del backlog al tablero del equipo `Bc70DcAL` quedó pendiente:
está en un espacio de trabajo ajeno y el conector de Trello no lo alcanza. Se creó un tablero
nuevo en el espacio personal como alternativa.

**Lo que hay que saber.**
- **La suite de pruebas nunca se ejecutó.** El entorno virtual del backend no estaba instalado
  (`No module named pytest`). Todos los conteos del plan son estáticos: 40 pruebas *declaradas*,
  no en verde. Cobertura y vulnerabilidades siguen sin medir. Es la tarea S0.3.
- **El avance ponderado da 45-50 %, no 55-60 %** como estima la Guía. La diferencia está en
  calidad e infraestructura de entrega, no en capacidades funcionales. No cambia el alcance,
  sí el énfasis: por eso el Sprint 1 se trata como bloqueante.
- **Las semanas 16 y 17 caen sobre el receso de fin de año** (21-12 al 03-01). Es el Sprint 6
  completo y el arranque del Sprint 7. Las tareas de seguridad ya se adelantaron a la semana 15,
  pero el calendario debe acordarse con el docente guía (S0.15).
- **El Sprint 4 concentra nueve de sus diez tareas en un solo responsable**, y el Sprint 5
  depende entero de él. Es el punto más frágil de la planificación.

**Siguiente paso concreto.** Sprint 0, tareas S0.1 a S0.15. Prioridad de arranque: S0.6 y S0.3.

**Rama.** —  · **Estado.** done

---

## Convención

Un identificador de sesión útil distingue quién trabajó: `FO`, `DG`, `FD` para personas;
`FO (agente)` cuando fue un agente actuando sobre ese frente. Si dos agentes trabajan a la vez,
añade una letra: `FO (agente A)`.
