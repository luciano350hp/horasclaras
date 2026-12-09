# AGENTS.md (Backend)

Este archivo aplica **únicamente** al código dentro de `app/`. Para reglas globales del proyecto, ver `../AGENTS.md`.

## Alcance
- Trabajar solo en `app/` (controllers, services, repositories, entities, dtos, core, main.py)
- Tests en `tests/`
- NO tocar frontend, `.opencode/`, `openspec/` ni configuración MCP sin pedido explícito

## Arquitectura obligatoria: 5 capas
```
controller -> service -> repository -> entity (SQLAlchemy)
     \           |            |
     +-----------+-----------+--> dto (Pydantic v2)
```

- **controllers/**: Solo HTTP. `APIRouter`, `response_model`, `Depends(get_db)`. Sin lógica de negocio ni SQL.
- **services/**: Reglas de negocio. Única capa que lanza `HTTPException` (404, 409, 422). Devuelve DTOs, nunca entidades.
- **repositories/**: CRUD/consultas. Recibe `db: Session` primero. `commit()/refresh()` van acá. **Nunca** lanza `HTTPException`.
- **entities/**: Solo ORM. `Mapped[...]`, `mapped_column`, `CheckConstraint`. **La entidad NO sale del repository**.
- **dtos/**: Pydantic v2. `XCreate`, `XUpdate`, `XRead` con `model_config = ConfigDict(from_attributes=True)`.

## Seguridad (obligatorio)

- **Todo endpoint de negocio lleva `Depends(usuario_actual)`** (ver `app/core/security.py`). Sin token válido responde 401.
- **Todo dato pertenece a un usuario**: `Cliente`, `Hora`, `Traduccion` y `MensajeChat` tienen `usuario_id`. El repository filtra siempre por `usuario_id`; nunca devuelvas datos de otro usuario. Para el cliente, el identificador externo (id) ajeno se comporta como 404, no como 403.
- El controller resuelve el usuario y le pasa `usuario.id` al service. El service nunca lee headers ni tokens.
- No agregues endpoints que listen datos personales de terceros (emails de la waitlist, usuarios, etc.) sin un rol administrativo explícito.
- `SECRET_KEY` no tiene default en el código. En `ENTORNO=produccion` es obligatoria; en desarrollo se genera una efímera por proceso.
- CORS sale de `CORS_ORIGINS` (lista separada por comas). No volver a `allow_origins=["*"]`.
- Todo cambio de auth o de alcance de datos necesita un test en `tests/test_seguridad.py` que falle si la protección falta.

## Convenciones
- Dominio en español (`Cliente`, `Hora`). Librerías en inglés.
- Archivos `snake_case` singular: `cliente_service.py`
- Un router por recurso. Registrar en `app/main.py` con `include_router`. Importar entidades en `lifespan` para crear tablas.
- **Decimal siempre**. Nunca `float`. JSON viaja como string.
- `tarifa > 0`. `descuento_repeticion` 0..100, **default 50**. Máximo **10 clientes**.
- Horas solo para clientes `hora`. Minutos > 0. `facturable` o `planificacion` (nunca se cobra).
- `__init__.py` están vacíos a propósito (paquete Python).
- `__pycache__/` generado automáticamente, ignorado por git.

## Flujo
1. Usar OpenSpec si es caso nuevo (`openspec/changes/<id>/`)
2. Seguir las 5 capas
3. Agregar tests en `tests/test_<recurso>.py`
4. Verificar con `.\.venv\Scripts\python.exe -m pytest` (salida real)
5. No commitear sin pedido

## Casos de uso agregados (CU-01, 04–10)
- **Auth (CU-01):** contraseñas con PBKDF2 (nunca texto plano); el token se firma con `SECRET_KEY` (sin default fijo). Todos los endpoints de negocio usan `Depends(usuario_actual)` y filtran por `usuario_id`: cada usuario solo ve y modifica sus propios clientes, horas, traducciones, cálculos y chat.
- **Traducciones (CU-04):** solo para clientes `palabra`; `palabras_repetidas <= palabras_totales`.
- **Cálculo y dashboard (CU-05/06/08):** toda la plata se calcula en `services/calculo_service.py` con `Decimal`; las horas `planificacion` nunca suman al monto. Mes con formato `YYYY-MM` (422 si no).
- **Tarifario PDF (CU-07):** ReportLab, se genera en memoria y **no se guarda**.
- **Lista de espera (CU-09):** email normalizado a minúsculas; duplicado -> 409; formato inválido -> 422.
- **Asistente (CU-10):** RAG con LangChain + Chroma + Groq en `services/chatbot_service.py`. Conocimiento en `knowledge/*.md`. La clave `GROQ_API_KEY` solo en `.env`, nunca en el repo. En tests siempre se inyecta un LLM falso: los tests no deben llamar a Groq.
