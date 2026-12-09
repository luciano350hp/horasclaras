from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import usuario_actual
from app.dtos.auth_dto import UsuarioRead
from app.dtos.traduccion_dto import TraduccionCreate, TraduccionRead
from app.services.traduccion_service import TraduccionService

router = APIRouter(prefix="/api/traducciones", tags=["traducciones"])
service = TraduccionService()


@router.get("/", response_model=list[TraduccionRead])
def listar(
    cliente_id: int | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    usuario: UsuarioRead = Depends(usuario_actual),
) -> list[TraduccionRead]:
    return service.listar(db, usuario.id, cliente_id=cliente_id, skip=skip, limit=limit)


@router.post("/", response_model=TraduccionRead, status_code=status.HTTP_201_CREATED)
def crear(
    datos: TraduccionCreate,
    db: Session = Depends(get_db),
    usuario: UsuarioRead = Depends(usuario_actual),
) -> TraduccionRead:
    return service.crear(db, usuario.id, datos)


@router.get("/{traduccion_id}", response_model=TraduccionRead)
def obtener(
    traduccion_id: int,
    db: Session = Depends(get_db),
    usuario: UsuarioRead = Depends(usuario_actual),
) -> TraduccionRead:
    return service.obtener(db, usuario.id, traduccion_id)


@router.delete("/{traduccion_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar(
    traduccion_id: int,
    db: Session = Depends(get_db),
    usuario: UsuarioRead = Depends(usuario_actual),
) -> None:
    service.eliminar(db, usuario.id, traduccion_id)
