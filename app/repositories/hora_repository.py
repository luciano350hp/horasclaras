from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.entities.hora import Hora


class HoraRepository:
    def listar(
        self,
        db: Session,
        usuario_id: int,
        cliente_id: int | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Hora]:
        stmt = (
            select(Hora)
            .where(Hora.usuario_id == usuario_id)
            .order_by(Hora.id)
        )
        if cliente_id is not None:
            stmt = stmt.where(Hora.cliente_id == cliente_id)
        stmt = stmt.offset(skip).limit(limit)
        return list(db.execute(stmt).scalars().all())

    def obtener_por_id(self, db: Session, usuario_id: int, hora_id: int) -> Hora | None:
        stmt = select(Hora).where(Hora.id == hora_id, Hora.usuario_id == usuario_id)
        return db.execute(stmt).scalar_one_or_none()

    def crear(self, db: Session, usuario_id: int, datos: dict) -> Hora:
        hora = Hora(usuario_id=usuario_id, **datos)
        db.add(hora)
        db.commit()
        db.refresh(hora)
        return hora

    def eliminar(self, db: Session, hora: Hora) -> None:
        db.delete(hora)
        db.commit()

    def listar_del_mes(
        self, db: Session, usuario_id: int, desde: date, hasta: date
    ) -> list[Hora]:
        stmt = select(Hora).where(
            Hora.usuario_id == usuario_id, Hora.fecha >= desde, Hora.fecha < hasta
        )
        return list(db.execute(stmt).scalars().all())
