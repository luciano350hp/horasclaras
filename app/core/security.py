from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dtos.auth_dto import UsuarioRead
from app.services.auth_service import AuthService

service = AuthService()


def usuario_actual(
    authorization: str = Header(default=""),
    db: Session = Depends(get_db),
) -> UsuarioRead:
    """Dependencia de autenticacion: resuelve el usuario dueno del token Bearer.

    Todos los endpoints de negocio la usan con ``Depends(usuario_actual)``.
    Si falta el encabezado, el token es invalido o vencio, responde 401.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Falta el token de autenticacion",
        )
    token = authorization.removeprefix("Bearer ").strip()
    return service.usuario_actual(db, token)
