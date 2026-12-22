from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


def _ahora() -> datetime:
    """UTC naive, igual que el resto del proyecto."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class TokenRecuperacion(Base):
    """Token de un solo uso para recuperar la contraseña.

    Nunca guarda el token en texto plano: solo su hash SHA-256.
    """

    __tablename__ = "tokens_recuperacion"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False, index=True
    )
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=_ahora)
    expira_en: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    usado_en: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
