from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dtos.auth_dto import (
    ConfirmarRecuperacion,
    Credenciales,
    MensajeRead,
    ResetPassword,
    SolicitarRecuperacion,
    TokenRead,
    UsuarioRead,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["autenticacion"])
service = AuthService()


@router.post("/registro", response_model=UsuarioRead, status_code=status.HTTP_201_CREATED)
def registro(datos: Credenciales, db: Session = Depends(get_db)) -> UsuarioRead:
    return service.registrar(db, datos)


@router.post("/login", response_model=TokenRead)
def login(datos: Credenciales, db: Session = Depends(get_db)) -> TokenRead:
    return service.login(db, datos)


@router.post("/reset-password", response_model=UsuarioRead)
def reset_password(datos: ResetPassword, db: Session = Depends(get_db)) -> UsuarioRead:
    return service.resetear_password(db, datos)


@router.post("/recuperacion", response_model=MensajeRead)
def solicitar_recuperacion(
    datos: SolicitarRecuperacion, db: Session = Depends(get_db)
) -> MensajeRead:
    return service.solicitar_recuperacion(db, datos)


@router.post("/recuperacion/confirmar", response_model=UsuarioRead)
def confirmar_recuperacion(
    datos: ConfirmarRecuperacion, db: Session = Depends(get_db)
) -> UsuarioRead:
    return service.confirmar_recuperacion(db, datos)


@router.get("/me", response_model=UsuarioRead)
def me(authorization: str = Header(default=""), db: Session = Depends(get_db)) -> UsuarioRead:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Falta el token")
    return service.usuario_actual(db, authorization.removeprefix("Bearer "))
