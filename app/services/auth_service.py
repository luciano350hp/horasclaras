import base64
import hashlib
import hmac
import secrets
import time
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.dtos.auth_dto import (
    ConfirmarRecuperacion,
    Credenciales,
    MensajeRead,
    ResetPassword,
    SolicitarRecuperacion,
    TokenRead,
    UsuarioRead,
)
from app.repositories.token_recuperacion_repository import TokenRecuperacionRepository
from app.repositories.usuario_repository import UsuarioRepository
from app.services.correo_service import enviar_link_recuperacion

ITERACIONES = 120_000
MENSAJE_RECUPERACION = (
    "Si el email esta registrado, enviamos un link para cambiar la contraseña."
)


def _ahora() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def hashear(password: str) -> str:
    sal = secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), sal.encode(), ITERACIONES).hex()
    return f"{sal}${h}"


def verificar(password: str, guardado: str) -> bool:
    sal, h = guardado.split("$", 1)
    calc = hashlib.pbkdf2_hmac("sha256", password.encode(), sal.encode(), ITERACIONES).hex()
    return hmac.compare_digest(calc, h)


def _firmar(cuerpo: str) -> str:
    return hmac.new(settings.secret_key_efectiva.encode(), cuerpo.encode(), hashlib.sha256).hexdigest()


def crear_token(usuario_id: int) -> str:
    vence = int(time.time()) + settings.token_horas_validez * 3600
    cuerpo = f"{usuario_id}.{vence}"
    return base64.urlsafe_b64encode(f"{cuerpo}.{_firmar(cuerpo)}".encode()).decode()


def leer_token(token: str) -> int | None:
    try:
        uid, vence, firma = base64.urlsafe_b64decode(token.encode()).decode().split(".")
    except Exception:
        return None
    if not hmac.compare_digest(firma, _firmar(f"{uid}.{vence}")) or int(vence) < time.time():
        return None
    return int(uid)


class AuthService:
    def __init__(self, repository: UsuarioRepository | None = None) -> None:
        self.repository = repository or UsuarioRepository()
        self.tokens = TokenRecuperacionRepository()

    def registrar(self, db: Session, datos: Credenciales) -> UsuarioRead:
        if self.repository.obtener_por_email(db, datos.email) is not None:
            raise HTTPException(status_code=409, detail="Ese email ya esta registrado")
        return UsuarioRead.model_validate(
            self.repository.crear(db, datos.email, hashear(datos.password))
        )

    def login(self, db: Session, datos: Credenciales) -> TokenRead:
        u = self.repository.obtener_por_email(db, datos.email)
        if u is None or not verificar(datos.password, u.password_hash):
            raise HTTPException(status_code=401, detail="Email o contrasena incorrectos")
        return TokenRead(access_token=crear_token(u.id))

    def resetear_password(self, db: Session, datos: ResetPassword) -> UsuarioRead:
        u = self.repository.obtener_por_email(db, datos.email)
        if u is None or not verificar(datos.password_actual, u.password_hash):
            raise HTTPException(
                status_code=401,
                detail="Email o contrasena actual incorrectos",
            )
        actualizado = self.repository.actualizar_password(
            db, datos.email, hashear(datos.password_nueva)
        )
        if actualizado is None:  # carrera: la cuenta desaparecio entre el chequeo y el update
            raise HTTPException(status_code=404, detail="No existe una cuenta con ese email")
        return UsuarioRead.model_validate(actualizado)

    def solicitar_recuperacion(
        self, db: Session, datos: SolicitarRecuperacion
    ) -> MensajeRead:
        """Envia un link de un solo uso, sin revelar si el email existe."""
        usuario = self.repository.obtener_por_email(db, datos.email)
        if usuario is not None:
            token = secrets.token_urlsafe(32)
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            ahora = _ahora()
            vence = ahora + timedelta(minutes=settings.recuperacion_minutos_validez)

            self.tokens.invalidar_anteriores(db, usuario.id)
            self.tokens.crear(db, usuario.id, token_hash, vence)
            link = f"{settings.frontend_url.rstrip('/')}/?recuperacion={token}"
            try:
                enviar_link_recuperacion(usuario.email, link)
            except RuntimeError as exc:
                self.tokens.invalidar_anteriores(db, usuario.id)
                raise HTTPException(status_code=503, detail=str(exc)) from exc

        return MensajeRead(mensaje=MENSAJE_RECUPERACION)

    def confirmar_recuperacion(
        self, db: Session, datos: ConfirmarRecuperacion
    ) -> UsuarioRead:
        """Cambia la clave solo con un token vigente y no usado."""
        token_hash = hashlib.sha256(datos.token.encode()).hexdigest()
        actualizado = self.tokens.consumir(
            db, token_hash, hashear(datos.password_nueva), _ahora()
        )
        if actualizado is None:
            raise HTTPException(
                status_code=400, detail="El link de recuperación es inválido o venció"
            )
        return UsuarioRead.model_validate(actualizado)

    def usuario_actual(self, db: Session, token: str) -> UsuarioRead:
        uid = leer_token(token)
        u = self.repository.obtener_por_id(db, uid) if uid else None
        if u is None:
            raise HTTPException(status_code=401, detail="Token invalido o vencido")
        return UsuarioRead.model_validate(u)
