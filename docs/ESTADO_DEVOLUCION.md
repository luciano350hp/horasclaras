# Estado real del proyecto vs. devolución del docente

**Fecha:** 14/12/2026  
**Para:** Luciano  
**Objetivo:** responder con evidencia real (código + git) estas dudas: ¿qué dijo el profe?, ¿qué está hecho?, ¿qué falta?, ¿qué decisiones/errores hubo?

> Importante: este documento describe el estado del repo **hoy** (`main` = `origin/main` = `7f42719`). No inventa nada. Donde algo no está hecho, dice “no está hecho”.

---

## 1) ¿Qué dijo el profe? (devolución real)

Fuente: export de la sesión de corrección `session-698f5b97-6e6f-4904-a17a-2159c8636c20.md` (“Evaluación 7/10 de HorasClaras”, 3/12/2026 a 10/12/2026). Acá va el resumen fiel.

- **Nota final:** 7/10 (aprobado con observaciones).
- **1. Funcionalidad — 2/3.** Reconoce 11 CU declarados, 5 capas, reglas de dominio, 10 archivos de tests / 84 funciones (no pudo correr pytest). Marca: auth no aplicada a endpoints de negocio; reset de contraseña inseguro (solo email + contraseña nueva); secret key por defecto; CORS abierto; CU-05 débil como CU separado; no verificó end-to-end.
- **2. AI Engineering — 2/3.** Reconoce AGENTS.md, agentes, skills, OpenSpec. Marca: poca trazabilidad real de prompts; docs desincronizadas (Python 3.14 vs 3.11; “76 passed” vs 84 tests); MCP no portable/defectuoso; sin loops automáticos (CI/hooks).
- **3. README — 1/1.** Completo. Observa: faltan datos de equipo e inconsistencias de versión/cifras.
- **4. MCP — 0,5/1.** Declara los 3 (context7, filesystem, engram) y cumple el mínimo. Marca: filesystem con ruta hardcodeada de otra máquina; uso real poco demostrable; engram no documentado para instalar; MCP no integrado al runtime de la app.
- **5. Chatbot — 1,5/2.** Integrado con LangChain/RAG. Marca: solo responde docs estáticas (no consulta datos reales del usuario); depende de `GROQ_API_KEY`; endpoint de chat sin auth y sin dueño del historial; RAG básico.

**Lo que el profe pidió mejorar (textual en sentido):** proteger endpoints con auth, arreglar reset-password, quitar secret key por defecto, endurecer CORS, arreglar MCP para que sea reproducible, mostrar pytest real, y hacer el chatbot útil sobre los datos del usuario (autenticado y sin exponer datos ajenos).

---

## 2) La duda puntual: “¿el profe dijo que CU-05 no está?”

**Lo que dijo el profe (textual):**
> “CU-05 como CU separado es débil: \"Horas no facturables\" está implementado como el tipo planificacion dentro de horas/cálculo, no como un flujo independiente claramente diferenciable. Cumple la regla de negocio, pero su separación como caso de uso es discutible.”

**Traducción simple:**
- NO dijo “no existe nada de horas no facturables”.
- SÍ dijo: existe como **tipo `planificacion`** dentro de horas/cálculo, pero **no está como caso de uso/flujo separado y claro**.

**Estado real hoy en el código (verificado):**
- Sí existe el tipo `planificacion`: `app/entities/hora.py` define `FACTURABLE` y `PLANIFICACION`.
- Sí se registran por el CRUD normal de horas: `app/controllers/hora_controller.py` solo tiene listar/crear/obtener/eliminar (`/api/horas/`).
- No existe endpoint dedicado `GET /api/horas/no-facturables/{anio_mes}`.
- No existe pantalla propia “No facturables” en el frontend (`frontend/src/pages/` tiene Horas/Calculo/Dashboard/etc., pero no una pantalla dedicada a no facturables).
- No hay porcentaje de no facturables destacado como flujo propio de CU-05 en el dashboard.
- No hay change/spec propio de CU-05 en `openspec/changes/` (hay `2026-10-28-cu-11-presupuesto` y `archive/`).

**Conclusión honesta:** CU-05 está **parcial**. La regla de negocio está (las horas de planificación no se cobran). El CU como flujo separado (endpoint + pantalla + spec propia) **no está hecho**. Por eso Claude Code te dijo que no está: le faltan esas piezas.

---

## 3) Tabla punto por punto (hecho / parcial / pendiente)

| # | Punto (devolución / hoja de ruta) | Estado | Evidencia real |
|---|---|---|---|
| F1 | Endpoints de negocio exigen auth | **Hecho** | commit `b1740a2`; `app/core/security.py` (`usuario_actual`); controladores usan `Depends(usuario_actual)` (incluye chat) |
| F2 | Reset de contraseña seguro (pide contraseña actual) | **Hecho** | commit `b1740a2`; `tests/test_seguridad.py` (caso pass incorrecta -> 401) |
| F3 | Secret key sin default peligroso | **Hecho** | `app/core/config.py` (`secret_key`, `secret_key_efectiva`; falla en producción si falta) + test dedicado |
| F4 | CORS endurecido (no abierto a todo) | **Hecho** | `app/core/config.py` (`cors_origins`) / `app/main.py` usa config |
| F5 | CU-05 como flujo separado (endpoint + pantalla + spec) | **Parcial** | existe tipo `planificacion` y no se cobra; NO existe endpoint `/no-facturables`, NO pantalla propia, NO spec/change CU-05 |
| F6 | Evidencia real de pytest en el repo | **Pendiente** | no existe `docs/evidencia_pytest.txt`; la corrida real verificada hoy fue `105 passed in 24.88s` (local), pero no está guardada en el repo |
| A1 | Trazabilidad real de prompts/sesiones | **Pendiente** | no hay bitácora de sesiones exportadas en repo; existe `session-...md` local (2 MB) sin commitear |
| A4 | Docs sincronizadas (10 vs 11 CU, cifras) | **Parcial** | README menciona CU-11 y “105 passed”; PERO `docs/DOCUMENTACION.md` sigue diciendo “los 10 casos de uso” (líneas 7 y 32) y no incluye CU-11 |
| A6 | Loop automático (CI/hooks) | **Pendiente** | no existe `.github/workflows/tests.yml` ni hooks |
| R1 | Datos de equipo en README | **Pendiente** | README no dice “Trabajo individual” ni grupo/integrantes |
| R2 | Inconsistencias versión/cifras | **Parcial** | README ya dice “Python 3.11+ (probado en 3.14)” y “105 passed”; `pyproject.toml` dice `>=3.11` (coherente). Igual revisar resto de docs |
| M1 | Ruta hardcodeada MCP filesystem | **Hecho en config actual** | `opencode.json` actual usa `"."` y `cwd "."` (sin ruta `C:\Users\Napo...`). OJO: la devolución marcaba la ruta hardcodeada en el momento que evaluaron; hoy la config está cambiada |
| M2 | Evidencia concreta de uso de MCP (context7/engram/filesystem) | **Pendiente** | no existe `docs/evidencia_mcp.md` |
| M3 | Engram documentado (instalación/uso) | **Pendiente** | README no explica cómo instalar/arrancar Engram |
| C1 | Chatbot consulta datos reales del usuario (mis clientes / cobro / no facturables) | **Pendiente** | `chatbot_service.py` no tiene funciones controladas tipo `mis_clientes`/`mi_cobro`; responde sobre `knowledge/` |
| C2 | Chatbot sin depender sí o sí de GROQ para todo / manejo claro | **Parcial** | hay manejo de falta de `GROQ_API_KEY` (503) y fallback de embeddings; pero sigue dependiendo de GROQ para responder |
| C3 | Chat con auth y dueño de historial | **Hecho (desde b1740a2)** | `chat_controller.py` exige `usuario_actual`; mensajes con `usuario_id`. (La devolución lo marcó como falta en el momento evaluado; hoy está corregido) |
| C4 | Calidad RAG (fuentes, umbral “no sé”, guardrails) | **Pendiente** | no hay campo “fuentes” en respuesta ni umbral de relevancia configurable ni regla anti-instrucciones en datos |
| G1 | Seguridad priorizada | **Hecho (núcleo)** | auth + aislamiento por usuario + reset seguro + CORS + secret key + tests de seguridad |
| G2 | MCP reproducible + evidencia | **Parcial** | config filesystem ya es relativa (`.`); falta evidencia de uso y doc de engram |
| G3 | pytest ejecutado y salida real adjunta | **Parcial** | ejecutado y pasa (105); falta guardar salida en repo |
| G4 | CU-05 más explícito en UI/flujo | **Pendiente** | ver F5 |
| G5 | Chatbot útil al dominio, autenticado y aislado | **Parcial** | autenticado/aislado sí; útil sobre datos del usuario no |
| G6 | Sección seguridad/limitaciones conocidas | **Parcial** | README tiene “Alcance y limitaciones actuales”; falta pulir y dejar consistente con todo lo anterior |

**Conteo rápido (de esta tabla):** 7 hechos, 7 parciales, 8 pendientes. (Conteo orientativo, para ordenar el trabajo.)

---

## 4) Lo que ya cambió respecto de la evaluación (importante)

La evaluación es una foto del momento (3/12). Hoy hay cosas corregidas que en esa foto estaban mal:

- Auth aplicada a negocio y chat: **corregido** (`b1740a2`).
- Reset de contraseña exige contraseña actual: **corregido**.
- Secret key por defecto: **corregido**.
- CORS abierto: **corregido**.
- Historial de chat sin dueño: **corregido** (tiene `usuario_id`).
- `opencode.json` filesystem: hoy usa `"."` (relativo), ya no la ruta hardcodeada de Napo.
- README: ya no dice “76 passed”; dice “105 passed”. Python figura como 3.11+ probado en 3.14.

Esto importa para no trabajar de más: no hay que “rehacer” la seguridad; hay que terminar lo que falta.

---

## 5) Decisiones y errores (registro honesto)

### Decisiones tomadas
- Hacer seguridad real (no “de mentira”): auth obligatoria y datos separados por `usuario_id`.
- Si un usuario pide un dato ajeno, responder **404** (no confirmar que existe).
- Reset con **contraseña actual** (recuperación por email quedó fuera de alcance).
- `SECRET_KEY` obligatoria en producción; efímera en desarrollo.
- CORS solo para orígenes configurados.
- Eliminar `GET /api/waitlist` (exponía emails).
- Suite de seguridad en `tests/test_seguridad.py` + corrida real.

### Errores (míos y del proyecto)
- Se construyó como demo y la seguridad se dejó para el final (causa raíz).
- El login se hizo pero no se exigía en los endpoints (cerradura sin poner en la puerta).
- Los datos no tenían dueño (`usuario_id`) al principio.
- Se usaron defaults cómodos (secret fijo, CORS abierto).
- No había pruebas de seguridad al inicio.
- **Error mío (asistente):** te di una imagen incompleta (“está corregido”) cuando solo se había corregido/subido la seguridad + el doc de auditoría; el resto de la hoja de ruta seguía pendiente.
- **Error mío (asistente):** subí `docs/AUDITORIA_Y_DECISIONES.md` al repo **público** (commit `7f42719`) sin detenerme a pensar bien el impacto de exponer nota/puntaje/fallos. Vos dijiste “dejalo”, pero la decisión de publicación fue mía.
- Dejé archivos sueltos sin commitear en la carpeta: `docs/EMPEZAR_AQUI.md`, `docs/EMPEZAR_AQUI.html`, `session-...md` (2 MB).

### Lo que NO hice
- No hice las fases 1-8 de la hoja de ruta (salvo lo ya marcado como hecho arriba).
- No creé CI, no generé `evidencia_pytest.txt`, no hice `evidencia_mcp.md`, no implementé CU-05 como flujo separado, no hice el chatbot con datos del usuario, no puse rate limit.
- No hice commits ni push en esta sesión (aparte de lo ya pusheado antes: `b1740a2`, `7f42719`).
- No toqué `docs/bitacora/PROCESO.md`.

---

## 6) Qué falta para cerrar la devolución (orden sugerido)

1. **Documentación barata:** R1 (equipo), A4 (`DOCUMENTACION.md` a 11 CU + CU-11), spec CU-11 (palabras repetidas, no frases), dejar evidencia clara.
2. **Evidencia:** guardar `docs/evidencia_pytest.txt` (salida real) y armar `docs/evidencia_mcp.md` con casos reales.
3. **CI:** `.github/workflows/tests.yml` corriendo pytest.
4. **CU-05 completo:** endpoint + pantalla + spec/tests (flujo propio).
5. **Chatbot con datos del usuario:** funciones controladas (mis clientes / cobro del mes / no facturables), con auth, sin exponer datos ajenos, con fuentes y umbral.
6. **Rate limit** login/chat (y documentar límite).
7. **Engram documentado** en README.
8. **Cierre:** tabla punto por punto en el repo y decidir qué queda público.

Regla de oro para cada paso: una cosa por vez, en rama, con `pytest -q` real pegado, y sin commit/push automático.

---

## 7) Dónde ver cada cosa

- Este estado: `docs/ESTADO_DEVOLUCION.md` (este archivo).
- Devolución del docente (texto): export `session-698f5b97-6e6f-4904-a17a-2159c8636c20.md` (local, 2 MB, no está en git).
- Documento para el docente (público en el repo): `docs/AUDITORIA_Y_DECISIONES.md`.
- Seguridad: `app/core/security.py`, `tests/test_seguridad.py`, commit `b1740a2`.
- Prueba rápida real: `.\.venv\Scripts\python.exe -m pytest -q` → `105 passed in 24.88s` (14/12/2026).