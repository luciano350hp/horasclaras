import secrets
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Si no hay SECRET_KEY configurada en desarrollo, se usa una efimera distinta en
# cada arranque. Nunca hay una clave fija predecible en el codigo.
_SECRETO_EFIMERO = secrets.token_urlsafe(48)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    entorno: str = "desarrollo"
    secret_key: str = ""
    token_horas_validez: int = 24
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Recuperacion de contraseña (CU-01). El link viaja por correo y vence pronto.
    recuperacion_minutos_validez: int = 30
    frontend_url: str = "http://localhost:5173"

    # SMTP con SSL (puerto 465 por defecto). Si falta en desarrollo se imprime el link.
    smtp_host: str = ""
    smtp_puerto: int = 465
    smtp_usuario: str = ""
    smtp_password: str = ""
    correo_remitente: str = "HorasClaras <no-reply@horasclaras.local>"

    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-20b"
    embeddings_backend: str = "fastembed"  # "fastembed" o "hash" (sin descargas)
    chroma_dir: str = str(BASE_DIR / "data" / "chroma")

    database_url: str = f"sqlite:///{BASE_DIR / 'horasclaras.db'}"

    @property
    def secret_key_efectiva(self) -> str:
        """Clave con la que se firman los tokens.

        En produccion SECRET_KEY es obligatoria: si falta, la app no arranca.
        En desarrollo se genera una aleatoria por proceso (los tokens se
        invalidan al reiniciar, lo cual es seguro).
        """
        if self.secret_key:
            return self.secret_key
        if self.entorno.strip().lower() in {"produccion", "production", "prod"}:
            raise RuntimeError(
                "SECRET_KEY es obligatoria cuando ENTORNO=produccion. "
                "Definila en el archivo .env."
            )
        return _SECRETO_EFIMERO

    @property
    def cors_origins_lista(self) -> list[str]:
        return [origen.strip() for origen in self.cors_origins.split(",") if origen.strip()]

    @property
    def database_url_resuelta(self) -> str:
        """Ancla las rutas SQLite relativas a BASE_DIR, no al cwd.

        "sqlite:///./x.db" y "sqlite:////abs/x.db" no se distinguen por numero de
        barras: la diferencia es si el path es absoluto. as_posix() porque en
        Windows str(Path) devuelve backslashes y SQLite no los acepta en la URL.
        """
        url = self.database_url
        if not url.startswith("sqlite:///"):
            return url
        ruta = Path(url.removeprefix("sqlite:///"))
        if not ruta.is_absolute():
            ruta = BASE_DIR / ruta
        return f"sqlite:///{ruta.as_posix()}"


settings = Settings()
