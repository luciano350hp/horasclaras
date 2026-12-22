import smtplib
from email.message import EmailMessage

from app.core.config import settings


class CorreoService:
    """Envia el link de recuperacion por SMTP SSL.

    En desarrollo, sin SMTP configurado, imprime el link en la consola para
    poder probar el flujo. En produccion falla en vez de inventar un link.
    """

    def enviar_link_recuperacion(self, destinatario: str, link: str) -> None:
        minutos = settings.recuperacion_minutos_validez

        if not settings.smtp_host:
            if settings.entorno.strip().lower() in {"produccion", "production", "prod"}:
                raise RuntimeError(
                    "SMTP_HOST no configurado: no se puede enviar el link de recuperacion"
                )
            print(f"[RECUPERACION] Para {destinatario}: {link}")
            return

        mensaje = EmailMessage()
        mensaje["Subject"] = "Recupera tu contraseña de HorasClaras"
        mensaje["From"] = (
            settings.correo_remitente
            or settings.smtp_usuario
            or "HorasClaras <no-reply@horasclaras.local>"
        )
        mensaje["To"] = destinatario
        mensaje.set_content(
            "Hola:\n\n"
            "Entrá a este link para elegir una contraseña nueva:\n"
            f"{link}\n\n"
            f"El link vence en {minutos} minutos y sirve una sola vez. "
            "Si no fuiste vos, ignorá este mensaje.\n"
        )

        with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_puerto, timeout=10) as smtp:
            if settings.smtp_usuario:
                smtp.login(settings.smtp_usuario, settings.smtp_password)
            smtp.send_message(mensaje)


correo = CorreoService()


def enviar_link_recuperacion(destinatario: str, link: str) -> None:
    correo.enviar_link_recuperacion(destinatario, link)
