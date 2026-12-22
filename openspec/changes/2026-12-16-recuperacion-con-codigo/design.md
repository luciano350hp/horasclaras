# Design

## Context

`AuthService.resetear_password` hoy verifica `password_actual` con PBKDF2 y responde 401 si no coincide. Esa decisión cerró el hallazgo del docente, pero dejó sin salida a quien olvida la clave. No hay servicio de correo en el repo todavía y las tablas se crean en el `lifespan` con `Base.metadata.create_all`, así que agregar una entidad requiere importarla ahí.

## Decisions

- **Token opaco de un solo uso:** `secrets.token_urlsafe(32)` viaja en el link; en la base se guarda `sha256(token)`. El repository nunca devuelve el token.
- **Vencimiento:** `RECUPERACION_MINUTOS_VALIDEZ` (default 30). Se guarda `expira_en` como datetime naive UTC, igual que el resto del proyecto.
- **Invalidación:** al pedir un link nuevo se borran los tokens no usados de ese usuario. Al confirmar uno se marcan todos los vigentes del usuario como usados y se cambia la clave en la misma transacción.
- **No enumeración:** `/api/auth/recuperacion` responde 200 con el mismo mensaje exista o no el email. Solo se envía correo si la cuenta existe.
- **Correo:** `app/services/correo_service.py` usa `smtplib.SMTP_SSL` + `email.message.EmailMessage` (stdlib, sin dependencias nuevas). Si `SMTP_HOST` está vacío en desarrollo, imprime el link en stdout; en producción responde 503.
- **Capas:** entidad nueva, repository nuevo, DTOs en `auth_dto.py`, reglas en `AuthService`, endpoints en `auth_controller.py`. El controller sigue sin lógica de negocio.
- **Frontend:** sin router nuevo. `Login.jsx` lee `?recuperacion=<token>` con `URLSearchParams` y cambia al formulario de clave nueva. Todo fetch pasa por `api.js`.

## Risks

- Si el servidor se reinicia en desarrollo, `SECRET_KEY` efímera no afecta estos tokens (se guardan en DB), pero el link impreso en la consola se pierde: se puede pedir otro.
- Sin SMTP configurado en producción el flujo no funciona a propósito; mejor 503 que un link falso.
- Los tokens se guardan en la misma DB; con acceso a la DB se podría reutilizar un token no vencido. Está mitigado por uso único y vencimiento corto.

## Open Questions

Ninguna. El usuario pidió una recuperación real; se eligió email con token porque es el flujo estándar y no agrega dependencias externas.
