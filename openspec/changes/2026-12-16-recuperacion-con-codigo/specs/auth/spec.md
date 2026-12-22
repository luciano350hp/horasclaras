# Spec Delta

## Purpose

CU-01: una profesional que olvidó su contraseña MUST poder recuperar su propia cuenta sin que un tercero pueda cambiarla solo con conocer su email.

## ADDED Requirements

### Requirement: Solicitar recuperación

The system SHALL accept an email and, when the account exists, send a single-use link that expires.

#### Scenario: Cuenta existente

- **WHEN** se envía un email válido registrado
- **THEN** responde 200 con un mensaje genérico y envía el link al email de la cuenta

#### Scenario: Cuenta inexistente

- **WHEN** se envía un email válido que no está registrado
- **THEN** responde 200 con el MISMO mensaje y status que el caso existente (no revela si la cuenta existe)

#### Scenario: Email inválido

- **WHEN** el email no tiene formato válido
- **THEN** responde 422

#### Scenario: Varias solicitudes

- **WHEN** se piden dos links seguidos para la misma cuenta
- **THEN** el primer link queda invalidado y solo sirve el segundo

#### Scenario: Sin SMTP en producción

- **WHEN** `ENTORNO=produccion` y no hay `SMTP_HOST` configurado
- **THEN** responde 503 en vez de inventar un link

### Requirement: Restablecer con link

The system SHALL change the password only when a valid, unused and unexpired token is provided.

#### Scenario: Token válido

- **WHEN** se envía el token recibido y una contraseña nueva de 6 o más caracteres
- **THEN** responde 200, la contraseña vieja deja de servir y la nueva permite hacer login

#### Scenario: Token ya usado

- **WHEN** se reutiliza un token que ya cambió la contraseña
- **THEN** responde 400

#### Scenario: Token vencido o falso

- **WHEN** el token venció, no existe o está mal formado
- **THEN** responde 400

#### Scenario: Sin token

- **WHEN** falta el `token` en el cuerpo
- **THEN** responde 422

#### Scenario: Contraseña nueva corta

- **WHEN** la contraseña nueva tiene menos de 6 caracteres
- **THEN** responde 422 y la contraseña anterior sigue vigente

### Requirement: No exponer secretos

The system SHALL NOT return the token in any API response and SHALL store only a hash of it.

#### Scenario: Respuesta de solicitud

- **WHEN** se solicita la recuperación
- **THEN** el JSON de respuesta no contiene el token ni el link

#### Scenario: Persistencia

- **WHEN** se guarda una solicitud de recuperación
- **THEN** en la base se almacena `sha256(token)`, nunca el token en texto plano
