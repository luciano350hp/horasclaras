from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.dtos.suscripcion_dto import validar_email


class Credenciales(BaseModel):
    email: str
    password: str = Field(min_length=6, max_length=100)

    _email = field_validator("email")(validar_email)


class ResetPassword(BaseModel):
    """Cambio de contrasena verificando la contrasena actual.

    Sigue vigente para quien recuerda la clave. Si la olvido, usar la
    recuperacion con link de un solo uso.
    """

    email: str
    password_actual: str = Field(min_length=6, max_length=100)
    password_nueva: str = Field(min_length=6, max_length=100)

    _email = field_validator("email")(validar_email)


class SolicitarRecuperacion(BaseModel):
    email: str

    _email = field_validator("email")(validar_email)


class ConfirmarRecuperacion(BaseModel):
    token: str = Field(min_length=1, max_length=200)
    password_nueva: str = Field(min_length=6, max_length=100)


class MensajeRead(BaseModel):
    mensaje: str


class UsuarioRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str


class TokenRead(BaseModel):
    access_token: str
    token_type: str = "bearer"
