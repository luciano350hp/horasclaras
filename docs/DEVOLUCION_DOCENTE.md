# Evaluación 7/10 de HorasClaras

**Session ID:** ses_dc389685cffeHFFL39U6em9BIK
**Created:** 3/12/2026, 12:12:14 p.m.
**Updated:** 10/12/2026, 11:26:39 p.m.

---

## User

Evaluación Final: HorasClaras  
Calificación Final: 7/10 
Consideración General:  
El proyecto presenta una implementación sólida del MVP con arquitectura clara de 5 capas, 
buena cobertura de casos de uso y un setup de AI Engineering above promedio 
(AGENTS.md, skills, agentes, OpenSpec, MCP). Sin embargo, hay fallas importantes de 
seguridad (endpoints de negocio sin autenticación, reset de contraseña sin verificación, 
secret key por defecto, CORS abierto), problemas de configuración MCP (ruta hardcodeada 
inválida), y el chatbot, aunque integrado con LangChain, es un FAQ RAG limitado que no 
opera sobre los datos reales del usuario.  
1 Funcionalidad del Sistema 2/3 
Evidencia positiva: 
● Se declaran 11 CU implementados en README.md (CU-01 a CU-11), superando el 
mínimo de 10 propuestos/7 funcionales. 
● Backend con rutas para clientes, horas, traducciones, cálculos, dashboard, tarifario 
PDF, waitlist, auth y chat (app/main.py, app/controllers/*.py). 
● Reglas de dominio visibles en código: límite 10 clientes, tarifa mayor a 0, 
descuento_repeticion 0..100, horas solo para clientes hora, minutos mayor a 0, 
tipos facturable/planificacion, cálculos con Decimal 
(app/entities/cliente.py, app/services/*, app/AGENTS.md). 
● 10 archivos de tests y 84 funciones test_ detectadas (tests/test_*.py). No 
pude ejecutar pytest en este entorno porque pytest no está instalado en el 
Python del sistema y no existe .venv\Scripts\python.exe; por lo tanto no 
verifico la pasada real en esta corrida. 
● Frontend React+Vite con pantallas por CU (frontend/src/App.jsx, 
frontend/src/pages/*, frontend/src/api.js). 
Problemas / faltas: 
● Autenticación no aplicada a negocio: CU-01 implementa registro/login/token 
(app/controllers/auth_controller.py, 
app/services/auth_service.py), pero ningún endpoint de 
clientes/horas/traducciones/cálculos/dashboard/tarifario/waitlist exige token. Se 
confirma por ausencia de dependencias de auth en controllers (solo 
usuario_actual en auth). Esto deja datos sensibles y operaciones CRUD 
abiertas. 
● Reset de contraseña inseguro: POST /api/auth/reset-password permite 
cambiar contraseña con solo email + nueva contraseña, sin token de recuperación, 
sin contraseña actual, sin verificación por email 
(app/controllers/auth_controller.py:22-24, 
app/services/auth_service.py:66-70). Falla crítica de seguridad. 
● Secret key por defecto: secret_key = 
"cambiar-en-produccion-usar-.env" (app/core/config.py:15). Si se 
despliega sin .env, los tokens son predecibles/falsificables. 
● CORS abierto: allow_origins=["*"] con todos métodos/headers 
(app/main.py:37-43). Aceptable en dev, riesgoso como configuración por 
defecto. 
● CU-05 como CU separado es débil: "Horas no facturables" está implementado como 
el tipo planificacion dentro de horas/cálculo, no como un flujo independiente 
claramente diferenciable. Cumple la regla de negocio, pero su separación como 
caso de uso es discutible. 
● No verifiqué ejecución interactiva end-to-end (frontend+backend corriendo) en este 
entorno; evaluación basada en inspección de código, tests y configuración. 
2 AI Engineering 2/3 
Evidencia positiva: 
● Buen esquema de contexto: AGENTS.md raíz + app/AGENTS.md + 
frontend/AGENTS.md, con arquitectura, convenciones, reglas de dominio y 
anti-alucinación. 
● Agentes especializados en .opencode/agents/: backend.md, frontend.md, 
revisor.md (revisor read-only). 
● Skills en .opencode/skills/ (crear-caso-de-uso, reglas-tarifas, skills 
OpenSpec). 
● SDD con OpenSpec: openspec/config.yaml, cambios archivados para 
CU-01/02/03/04/06/07/08 y cambio activo CU-11, con proposal/design/tasks/spec. 
● README documenta metodología, prompts clave, iteraciones/problemas resueltos y 
estructura del setup. 
Problemas / faltas: 
● Trazabilidad de "prompts clave" limitada: el README muestra patrones de prompt, 
pero no hay bitácora verificable de sesiones/prompts reales más allá de artefactos 
OpenSpec. Se evalúa el setup, pero la evidencia de iteración real es parcial. 
● Inconsistencias documentales: README dice "Python 3.14" (README.md:16), 
mientras pyproject.toml declara requires-python>=3.11; docs mencionan 
"76 passed" pero se detectan 84 defs de test. Son señales de documentación no 
totalmente sincronizada. 
● Configuración MCP no portable/defectuosa (ver sección 4), lo cual debilita la 
evidencia de AI Engineering operativo. 
● No se observan loops de autocorrección automatizados ejecutables 
(scripts/CI/hooks) más allá de la descripción metodológica; el proceso depende de 
disciplina manual. 
3 README y documentación 1/1 
Evidencia positiva: 
● README.md es exhaustivo: stack, arquitectura, CU, reglas de dominio, arranque, 
API, configuración, tests, AI engineering, MCP, prompts, iteraciones y estructura de 
repo. 
● Documentación adicional útil: INICIO_RAPIDO.md, docs/DOCUMENTACION.md, 
.env.example. 
● Incluye justificación de AI Engineering y tabla MCP con rol. 
Observaciones: 
● Faltan datos de equipo en el README (la consigna los pedía en el PDF de entrega; 
no penalizo fuerte por estar fuera del repo, pero conviene reflejar identificación del 
equipo en la documentación del repo). 
● Pequeñas inconsistencias de versión/cifras de tests ya señaladas. 
4 MCP  0.5/1 
Evidencia positiva: 
● opencode.json declara 3 MCP: context7 (externo, 
[https://mcp.context7.com/mcp](https://mcp.context7.com/mcp)), 
filesystem (local), engram (local). Cumple el mínimo formal de "al menos 2" y "al 
menos 1 externo". 
Problemas / faltas: 
● Filesystem MCP mal configurado: apunta a 
C:\\Users\\Napo\\Documents\\HorasClaras (opencode.json:25), ruta 
hardcodeada de otra máquina; en este workspace 
(C:\Users\julian\Documents\GitHub\horasclaras) no es correcta. Esto 
afecta la reproducibilidad y la validez práctica de la integración. 
● Uso real poco demostrable: se declara el rol de los MCP, pero no hay evidencia 
concreta en repo (logs, capturas, scripts, artefactos generados) de cómo 
filesystem/engram/context7 intervinieron en decisiones específicas. Engram 
además depende de una herramienta local no incluida/documentada para 
instalación. 
● No hay MCP integrado a la arquitectura/runtime de la app; solo al flujo de desarrollo. 
Eso cumple la consigna, pero el valor demostrado es limitado. 
5 Chatbot 1.5/2 
Evidencia positiva: 
● Integrado en la app: endpoint POST /api/chat y GET 
/api/chat/{conversation_id} 
(app/controllers/chat_controller.py), servicio RAG en 
app/services/chatbot_service.py, frontend 
frontend/src/pages/Asistente.jsx, ruta en api.js/App.jsx. 
● Usa LangChain efectivamente: langchain-groq, langchain-chroma, 
langchain-core, langchain-text-splitters, langchain-community 
(pyproject.toml, imports en servicio). 
● Diseño razonable: RAG sobre knowledge/*.md, Chroma, embeddings locales 
fastembed con fallback hash, historial por conversation_id en SQLite, manejo 
de falta de GROQ_API_KEY con 503. 
● Tests de chat mockean el LLM (tests/test_chat.py), evitando dependencia 
externa en pruebas. 
Problemas / faltas: 
● Utilidad limitada: responde solo desde documentación estática (knowledge/); no 
consulta datos del usuario (clientes, horas, cobros reales). Para un sistema de 
gestión, el asistente es más un FAQ que un asistente operativo. 
● Dependencia externa para funcionar: sin GROQ_API_KEY no responde. El fallback 
de embeddings ayuda, pero el LLM sigue siendo requisito. 
● Seguridad/alcance: el endpoint de chat no requiere autenticación; si se expusiera 
públicamente, cualquier persona podría consumirlo. También guarda historial sin 
control de usuario/propiedad. 
● Calidad RAG básica: chunking fijo, sin citas enlazadas, sin evaluación de relevancia, 
sin guardrails fuertes más allá del prompt. Puede dar respuestas incompletas o poco 
útiles ante preguntas fuera de la base. 
Observaciones Generales 
Seguridad: La mayor deuda del proyecto. Priorizar proteger endpoints con auth, arreglar 
reset-password con flujo seguro, quitar secret key por defecto en producción, endurecer 
CORS, y agregar ownership/aislamiento de datos por usuario. 
MCP: Corregir filesystem path a ruta relativa o documentación clara; incluir evidencia 
concreta de uso de context7/engram/filesystem en el desarrollo. 
Funcionalidad: Validar la ejecución completa con pytest en entorno limpio y adjuntar 
salida real; considerar hacer CU-05 más explícito en UI/flujo. 
Chatbot: Para subir nota, hacerlo útil al dominio: permitir consultas autenticadas sobre "mi 
cobro de este mes", "mis clientes", "resumen de horas no facturables", con 
herramientas/queries controladas y sin exponer datos de otros usuarios. 
Documentación: Sincronizar versión de Python, conteo de tests y datos de equipo; agregar 
sección de seguridad/limitaciones conocidas. 
Devolución Final 
Aprobado con observaciones (7/10). El proyecto cumple el umbral mínimo: tiene base 
funcional amplia, arquitectura bien definida, documentación fuerte y evidencia de AI 
Engineering/SDD. Para mejorar la calificación, debe corregir las fallas de seguridad, reparar 
la configuración MCP para que sea reproducible, y evolucionar el chatbot de FAQ 
documental a un asistente realmente útil e integrado con las operaciones del sistema. mira un desastre todo el tp

---

