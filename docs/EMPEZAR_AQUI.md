# Empezar acá

**Fecha:** 10/12/2026
**Para:** Luciano (para ubicarte rápido, sin leer toda la conversación)

---

## 1. Ese archivo gigante que exportaste: qué es

Se llama `session-698f5b97-6e6f-4904-a17a-2159c8636c20.md` y pesa **2 MB**.

Es la **transcripción completa** de la sesión donde el docente corrigió el trabajo. Arriba de todo dice:

> **Evaluación 7/10 de HorasClaras**
> Creada: 3/12/2026 — Actualizada: 10/12/2026

Son unos 135 mensajes de ida y vuelta. **No hace falta leerlo entero.** Es la charla cruda: el docente probando cosas, preguntando, y anotando. El veredicto está en las primeras líneas y en la tabla de abajo.

---

## 2. Qué dijo el docente (resumen en 20 segundos)

**7/10** — el mínimo para aprobar.

| Área | Puntaje |
|---|---|
| Funcionalidad | 2 / 3 |
| AI Engineering | 2 / 3 |
| README | 1 / 1 |
| MCP | 0,5 / 1 |
| Chatbot | 1,5 / 2 |

Lo que más restó fue **seguridad**: la app andaba, pero no protegía los datos.

Los 7 problemas que marcó, en una línea cada uno:

1. Había login, pero no se exigía para usar las funciones.
2. Todos los usuarios veían los mismos datos (sin separación).
3. La contraseña se cambiaba solo con el email, sin pedir la actual.
4. La clave secreta estaba escrita en el código (fija y predecible).
5. El servidor aceptaba pedidos de cualquier página (CORS abierto).
6. La lista de espera mostraba los emails de todos.
7. El chat no guardaba de quién era cada conversación.

---

## 3. Qué se hizo después (ya está hecho y subido)

- **Seguridad arreglada de verdad en el código**, no solo en el papel:
  - todas las funciones de negocio piden token; sin token responden `401`;
  - cada dato tiene dueño (`usuario_id`) y un usuario no puede ver ni tocar lo de otro (`404`);
  - cambiar contraseña exige la actual;
  - se eliminó la clave fija y el listado público de emails;
  - CORS restringido a los orígenes configurados.
- **105 pruebas automáticas en verde**, 18 de ellas dedicadas a seguridad.
- **Prueba a mano contra la app real**: sin token 401, con token falso 401, contraseña incorrecta 401, listado eliminado 405.
- Subido a `main` en el commit `b1740a2`.

---

## 4. Qué documento leer según qué necesites

| Quiero… | Leer |
|---|---|
| Ubicarme y saber qué pasó | este archivo (`docs/EMPEZAR_AQUI.md`) |
| **Entregar al docente**: qué fallaba, por qué, qué se cambió | `docs/AUDITORIA_Y_DECISIONES.md` |
| Presentar el proyecto a cualquiera (LinkedIn, portafolio) | `README.md` |
| Ver la evidencia cruda del proceso (commits, sesiones, prompts) | `docs/bitacora/PROCESO.md` |
| Entender el producto y sus casos de uso | `docs/producto/PRD.md` |

**Lo que se entrega es uno solo: `docs/AUDITORIA_Y_DECISIONES.md`.** Los demás son apoyo.

---

## 5. Estado técnico, en una línea

La app arranca, las 105 pruebas pasan, y la base vieja (sin dueño por usuario) quedó guardada como `horasclaras.db.bak`; la app crea el esquema nuevo sola.

---

## 6. Qué podés ignorar

- El `session-...md` de 2 MB: **no está en git** y no va al repo. Quedó en la carpeta porque lo exportaste; podés dejarlo o borrarlo.
- El `horasclaras.db.bak`: es solo respaldo, no se usa.

---

## 7. Si te preguntan "¿por qué era insegura?"

Respuesta corta: **se construyó como demo funcional y la seguridad se dejó para el final.** El login se programó, pero nunca se puso en la puerta; y los datos se guardaban sin dueño. La lección: la seguridad no se agrega al final, se diseña junto con los datos.

(Esto está explicado largo, con analogías, en `docs/AUDITORIA_Y_DECISIONES.md`, sección 5.)
