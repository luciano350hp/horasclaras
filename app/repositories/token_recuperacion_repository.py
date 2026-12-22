from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.entities.token_recuperacion import TokenRecuperacion
from app.entities.usuario import Usuario


class TokenRecuperacionRepository:
    """CRUD de tokens de recuperacion. Nunca lanza HTTPException."""

    def crear(
        self,
        db: Session,
        usuario_id: int,
        token_hash: str,
        expira_en: datetime,
    ) -> TokenRecuperacion:
        token = TokenRecuperacion(
            usuario_id=usuario_id, token_hash=token_hash, expira_en=expira_en
        )
        db.add(token)
        db.commit()
        db.refresh(token)
        return token

    def invalidar_anteriores(self, db: Session, usuario_id: int) -> None:
        stmt = select(TokenRecuperacion).where(
            TokenRecuperacion.usuario_id == usuario_id,
            TokenRecuperacion.usado_en.is_(None),
        )
        for token in db.execute(stmt).scalars().all():
            db.delete(token)
        db.commit()

    def obtener_vigente(
        self, db: Session, token_hash: str, ahora: datetime
    ) -> TokenRecuperacion | None:
        stmt = select(TokenRecuperacion).where(
            TokenRecuperacion.token_hash == token_hash,
            TokenRecuperacion.usado_en.is_(None),
            TokenRecuperacion.expira_en > ahora,
        )
        return db.execute(stmt).scalar_one_or_none()

    def consumir(
        self,
        db: Session,
        token_hash: str,
        password_hash: str,
        ahora: datetime,
    ) -> Usuario | None:
        """Cambia la clave y consume el token en una sola transaccion.

        Devuelve None si el token no existe, ya se uso o vencio.
        """
        token = self.obtener_vigente(db, token_hash, ahora)
        if token is None:
            return None
        usuario = db.get(Usuario, token.usuario_id)
        if usuario is None:
            return None

        # Un solo uso para toda la cuenta: ningun otro link queda abierto.
        vigentes = db.execute(
            select(TokenRecuperacion).where(
                TokenRecuperacion.usuario_id == token.usuario_id,
                TokenRecuperacion.usado_en.is_(None),
            )
        ).scalars().all()
        for otro in vigentes:
            otro.usado_en = ahora

        usuario.password_hash = password_hash
        db.commit()
        db.refresh(usuario)
        return usuario
