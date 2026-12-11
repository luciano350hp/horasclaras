# Auditoría, seguridad y decisiones de arquitectura

**Proyecto:** HorasClaras — gestión de horas y tarifas para profesionales freelance.
**Autor:** Luciano Napoleone.
**Fecha del documento:** 10/12/2026.

Este documento explica, en castellano y sin jerga técnica, el resultado de la auditoría del proyecto: **qué fallaba, por qué, qué se cambió y por qué se tomaron ciertas decisiones de arquitectura.** Al final hay un glosario de los términos que están en inglés y un listado de preguntas posibles con sus respuestas.

---

## 1. Resumen en pocas líneas

- HorasClaras es una aplicación web para que una profesional (profesora de idiomas o traductora) registre sus clientes, sus horas y sus traducciones, y calcule cuánto tiene que cobrar por mes.
- La auditoría calificó el trabajo con **7/10** (el mínimo para aprobar) y marcó, sobre todo, **fallas de seguridad**.
- El problema principal fue este: **la aplicación parecía segura, pero no lo era.** Existía una pantalla de login, pero las demás funciones no la tenían en cuenta.
- Eso ya está **corregido en el código**, no solo en la documentación. Hoy cada usuario tiene que iniciar sesión y solo puede ver y modificar sus propios datos.
- La solución está respaldada por **105 pruebas automáticas** que pasan, incluidas **18 pruebas dedicadas exclusivamente a la seguridad** (`tests/test_seguridad.py`).

---

## 2. Qué es el proyecto

Una aplicación con dos partes:

- **Backend (el servidor):** hecho en Python con el framework FastAPI. Guarda los datos y aplica las reglas del negocio (por ejemplo, "no se pueden tener más de 10 clientes" o "las horas de planificación no se cobran").
- **Frontend (las pantallas):** hecho en React. Es lo que ve y usa la persona.

Los datos se guardan en una base SQLite (un solo archivo). Los casos de uso implementados van desde el registro/login (CU-01) hasta el asistente virtual (CU-10) y el presupuesto de traducción (CU-11).

---

## 3. Resultado de la auditoría

La devolución registrada dio un total de **7 sobre 10**, repartido así:

| Área | Puntaje | Qué evalúa |
|---|---|---|
| Funcionalidad | 2 / 3 | Que los casos de uso funcionen de verdad. |
| AI Engineering | 2 / 3 | Cómo se armó y se usó el entorno del agente (reglas, skills, MCP, SDD). |
| README | 1 / 1 | Que la documentación explique el proyecto. |
| MCP | 0,5 / 1 | Uso de servidores MCP (herramientas externas conectadas al agente). |
| Chatbot | 1,5 / 2 | Calidad del asistente virtual. |

El puntaje que más pesó en contra fue el de **funcionalidad y seguridad**: la aplicación funcionaba, pero no protegía los datos.

---

## 4. Qué encontró la auditoría (los hallazgos)

Estos fueron los problemas concretos:

| # | Hallazgo | En palabras simples | Por qué era grave |
|---|---|---|---|
| 1 | El login existía pero no protegía las rutas | Había pantalla de ingreso, pero cualquiera podía usar las funciones sin ingresar | La puerta estaba puesta, pero no cerrada con llave |
| 2 | Todos los usuarios veían los mismos datos | No había separación entre cuentas | Un usuario podía ver y borrar los clientes de otro |
| 3 | El cambio de contraseña se hacía solo con el email | No se pedía la contraseña actual | Cualquiera que supiera tu email podía cambiarte la clave |
| 4 | La clave secreta estaba escrita en el código | Había un valor fijo y predecible | Con esa clave, un atacante podía falsificar sesiones |
| 5 | El servidor aceptaba pedidos de cualquier sitio (CORS abierto) | Cualquier página web podía hacerle pedidos a la API | Facilita ataques desde otros sitios |
| 6 | La lista de espera mostraba los emails de todos | Un endpoint público devolvía la lista completa | Exponía datos personales de terceros |
| 7 | El chat no guardaba de quién era cada conversación | Los mensajes no estaban asociados a un usuario | Mezclaba conversaciones de distintas personas |

---

## 5. Por qué la aplicación era insegura (las causas de fondo)

No fue por un error aislado. Fue por **cómo se encaró el proyecto**. Estas son las causas reales:

1. **Se construyó como una demo funcional.** La prioridad era que las pantallas anduvieran y que el cálculo de plata fuera correcto. La seguridad se dejó para el final, como si fuera un "detalle" que se agrega después. Ese es el error de fondo: **la seguridad no se agrega al final, se diseña desde el principio**, sobre todo al decidir cómo se guardan los datos.

2. **El login se hizo como una pieza aparte.** Se programó el registro y el ingreso, y se generaba un token (una credencial). Pero ese token **no se exigía** en las demás funciones. Dicho con una imagen: se compró la cerradura, pero nadie la puso en la puerta.

3. **El modelo de datos no tenía "dueño".** Clientes, horas, traducciones y mensajes se guardaban en tablas compartidas, sin una columna que dijera *a qué usuario pertenece cada fila*. Si no hay dueño, no hay forma de separar los datos de una persona de los de otra.

4. **Se usaron valores por defecto cómodos para desarrollar.** Una clave secreta fija y un servidor abierto a cualquier origen son cómodos mientras uno programa en su máquina, pero peligrosos en cualquier otro lado. Lo cómodo para probar terminó quedando en el código.

5. **Faltaban pruebas de seguridad.** Había pruebas de que las funciones devolvían lo esperado, pero ninguna que verificara que un desconocido **no** pudiera entrar. Si nadie prueba que la puerta está cerrada, nadie se entera de que quedó abierta.

---

## 6. Qué se corrigió (antes → ahora)

| Problema | Antes | Ahora |
|---|---|---|
| Acceso a las funciones | Se podía usar todo sin ingresar | Todas las funciones de negocio exigen un token válido; sin él responden **401** (no autorizado) |
| Propiedad de los datos | Tablas compartidas, sin dueño | Cada dato guarda su `usuario_id` y se filtra por dueño. Un id ajeno responde **404** (no encontrado) |
| Cambio de contraseña | Solo con el email | Exige la **contraseña actual** + la nueva; si la actual está mal, **401** |
| Clave secreta | Valor fijo escrito en el código | No hay valor fijo. En producción es **obligatoria**; en desarrollo se genera una distinta en cada arranque |
| CORS | Abierto a cualquier sitio | Solo los orígenes configurados en `CORS_ORIGINS` (por defecto, el frontend local) |
| Lista de espera | Se podían leer los emails de todos | Se eliminó el listado; queda solo el alta pública |
| Chat | Sin dueño | Cada conversación se guarda y se lee por usuario |

Además se agregaron **18 casos de prueba de seguridad** (`tests/test_seguridad.py`) que fallan si alguna de estas protecciones se rompe. Eso evita que el problema vuelva sin que nadie se dé cuenta.

---

## 7. Decisiones de arquitectura (y por qué)

### 7.1 Arquitectura de 5 capas

El backend está dividido en cinco capas, y cada una tiene una única responsabilidad:

```
controller  ->  service  ->  repository  ->  entity
   (HTTP)      (reglas)      (base de datos)   (tabla)
        \          |              /
         +---------+-------------+--> dto (datos que entran y salen)
```

| Capa | Qué hace | Analogía |
|---|---|---|
| **controller** | Atiende los pedidos de internet y responde. No tiene reglas ni SQL. | El mostrador de atención al público. |
| **service** | Aplica las reglas del negocio. | El que decide si el pedido es válido. |
| **repository** | Lee y escribe en la base de datos. | El depósito. |
| **entity** | Define cómo se ve una tabla. | El formulario impreso del depósito. |
| **dto** | Define qué datos entran y salen, y los valida. | El control de calidad de la puerta. |

**Por qué se eligió así:** porque separa responsabilidades. Si mañana hay que cambiar una regla, se toca el *service*; si hay que cambiar una consulta, se toca el *repository*. Así el código no se vuelve un enredo y se puede probar cada parte por separado. La regla de oro es que **la entidad (la tabla) no sale del repository**: nadie más la manipula directamente.

### 7.2 Autenticación centralizada (`usuario_actual`)

En vez de repetir la validación del token en cada función, se creó **una sola pieza** que se usa en todas: `usuario_actual` (`app/core/security.py`).

- Lee el encabezado `Authorization: Bearer <token>`.
- Verifica que el token sea válido y no esté vencido.
- Si falta o es inválido, corta con **401**.
- Si está bien, devuelve el usuario dueño.

**Por qué se eligió así:** porque es un único lugar donde vive la regla. Si mañana cambia la forma de autenticar, se cambia ahí y no en veinte archivos. Además es más difícil olvidarse de proteger una función nueva: todas siguen el mismo patrón.

### 7.3 Propiedad de los datos (`usuario_id`)

Se agregó una columna `usuario_id` a clientes, horas, traducciones y mensajes. Cada consulta a la base **filtra por ese dueño**.

**Por qué se eligió así:** porque la separación tiene que estar en el nivel más profundo (los datos), no solo en la pantalla. Si la separación fuera solo visual, un pedido armado a mano podría leer datos ajenos. Al filtrar en la base, no hay forma de saltearlo.

**Detalle importante (404 y no 403):** cuando alguien pide un dato de otra persona, el sistema responde **404 (no existe)** en lugar de **403 (prohibido)**. ¿Por qué? Porque responder "prohibido" confirmaría que ese dato existe. Responder "no existe" no le da ninguna pista al atacante.

### 7.4 La clave secreta según el entorno

La clave secreta (`SECRET_KEY`) firma los tokens, como un sello que prueba que la credencial es auténtica.

- **En producción** (uso real): es obligatoria. Si falta, la aplicación **no arranca**. Es una decisión a propósito: mejor que no arranque a que arranque insegura.
- **En desarrollo** (mientras se programa): se genera una distinta en cada arranque. Así nunca hay una clave fija y predecible en el código.

### 7.5 CORS configurable

CORS es el mecanismo que decide **qué páginas web pueden hablarle a la API**. Antes estaba abierto a todas; ahora solo acepta los orígenes que se configuran en `CORS_ORIGINS` (por defecto, el frontend local).

**Por qué:** un servidor abierto a cualquier origen permite que una página maliciosa haga pedidos en nombre del usuario. Restringirlo reduce ese riesgo.

### 7.6 Eliminar el endpoint que listaba emails

La lista de espera tenía una función que devolvía **todos los emails anotados**. Se eliminó esa función y quedó solo el alta (anotarse).

**Por qué:** exponer datos personales de terceros es un problema de privacidad. Si en el futuro hace falta ver la lista, tiene que ser con un rol de administrador explícito.

### 7.7 Pruebas de seguridad

Se agregaron pruebas automáticas que verifican que las protecciones **existen y funcionan**: que sin token se responde 401, que un usuario no puede ver los datos de otro, y que la clave secreta no tiene un valor fijo.

**Por qué:** una protección sin prueba es una promesa. Con la prueba, si alguien la rompe sin darse cuenta, el sistema avisa antes de publicar.

---

## 8. Cómo se comprobó (evidencia real)

- **Suite completa de pruebas:** `105 passed` (105 pruebas, todas en verde), verificado con `pytest -q`.
- **Pruebas de seguridad:** 18 casos en `tests/test_seguridad.py` (7 funciones; una de ellas se repite sobre las 12 rutas de negocio).
- **Prueba manual contra la aplicación real** (no solo en tests):

```
1) Pedir clientes sin token              -> 401
2) Registrarse                           -> 201
3) Iniciar sesión                        -> 200
4) Pedir clientes con token              -> 200
5) Crear un cliente con token            -> 201
6) Cambiar contraseña con la actual mal  -> 401
7) Listar la lista de espera (eliminado) -> 405
8) Pedir clientes con token falso        -> 401
```

El cambio de seguridad quedó registrado en el commit `b1740a2` del repositorio.

---

## 9. Alcance actual (lo que todavía no está)

Decirlo también es parte de ser honesto:

- **No hay recuperación de contraseña por email.** Haría falta un servicio de correo y tokens temporales. Por eso se pide la contraseña actual.
- **El token no se puede revocar individualmente** ni se renueva solo (no hay "refresh tokens").
- **No hay roles ni panel de administración.**
- **SQLite es un archivo único.** Alcanza para una persona; para muchas habría que pasar a PostgreSQL.
- **El asistente responde sobre documentos fijos** (`knowledge/`); no consulta los datos personales del usuario.

---

## 10. Glosario: los términos en inglés, en castellano

| Término | Qué significa |
|---|---|
| **endpoint** | Una "puerta" de la API: una dirección (por ejemplo `/api/clientes/`) a la que se le puede pedir algo. |
| **token** | Una credencial temporal que prueba que iniciaste sesión. |
| **Bearer** | La forma de enviar ese token en el encabezado: `Authorization: Bearer <token>`. |
| **header (encabezado)** | Información extra que viaja con un pedido (por ejemplo, quién sos). |
| **CORS** | Regla que decide qué sitios web pueden hablarle a la API. |
| **controller** | Capa que atiende los pedidos de internet. |
| **service** | Capa con las reglas del negocio. |
| **repository** | Capa que lee y escribe en la base de datos. |
| **entity** | Definición de una tabla de la base. |
| **DTO** | Objeto que define qué datos entran y salen, y los valida. |
| **hash / PBKDF2** | Forma de guardar contraseñas "encriptadas" para que no se puedan leer. |
| **commit** | Un "punto guardado" en el historial del código. |
| **SDD** | Desarrollo guiado por especificaciones: primero se escribe qué debe hacer, después el código. |
| **MCP** | Herramientas externas que se conectan al agente de IA (por ejemplo, para leer documentación actualizada). |
| **RAG** | Técnica del asistente: busca en documentos y usa lo encontrado para responder. |

---

## 11. Posibles preguntas del docente (con respuesta corta)

**¿Por qué la app era insegura?**
Porque se construyó como demo funcional y la seguridad se dejó para el final. El login se hizo, pero no se exigía en las funciones; además, los datos no tenían dueño. El error de fondo fue no diseñar la seguridad junto con el modelo de datos.

**¿Qué se hizo para arreglarlo?**
Se centralizó la autenticación (una sola pieza para todas las funciones), se agregó el dueño a cada dato, se exige la contraseña actual para cambiarla, se eliminó la clave fija, se restringió el CORS y se quitó el listado público de emails.

**¿Cómo sé que ahora sí funciona?**
Porque hay 105 pruebas automáticas en verde y 18 de ellas dedicadas a seguridad. Además se probó a mano contra la aplicación real: sin token da 401, con token falso da 401, y un usuario no ve los datos de otro.

**¿Por qué devuelve "no encontrado" (404) y no "prohibido" (403) cuando pido algo ajeno?**
Para no confirmar que ese dato existe. "No encontrado" no le da pistas al atacante.

**¿Por qué no hay recuperación de contraseña por email?**
Porque hacerlo bien requiere enviar correos y manejar tokens temporales, y eso quedó fuera del alcance. En su lugar, se pide la contraseña actual, que es una alternativa segura y más simple.

**¿Qué fue lo más importante que aprendiste?**
Que la seguridad no es un agregado del final: se decide al diseñar. Si los datos no tienen dueño desde el principio, después cuesta mucho más separarlos.

---

*Documento generado a partir del estado real del repositorio (`horasclaras`), el 10/12/2026. La evidencia de pruebas y commits se puede verificar en el propio repositorio.*
