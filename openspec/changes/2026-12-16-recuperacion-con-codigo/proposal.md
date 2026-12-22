# Proposal

> **Spec primero.** Este cambio se escribe el 2026-12-16 *antes* de tocar el código.

## Why

Hoy `POST /api/auth/reset-password` exige la contraseña actual. Eso es seguro, pero si la persona la olvida queda afuera: no hay recuperación, no hay email, no hay código. El arreglo de seguridad quedó incompleto desde el punto de vista de la persona usuaria.

## What Changes

- Nuevo endpoint público `POST /api/auth/recuperacion`: recibe un email y envía un link de un solo uso con vencimiento.
- Nuevo endpoint público `POST /api/auth/recuperacion/confirmar`: recibe `token` y `password_nueva`, y cambia la clave.
- El token se guarda solo como hash SHA-256, con `expira_en` y `usado_en`. Pedir un link nuevo invalida los anteriores.
- Envío por SMTP configurable desde `.env`. En desarrollo, si no hay SMTP, el link se imprime en la consola del backend para poder probar.
- La pantalla de login suma “¿Olvidaste tu contraseña?” y el formulario para poner la clave nueva desde el link.
- El endpoint anterior `/api/auth/reset-password` sigue existiendo para quien sí recuerda la contraseña actual.

**BREAKING:** ninguno.

## Capabilities

### New Capabilities

- (ninguna)

### Modified Capabilities

- `auth`: se agregan requisitos de recuperación y restablecimiento con token.

## Impact

- Backend: `app/core/config.py`, `app/entities/token_recuperacion.py`, `app/repositories/`, `app/services/`, `app/controllers/auth_controller.py`, `app/main.py`, tests.
- Frontend: `frontend/src/api.js` y `frontend/src/pages/Login.jsx`.
- Configuración: `.env.example` con las variables SMTP y de vencimiento.
