from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.entities.cliente import Cliente


class ClienteRepository:
    def listar(
        self, db: Session, usuario_id: int, skip: int = 0, limit: int = 100
    ) -> list[Cliente]:
        stmt = (
            select(Cliente)
            .where(Cliente.usuario_id == usuario_id)
            .order_by(Cliente.id)
            .offset(skip)
            .limit(limit)
        )
        return list(db.execute(stmt).scalars().all())

    def contar(self, db: Session, usuario_id: int) -> int:
        stmt = (
            select(func.count())
            .select_from(Cliente)
            .where(Cliente.usuario_id == usuario_id)
        )
        return db.execute(stmt).scalar_one()

    def obtener_por_id(self, db: Session, usuario_id: int, cliente_id: int) -> Cliente | None:
        stmt = select(Cliente).where(
            Cliente.id == cliente_id, Cliente.usuario_id == usuario_id
        )
        return db.execute(stmt).scalar_one_or_none()

    def obtener_por_nombre(
        self, db: Session, usuario_id: int, nombre: str
    ) -> Cliente | None:
        stmt = select(Cliente).where(
            Cliente.usuario_id == usuario_id, Cliente.nombre == nombre
        )
        return db.execute(stmt).scalars().first()

    def crear(self, db: Session, usuario_id: int, datos: dict) -> Cliente:
        cliente = Cliente(usuario_id=usuario_id, **datos)
        db.add(cliente)
        db.commit()
        db.refresh(cliente)
        return cliente

    def actualizar(self, db: Session, cliente: Cliente, datos: dict) -> Cliente:
        for campo, valor in datos.items():
            setattr(cliente, campo, valor)
        db.commit()
        db.refresh(cliente)
        return cliente

    def eliminar(self, db: Session, cliente: Cliente) -> None:
        db.delete(cliente)
        db.commit()
