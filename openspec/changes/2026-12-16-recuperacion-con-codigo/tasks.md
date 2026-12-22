# Tasks

## 1. Contrato y configuración

- [x] 1.1 Escribir el delta de `auth` en `specs/auth/spec.md` y verificar con `openspec validate 2026-12-16-recuperacion-con-codigo --strict`.
- [x] 1.2 Agregar `RECUPERACION_MINUTOS_VALIDEZ`, SMTP y `FRONTEND_URL` a `app/core/config.py` y a `.env.example`; verificar que `python -c "from app.core.config import settings; print(settings.recuperacion_minutos_validez)"` imprime 30.

## 2. Backend

- [x] 2.1 Crear `app/entities/token_recuperacion.py` e importarla en el `lifespan` de `app/main.py` y en `tests/conftest.py`; verificar que `pytest -q tests/test_recuperacion.py` crea la tabla sin error.
- [x] 2.2 Crear `app/repositories/token_recuperacion_repository.py` con crear/obtener/invalidar/consumir; verificar con tests de recuperación que consumed es atómico y no lanza HTTPException.
- [x] 2.3 Crear `app/services/correo_service.py` con envío SMTP y fallback de consola en desarrollo; verificar con un test que monkeypatch captura el link y que el JSON de la API no lo contiene.
- [x] 2.4 Agregar DTOs y métodos a `AuthService` para solicitar y confirmar; verificar con tests: existente, inexistente, email inválido, token válido, usado, vencido, falso y contraseña corta.
- [x] 2.5 Agregar los dos endpoints en `app/controllers/auth_controller.py`; verificar con `pytest -q tests/test_recuperacion.py tests/test_seguridad.py` en verde.
- [x] 2.6 Agregar un test en `tests/test_seguridad.py` que falle si la recuperación expone el token o el email; verificar con `pytest -q tests/test_seguridad.py`.

## 3. Frontend

- [x] 3.1 Agregar `recuperar` y `confirmarRecuperacion` a `frontend/src/api.js`; verificar que no hay `fetch` directo en `Login.jsx`.
- [x] 3.2 Agregar los modos “recuperar” y “nueva-clave” en `Login.jsx`, leyendo `?recuperacion=`; verificar con `npm run build` desde `frontend/`.

## 4. Verificación final

- [x] 4.1 Correr `.\.venv\Scripts\python.exe -m pytest -q` y pegar la salida real en la respuesta.
- [x] 4.2 Correr `openspec validate 2026-12-16-recuperacion-con-codigo --strict` y dejar la salida real en la respuesta.
- [x] 4.3 Declarar explícitamente qué NO se hizo (commit, push, borrado de documentos públicos).
