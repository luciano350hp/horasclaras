# HorasClaras

Sistema de gestión de horas y tarifas para profesionales freelance (profesoras de idiomas y traductoras): registra clientes, horas y trabajos de traducción, y calcula cuánto cobrar por mes.

**TP de IA Engineering (Cohorte 2, UNLa)** — Luciano Napoleone.

Construido con un entorno de contexto para el agente (reglas en `AGENTS.md`, skills, agentes y MCP) y con **OpenSpec** para las especificaciones de cada caso de uso (`openspec/`). La arquitectura, la seguridad y las decisiones de diseño están documentadas más abajo; el proceso completo, en [`docs/bitacora/PROCESO.md`](docs/bitacora/PROCESO.md).

## Cómo leer este README (de menos a más profundo)

Pensado para arrancar rápido y profundizar de a poco:

| Nivel | Qué encontrás | Dónde |
|---|---|---|
| 1. Arranque | Levantar la API y el frontend en pocos minutos | [`INICIO_RAPIDO.md`](INICIO_RAPIDO.md) |
| 2. En simple | Qué hace cada pantalla, sin jerga técnica | [`docs/DOCUMENTACION.md`](docs/DOCUMENTACION.md) |
| 3. Técnico | Arquitectura, seguridad, API y tests | este README |
| 4. Proceso | Cómo se construyó con IA: SDD, MCP y decisiones | *AI Engineering* (más abajo) + [`docs/bitacora/PROCESO.md`](docs/bitacora/PROCESO.md) |

> 🚀 Apurado: [`INICIO_RAPIDO.md`](INICIO_RAPIDO.md) · 📘 En simple: [`docs/DOCUMENTACION.md`](docs/DOCUMENTACION.md)

## Casos de uso

| CU | Descripción | Estado |
|---|---|---|
| CU-01 | Registro / login | **implementado** (back + front) |
| CU-02 | Alta de cliente | **implementado** (back + front) |
| CU-03 | Registro de horas | **implementado** (back + front, spec primero) |
| CU-04 | Trabajo de traducción (palabras totales / repetidas) | **implementado** (back + front) |
| CU-05 | Horas no facturables | **implementado** (back + front) |
| CU-06 | Cálculo del monto por cliente y mes | **implementado** (back + front) |
| CU-07 | Tarifario PDF | **implementado** (back + front) |
| CU-08 | Dashboard mensual | **implementado** (back + front) |
| CU-09 | Lista de espera | **implementado** (back + front) |
| CU-10 | Asistente virtual (chatbot) | **implementado** (back + front) |
| CU-11 | Presupuesto de traducción (pegar texto → conteo, repetidas y precio) | **implementado** (back + front, spec primero) |

### Reglas de dominio

- Dos tipos de cobro: `hora` (clases) y `palabra` (traducciones).
- Máximo 10 clientes. La tarifa debe ser mayor a 0.
- `descuento_repeticion`: porcentaje 0..100 (por defecto 50) sobre las palabras **repetidas**, no sobre el total.
- Horas: solo para clientes `hora`; minutos enteros > 0; tipo `facturable` o `planificacion` (esta última **nunca se cobra**).
- Monto por hora = (minutos facturables / 60) × tarifa.
- Monto por palabra = (totales − repetidas) × tarifa + repetidas × tarifa × (1 − descuento/100).
- Los cálculos se hacen por cliente y por mes (formato `YYYY-MM`).
- Se usa `Decimal`, nunca `float`. En JSON los decimales viajan como string (`"0.12"`).
- El PDF del tarifario se calcula al momento; no se guarda.

## Arranque rápido

Backend (desde la raíz del proyecto):

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Docs interactivas de la API en http://127.0.0.1:8000/docs

### Frontend (React + Vite)

En otra terminal:

```powershell
cd frontend
npm install
npm run dev
```

Abrir http://localhost:5173 (el backend tiene que estar corriendo en el puerto 8000). Pantallas: login/registro, dashboard, clientes, horas, traducciones, cobro del mes, tarifario PDF, lista de espera y asistente.

## Arquitectura

Cinco capas con dependencia en una sola dirección. Cada capa le habla únicamente a la siguiente:

```
controller  ->  service  ->  repository  ->  entity (SQLAlchemy)
     \           |            |
     +-----------+-----------+--> dto (Pydantic, entra y sale por controller/service)
```

| Capa | Responsabilidad | Ejemplo |
|---|---|---|
| `controllers/` | Solo HTTP. Router FastAPI, `response_model`, `Depends(get_db)`. Cero lógica de negocio, cero SQL. | `cliente_controller.py` define `POST /api/clientes/` |
| `services/` | Reglas de negocio y validación. Lanza `HTTPException` (404, 409, 422). Devuelve DTOs, no entidades. | "No más de 10 clientes", "nombre repetido da 409" |
| `repositories/` | CRUD con SQLAlchemy. Recibe `db` como primer argumento. `commit()`/`refresh()` van acá. Nunca lanza `HTTPException`. | `cliente_repository.py` |
| `entities/` | Únicamente el modelo ORM (`Mapped`, `mapped_column`, `CheckConstraint`). Un archivo por entidad. | `cliente.py`: nombre, tipo, tarifa, descuento |
| `dtos/` | Pydantic v2. `XCreate`, `XUpdate`, `XRead` (`from_attributes=True`). Definen qué entra y qué sale. | `ClienteCreate`, `ClienteRead` |
| `core/` | Configuración, conexión a la base y autenticación. | `config.py`, `database.py`, `security.py` |

**Regla dura:** la entidad no sale de la capa repository. El controller nunca toca `db` directamente. Si hace falta una consulta nueva, va en el repository; si hace falta una regla nueva, va en el service.

```
app/
├── main.py                 # app FastAPI, lifespan, routers
├── core/
│   ├── config.py           # settings desde .env
│   ├── database.py         # engine, SessionLocal, Base, get_db
│   └── security.py         # dependencia usuario_actual (Bearer token)
├── entities/               # modelos ORM
├── dtos/                   # schemas Pydantic
├── repositories/           # CRUD SQLAlchemy
├── services/               # reglas de negocio
└── controllers/            # routers HTTP
tests/                      # suite de pytest
openspec/                   # specs (SDD)
```

## Autenticación y seguridad

Cada cuenta ve y modifica **solo sus propios datos**. La API usa tokens Bearer y una dependencia `usuario_actual` (`app/core/security.py`) que resuelve el dueño en cada endpoint de negocio.

| Aspecto | Cómo está resuelto |
|---|---|
| Endpoints de negocio | Todos usan `Depends(usuario_actual)`. Sin token válido responden **401**. |
| Aislamiento por usuario | `Cliente`, `Hora`, `Traduccion` y `MensajeChat` tienen `usuario_id`. Cada consulta filtra por dueño; un id ajeno responde **404**. |
| Cambio de contraseña | `POST /api/auth/reset-password` exige `password_actual` y `password_nueva`. Sin la actual, **401**. |
| Clave secreta | `SECRET_KEY` no tiene default en el código. En `ENTORNO=produccion` es obligatoria; en desarrollo se genera una efímera por proceso. |
| CORS | Sale de `CORS_ORIGINS` en `.env`. Por defecto, solo el frontend local (`localhost:5173` y `127.0.0.1:5173`). |
| Datos personales | La lista de espera solo permite el alta pública (`POST /api/waitlist`); no expone emails de terceros. |
| Chat | El historial se guarda y se lee por `usuario_id`; el endpoint exige token. |

**Alcance actual:** no hay recuperación de contraseña por email (se exige la actual), el token es stateless (sin revocación individual ni refresh tokens), no hay roles ni panel de administración, SQLite es un archivo único, y el asistente responde sobre `knowledge/` (no consulta tus clientes ni cobros).

Las garantías de seguridad están cubiertas por `tests/test_seguridad.py`: 401 sin token, aislamiento entre dos usuarios, máximo de clientes por usuario y `SECRET_KEY` sin default predecible.

## Stack y tecnologías

### Backend (`app/`)

Python 3.11+ (probado en 3.14) · FastAPI · SQLAlchemy 2.0 · SQLite · Pydantic v2 · pytest

| Tecnología | Para qué se usa |
|---|---|
| **Python 3.11+** | Lenguaje del servidor. `pyproject.toml` declara `requires-python = ">=3.11"`; la suite y la demo se probaron con 3.14 en Windows. |
| **FastAPI** | Framework web. Define las rutas HTTP (`/api/...`), valida los pedidos y genera sola la documentación interactiva en `/docs`. |
| **SQLAlchemy 2.0** | ORM: permite trabajar con clases de Python (entidades) en vez de escribir SQL a mano. Fijada en `>=2.0,<2.1` por un problema de Windows (ver *Iteraciones y problemas resueltos*). |
| **SQLite** | Base de datos en un único archivo (`horasclaras.db`), sin servidor aparte. Guarda clientes, horas, traducciones, usuarios, lista de espera y mensajes del chat. |
| **Pydantic v2** | Define los DTO: qué datos entran y salen de cada endpoint y cómo se validan. También lee la configuración del `.env`. |
| **ReportLab** | Genera el tarifario en PDF. |
| **pytest** | Pruebas automáticas de cada caso de uso (caso feliz y errores 401, 404, 409 y 422). |

### Frontend (`frontend/`)

React 18 · Vite 5 · JavaScript

| Tecnología | Para qué se usa |
|---|---|
| **React 18** | Librería para armar las pantallas como componentes. Hay una pantalla por caso de uso en `src/pages/` y la navegación por pestañas está en `App.jsx`. |
| **Vite 5** | Herramienta de desarrollo: levanta el servidor local (`npm run dev`, puerto 5173) y arma la versión final (`npm run build`). |
| **`src/api.js`** | Único archivo que le habla al backend con `fetch`. Las pantallas no llaman a la API directamente. |
| **`src/styles.css`** | Todos los estilos, con variables CSS. No usa librerías de estilos. |

El frontend solo muestra datos y manda formularios: las reglas de negocio (límite de clientes, cálculo de montos) viven en el backend.

### Asistente virtual (CU-10)

LangChain · Groq · Chroma · fastembed. El detalle está en la sección *Asistente virtual (CU-10)* más abajo.

### Trabajo con IA

OpenCode · `AGENTS.md` · agentes y skills propios · OpenSpec (SDD) · MCP (filesystem, context7 y engram). El detalle está en *AI Engineering (cómo se construyó)*.

## Asistente virtual (CU-10)

RAG con **LangChain + Groq + Chroma** (base vectorial). Los documentos de `knowledge/*.md` se parten en fragmentos, se indexan en Chroma (`data/chroma`, se crea sola en la primera pregunta) y, por cada pregunta, se recuperan los 4 fragmentos más parecidos y se le pasan a Groq como contexto. El historial se guarda en SQLite por `conversation_id`.

Para activarlo hace falta una clave gratis de https://console.groq.com. Se pone en `.env` (nunca se sube):

```
GROQ_API_KEY=tu_clave
GROQ_MODEL=openai/gpt-oss-20b
```

Embeddings: `fastembed` (modelo multilingüe local, se descarga la primera vez). Si no se puede descargar, usa un plan B local por hash (`EMBEDDINGS_BACKEND=hash` fuerza ese modo). Sin `GROQ_API_KEY` el endpoint responde 503 con un mensaje claro. Los tests usan un LLM falso, así que no gastan cuota.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest
```

La suite monta una base SQLite en memoria (`StaticPool`) y sobreescribe `get_db` vía `app.dependency_overrides`, por lo que **no toca `horasclaras.db`**.

Estado actual verificado: **105 passed**. El fixture `client` de `tests/conftest.py` registra y loguea un usuario de prueba; `client_anon` queda sin token para testear los 401 y el flujo de autenticación.

## Configuración

Copiar `.env.example` a `.env`. Lo lee pydantic-settings (`app/core/config.py`). `.env` está en `.gitignore`; `.env.example` es la plantilla.

| Variable | Para qué sirve | Si falta |
|---|---|---|
| `DATABASE_URL` | Dónde vive la base. | `horasclaras.db` en la raíz del proyecto. El path se resuelve absoluto desde el archivo de config, no desde el cwd. |
| `ENTORNO` | `desarrollo` (por defecto) o `produccion`. | `desarrollo`. |
| `SECRET_KEY` | Firma los tokens de login. Generala con `python -c "import secrets; print(secrets.token_urlsafe(48))"`. | En desarrollo se genera una **efímera por proceso** (los tokens se invalidan al reiniciar). En `produccion` la app **no arranca**. |
| `CORS_ORIGINS` | Orígenes permitidos, separados por coma. | `http://localhost:5173,http://127.0.0.1:5173`. |
| `GROQ_API_KEY` | Clave del asistente (gratis en console.groq.com). | El endpoint de chat responde 503; el resto anda. |
| `GROQ_MODEL` | Modelo de Groq. | `openai/gpt-oss-20b`. |
| `EMBEDDINGS_BACKEND` | `fastembed` (local, descarga la primera vez) o `hash` (sin descargas). | `fastembed`, con fallback a `hash`. |

```env
DATABASE_URL=sqlite:///./horasclaras.db
ENTORNO=desarrollo
SECRET_KEY=
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

> ⚠️ **Schema de la base:** el esquema incluye `usuario_id` en clientes, horas, traducciones y chat. `Base.metadata.create_all` crea las tablas si faltan, pero **no altera** una tabla existente. Si venís de una versión anterior, renombrá tu `horasclaras.db` (por ejemplo a `horasclaras.db.bak`) y dejá que se recree al arrancar.

## API

Todos los endpoints de negocio requieren `Authorization: Bearer <token>`, que se obtiene en `POST /api/auth/login`. Sin token válido responden **401**. Los únicos endpoints públicos son `/health`, `/api/auth/*` y el alta de la lista de espera.

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/health` | No | Estado del servicio |
| GET | `/api/clientes/` | Sí | Listar **tus** clientes (`skip`, `limit`) |
| POST | `/api/clientes/` | Sí | Crear cliente |
| GET | `/api/clientes/{id}` | Sí | Obtener cliente (ajeno → 404) |
| PATCH | `/api/clientes/{id}` | Sí | Actualizar campos parciales |
| DELETE | `/api/clientes/{id}` | Sí | Eliminar cliente |
| GET | `/api/horas/` | Sí | Listar horas (filtro opcional `cliente_id`) |
| POST | `/api/horas/` | Sí | Registrar una hora |
| GET | `/api/horas/{id}` | Sí | Obtener una hora |
| DELETE | `/api/horas/{id}` | Sí | Eliminar una hora |
| GET/POST | `/api/traducciones/` | Sí | Listar / registrar un trabajo de traducción |
| GET/DELETE | `/api/traducciones/{id}` | Sí | Obtener / eliminar |
| POST | `/api/presupuestos` | Sí | Presupuesto de un texto pegado (`texto`, `cliente_id`); no guarda nada |
| GET | `/api/calculos/{YYYY-MM}` | Sí | Monto por cliente del mes (`cliente_id` opcional) |
| GET | `/api/dashboard/{YYYY-MM}` | Sí | Totales y ranking del mes |
| GET | `/api/tarifario/pdf` | Sí | Tu tarifario en PDF (se genera al vuelo, no se guarda) |
| POST | `/api/waitlist` | No | Alta pública en la lista de espera (409 si el email ya existe) |
| POST | `/api/auth/registro` | No | Crear cuenta |
| POST | `/api/auth/login` | No | Obtener token (`access_token`) |
| POST | `/api/auth/reset-password` | No | Cambiar contraseña: `email`, `password_actual`, `password_nueva` |
| GET | `/api/auth/me` | Sí | Usuario del token |
| POST | `/api/chat` | Sí | Preguntarle al asistente (`mensaje`, `conversation_id` opcional) |
| GET | `/api/chat/{conversation_id}` | Sí | Historial de **tu** conversación |

```json
{
  "nombre": "Escuela Norte",
  "tipo": "hora",
  "tarifa": "25.00",
  "descuento_repeticion": "5.00"
}
```

`tipo` es `hora` o `palabra`. `tarifa` es el precio por unidad. `descuento_repeticion` es un porcentaje entre 0 y 100 aplicado a las palabras repetidas.

Errores: `401` sin token válido, `404` recurso inexistente, `409` nombre duplicado, `422` datos inválidos (incluye registrar una hora para un cliente que no es de tipo `hora`).

---

# Instalación desde cero (Windows / PowerShell)

```powershell
git clone https://github.com/luciano350hp/horasclaras.git
cd horasclaras
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Si PowerShell no deja activar el venv: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y reintentar.

---

# AI Engineering (cómo se construyó)

> 📊 **Bitácora del proceso:** [`docs/bitacora/PROCESO.md`](docs/bitacora/PROCESO.md). Reúne la evidencia del desarrollo: 10 sesiones de OpenCode (1.647 mensajes), 50 prompts registrados y 13 commits con trailer `Co-Authored-By: Claude Sonnet 5.5`, verificable con `git log`.

## Esquema de trabajo

Esta sección documenta el **setup del agente**: cómo se pensó y se armó para construir el proyecto. Se apoya en tres piezas que se complementan: **reglas de contexto (`AGENTS.md`) + skills + SDD con OpenSpec**.

```
Plan  ->  specs  ->  Build  ->  pytest  ->  revisor  ->  aprobar / archivar
(propone) (SDD)     (código)   (verifica)  (audita)     (loop si falla)
```

Cada caso de uso tiene sus artefactos en `openspec/changes/` (proposal, spec, design y tasks). CU-03 (registro de horas) y CU-11 (presupuesto de traducción) se desarrollaron con el flujo **spec-first**: primero la spec, después el código. El detalle cronológico completo está en la bitácora.

## Herramientas

- **OpenCode** como agente de terminal (modos Plan y Build, se alternan con Tab). **10 sesiones** del proyecto, **1.647 mensajes** según la base local de OpenCode (fuera del repo).
- **Claude (Sonnet 5.5)** para programación asistida. **13 commits** llevan el trailer `Co-Authored-By: Claude Sonnet 5.5`, verificable con `git log`.
- **OpenSpec** para SDD (Spec-Driven Development), integrado a OpenCode.
- **Git / GitHub** para el control de versiones y la entrega.

## Contexto del agente

- **`AGENTS.md`**: stack con versiones exactas, arquitectura de 5 capas, convenciones de nombres, reglas anti-alucinación y reglas de dominio. Es lo primero que se carga en cada conversación.
- **Skills** (`.opencode/skills/`): se cargan solas según la descripción, cuando el pedido las necesita.
  - `crear-caso-de-uso`: el orden de capas y tests para agregar un CU.
  - `reglas-tarifas`: las fórmulas de cobro por hora y por palabra.
- **Agente `revisor`** (`.opencode/agents/revisor.md`): solo lectura (`permission: {edit: deny, bash: deny}`). Audita acoplamiento, tipos, uso de `Decimal` y cobertura de tests.
- **Agente `backend`** (`.opencode/agents/backend.md`): especializado en el backend (`app/`). Sigue la arquitectura de 5 capas, SQLAlchemy 2.0.x, Pydantic v2 y las reglas de `AGENTS.md`.
- **Agente `frontend`** (`.opencode/agents/frontend.md`): especializado en el frontend **React + Vite**. Consume la API y respeta que las reglas de negocio viven en el backend.
- **`.aisignore`** y **`.gitignore`**: firewall de contexto. Excluyen `.env`, `.venv`, bases `*.db`, `node_modules` y caches, para que nunca se indexen ni se suban.

## MCP configurados (`opencode.json`)

| Servidor | Tipo | Rol en el desarrollo |
|---|---|---|
| `filesystem` | Interno (local, vía `cmd /c npx`) | Leer y escribir **solo dentro** de la carpeta del proyecto. La ruta se pasa como `"."` y el servidor corre con `cwd: "."`, así funciona en cualquier clon sin editar el `opencode.json` |
| `engram` | Interno (local) | Memoria persistente entre sesiones: recuperar decisiones y contexto sin releer el repo |
| `context7` | **Externo** (remoto, `https://mcp.context7.com/mcp`) | Consultar documentación actualizada de FastAPI, SQLAlchemy y Pydantic para no usar APIs obsoletas |

Mínimo exigido: 2 servidores, al menos 1 externo. **Cumplido** (3 servidores en el proyecto, 1 externo).

## Metodología (SDD con OpenSpec)

1. Se define el caso de uso con el CLI de OpenSpec: `openspec new change "<id>"`.
2. Se generan los artifacts del cambio:
   - `proposal.md` — qué se hace y por qué.
   - `specs/<capacidad>/spec.md` — requisitos con escenarios *cuando… entonces…* (`SHALL` / `MUST`).
   - `design.md` — decisiones técnicas y alternativas descartadas.
   - `tasks.md` — pasos con su forma de verificación.
3. Se valida la spec contra su formato: `openspec validate --changes "<id>" --strict`.
4. **Modo Build**: se implementan las 5 capas y se corre `pytest` mostrando la salida real.
5. **`@revisor`** audita el cambio. Si hay problemas, se vuelve a Plan (loop de autocorrección).
6. Se aprueba y se archiva el cambio en `openspec/changes/archive/`.

Las specs se escriben en español, pero los encabezados estructurales y las palabras clave (`SHALL`, `MUST`, `WHEN`, `THEN`) van en inglés, que es el idioma en el que OpenSpec las interpreta.

## Prompts clave

Patrón que se usó para cada caso de uso (prompts cortos, una tarea por vez):

- **Alta de cliente:** *"Implementá CU-02 siguiendo la skill `crear-caso-de-uso`: entidad, DTOs, repository, service, controller y tests. Antes revisá la spec en `openspec/`. Al terminar, corré pytest y pegame la salida real."*
- **Registro de horas:** *"CU-03: solo clientes de tipo `hora`; minutos enteros > 0; tipo `facturable` o `planificacion`. La validación del tipo de cliente va en el service y devuelve 422."*
- **Spec primero:** *"Generá el proposal y la spec de CU-03 con OpenSpec; no escribas código todavía."*
- **Auditoría:** *"@revisor auditá el último cambio."*

Los prompts y las decisiones quedan versionados dentro de cada cambio en `openspec/changes/`. El historial crudo de prompts de OpenCode vive en la máquina local (`~/.local/state/opencode/prompt-history.jsonl`, **50 prompts** registrados) y no se versiona para no filtrar datos personales.

## Iteraciones y problemas resueltos

- **SQLAlchemy 2.1 bloqueado por Windows Application Control:** un `.pyd` de la 2.1.x no carga (`ImportError: DLL load failed while importing _util_cy`). Se fijó `sqlalchemy>=2.0,<2.1` en `pyproject.toml` y `requirements.txt`. No se "arregla" actualizando.
- **Cálculo del descuento:** el `descuento_repeticion` aplica **solo a las palabras repetidas**, no al total de la factura (documentado en la skill `reglas-tarifas` y en `AGENTS.md`).
- **`npx` falla con `ENOENT` en Windows:** los MCP locales se lanzan con `["cmd","/c","npx", ...]` en vez de `["npx", ...]`.
- **Rutas de SQLite relativas al cwd:** arrancar uvicorn desde otra carpeta cambiaba la base. Se ancló el path absoluto al directorio del archivo de config.
- **Consumo de tokens:** prompts en inglés, una sesión nueva por caso de uso y compactación al pasar el 70 % de la ventana de contexto.
- **Loop de autocorrección:** en CU-03 el revisor detectó que la validación del tipo de cliente era una regla de negocio y se movió del controller al service.
- **Endurecimiento de seguridad:** autenticación Bearer en todos los endpoints de negocio, datos aislados por usuario, cambio de contraseña exigiendo la actual, `SECRET_KEY` por entorno y CORS configurable. `tests/test_seguridad.py` falla si alguna de esas protecciones se rompe. Ver la sección *Autenticación y seguridad*.

## Estructura de las instrucciones

| Archivo | Cuándo se carga | Para qué |
|---|---|---|
| `AGENTS.md` | Siempre, automático | Reglas generales, stack y arquitectura |
| `.opencode/skills/*/SKILL.md` | Solo cuando el pedido coincide con su descripción | Un procedimiento detallado (crear un CU, calcular tarifas) |
| `.opencode/agents/revisor.md` | Cuando se invoca | Un rol con permisos propios (solo lectura) |
| `opencode.json` | Al iniciar la sesión | Conexión a los servidores MCP |

## Qué quedó en el repo

```
AGENTS.md                     reglas del agente
opencode.json                 configuración de los MCP
.aisignore / .gitignore       firewall de contexto
.opencode/skills/             skills (crear-caso-de-uso, reglas-tarifas)
.opencode/agents/revisor.md   agente auditor de solo lectura
.opencode/commands/opsx-*     comandos de OpenSpec para OpenCode
openspec/                     specs, cambios y archivo (SDD)
```
