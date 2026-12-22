# Bitácora del proceso (evidencia)

Este documento resume el proceso real con el que se construyó HorasClaras. Se armó el **2026-12-09** a partir de cuatro fuentes verificables:

1. El historial de **git** del repositorio.
2. Las **sesiones locales de OpenCode** del proyecto (base `opencode.db`, fuera del repo).
3. El **historial de prompts** de OpenCode (`prompt-history.jsonl`).
4. Las **especificaciones** de `openspec/`.

> No es una reconstrucción idealizada: lo que no se puede probar, se aclara. Ver *Límites de esta evidencia* al final.

## Herramientas usadas

| Herramienta | Rol |
|---|---|
| **Claude (Sonnet 5.5)** | Programación asistida. 13 commits llevan el trailer `Co-Authored-By: Claude Sonnet 5.5`, verificable con `git log`. |
| **OpenCode** | Agente de terminal. 10 sesiones del proyecto, con modo Plan/Build, skills, agentes y MCP. |
| **OpenSpec** | Spec-Driven Development: proposal, spec, design y tasks por caso de uso. |
| **MCP filesystem** | Lectura/escritura acotada a la carpeta del proyecto. |
| **MCP context7** | Consulta de documentación actualizada de FastAPI, SQLAlchemy y Pydantic. |
| **MCP engram** | Memoria persistente entre sesiones (decisiones, hallazgos, pendientes). |
| **Git / GitHub** | Control de versiones y entrega. |

## Sesiones de OpenCode

| Fecha | Sesión | Mensajes |
|---|---|---|
| 2026-09-30 → 2026-10-25 | Revisión de proyecto | 647 |
| 2026-10-24 | Sesión corta de consulta | 2 |
| 2026-10-25 → 2026-12-06 | TP final con frontend y base | 736 |
| 2026-10-25 | Sesión corta | 14 |
| 2026-10-26 | Sesión corta | 4 |
| 2026-10-26 | Sesión corta | 3 |
| 2026-10-26 | Sesión corta | 8 |
| 2026-10-26 | Sesión corta | 17 |
| 2026-10-27 → 2026-10-28 | Sesión corta | 81 |
| 2026-12-03 → 2026-12-09 | Evaluación 7/10 de HorasClaras | 135 |
| **Total** | **10 sesiones** | **1.647 mensajes** |

Las sesiones crudas viven en la base local de OpenCode (`~/.local/share/opencode/opencode.db`), **fuera** del repositorio. No se versiona el JSON crudo para no filtrar datos personales ni claves. Se pueden exportar con:

```powershell
opencode session list
opencode session export <session-id> --sanitize
```

`--sanitize` redacta el texto; sirve para compartir, no para leer la conversación. Por eso esta bitácora es un resumen curado y no el volcado completo.

## Commits asistidos por Claude (13)

| Commit | Fecha | Tema |
|---|---|---|
| `3e237b9` | 2026-10-24 | CU-01, 04, 05, 06, 07, 08, 09 con frontend React |
| `aa0747b` | 2026-10-24 | CU-10: asistente virtual con LangChain, Groq y Chroma |
| `e85c183` | 2026-10-24 | Specs de todos los CU (retroactivas salvo CU-03) |
| `61e8407` | 2026-10-24 | `AGENTS.md` en jerarquía general + backend + frontend |
| `fd4bac4` | 2026-10-24 | Documentación completa en lenguaje simple |
| `7f9c859` | 2026-10-25 | El asistente no rompe la API si falta LangChain |
| `cab7dc2` | 2026-10-25 | `INICIO_RAPIDO.md` |
| `2c51055` | 2026-10-25 | Actualización de estado real (10/10 CU, 76 tests de ese momento) |
| `38bde4c` | 2026-10-27 | Rediseño visual del frontend |
| `98211cf` | 2026-10-28 | CU-11: presupuesto de traducción |
| `f43c89a` | 2026-10-29 | Horas mostradas en horas (backend en minutos) |
| `9da8800` | 2026-11-07 | README: tecnologías de backend, frontend, asistente e IA |
| `b1740a2` | 2026-12-09 | Seguridad: auth obligatoria, datos por usuario y README honesto |

Comando para verificarlo:

```powershell
git log --format="%h %ad %s || %(trailers:key=Co-Authored-By,valueonly)" --date=short
```

## Prompts clave (selección del historial local)

Textuales del historial de OpenCode, recortados:

- *"Explicame qué es MCP y cómo está cada carpeta."*
- *"¿Qué hace cada parte del código y cada MCP?"*
- *"Agregá el botón de recuperar contraseña, que tengo demo."*
- *"¿Cuántos usuarios hay con contraseña y cuál es la misma?"*
- *"Explicame en lenguaje coloquial los proposal, las skills y las diferencias con MCP."*
- *"¿Cómo se exporta una bitácora? Las sesiones están en OpenCode."*
- *"Arreglá el README con toda la devolución del profe, o arreglá la inseguridad."*

El historial local conserva **50 prompts**. No cubre todas las etapas: los prompts de la construcción inicial de varios CU no quedaron en ese archivo. Lo que sí quedó de esa etapa son los commits, las specs y los `design.md`.

## Metodología e iteraciones

### SDD: qué fue spec-first y qué fue retroactivo

- **Spec-first real:** CU-03 (registro de horas) y CU-11 (presupuesto de traducción).
- **Spec-first real (2026-12-16):** recuperación de contraseña, en `openspec/changes/2026-12-16-recuperacion-con-codigo/` (13/13 tareas, validación estricta OK).
- **Specs retroactivas:** CU-02 y CU-04 a CU-10. Se escribieron después del código, en el commit `e85c183` (*"especificaciones de todos los CU (retroactivas salvo CU-03)"*).

Esto está dicho de frente porque el README anterior daba a entender que todos los CU habían seguido el mismo flujo. No fue así.

### Loop de autocorrección

```
Plan -> specs -> Build -> pytest -> @revisor -> corregir -> aprobar / archivar
```

Ejemplos de error detectado y corregido:

| Problema | Corrección |
|---|---|
| La validación del tipo de cliente estaba en el controller | Se movió al service (regla de negocio) |
| El descuento por repetición se aplicaba al total | Se aplicó solo a las palabras repetidas |
| SQLAlchemy 2.1 no cargaba en Windows (`_util_cy`) | Se fijó `>=2.0,<2.1` |
| Fechas por defecto en UTC | Se pasaron a fecha local |
| CU-11 contaba frases repetidas | Se cambió a palabras repetidas (`eb959e9`) y se actualizó el cálculo |

### Decisiones de seguridad (2026-12-09)

La evaluación marcó fallas de seguridad. Se corrigieron en esta iteración:

- Autenticación obligatoria en todos los endpoints de negocio.
- `usuario_id` en clientes, horas, traducciones y chat, con filtrado por dueño.
- Cambio de contraseña exigiendo la contraseña actual. Quedó incompleto para quien olvida la clave; se completó el 2026-12-16 con recuperación por link (ver abajo).
- `SECRET_KEY` sin default fijo; obligatoria en producción.
- CORS configurable por `.env`.
- Se eliminó el listado público de emails de la lista de espera.

Los tests de `tests/test_seguridad.py` fallan si cualquiera de estas protecciones se rompe.

### Iteración 2026-12-16: recuperación real de contraseña

**Motivo:** el usuario marcó que exigir la contraseña vieja no era una recuperación. Si la persona la olvidaba, no había email, token ni código: quedaba afuera. El arreglo de seguridad del 2026-12-09 estaba bien contra el cambio solo con email, pero incompleto para la persona usuaria.

**Spec-first:** `openspec/changes/2026-12-16-recuperacion-con-codigo/` con proposal, delta de `auth`, design y tasks. Quedó en 13/13 y `openspec validate ... --strict` responde `Change '...' is valid`.

**Cambios reales:**

- Backend: entidad `tokens_recuperacion` (hash SHA-256, vencimiento, uso único), repository propio, `CorreoService` con SMTP SSL de stdlib, DTOs, métodos en `AuthService` y dos endpoints públicos: `POST /api/auth/recuperacion` y `POST /api/auth/recuperacion/confirmar`.
- Frontend: `api.recuperar` / `api.confirmarRecuperacion` y modos “recuperar” y “nueva-clave” en `Login.jsx`, leyendo `?recuperacion=` sin router nuevo.
- Configuración: `RECUPERACION_MINUTOS_VALIDEZ`, `FRONTEND_URL` y variables SMTP en `.env.example`. Sin SMTP en desarrollo el link se imprime en consola; en producción responde 503.
- Tests: `tests/test_recuperacion.py` (18 functions) y un test nuevo en `tests/test_seguridad.py` (8 functions / 19 casos). Antes había 105 tests; ahora 124.

**Evidencia real:**

```text
.\.venv\Scripts\python.exe -m pytest -q
........................................................................ [ 58%]
....................................................                     [100%]
124 passed in 29.88s

npm run build
✓ 43 modules transformed.
✓ built in 1.73s

openspec validate 2026-12-16-recuperacion-con-codigo --strict
Change '2026-12-16-recuperacion-con-codigo' is valid
```

**Estado git:** trabajo en la rama local `recuperacion-contrasena`, sin commit y sin push. Los documentos `.md`/`.epub` creados antes (devolución, auditoría, estado y resumen) siguen sin versionar.

**Lo que NO se hizo:** no se commiteó, no se pusheó, no se borró ni reescribió `docs/AUDITORIA_Y_DECISIONES.md` del repo público, no se configuró SMTP real y no se avanzó con las otras fases de la hoja de ruta.

## Límites de esta evidencia

- **No hay video ni capturas** de la aplicación en funcionamiento dentro del repo.
- Las sesiones crudas **no se versionan** (viven en la base local de OpenCode).
- El historial de prompts es **parcial**: cubre la etapa final y la evaluación, no toda la construcción.
- Las specs de la mayoría de los CU son **retroactivas**, como se explicó arriba.
- Algunos commits (`7eceef1`, `b2ad462`) **no** llevan trailer de Claude; no todo el código fue asistido por la misma herramienta.
