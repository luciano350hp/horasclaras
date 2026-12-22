from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.orm import Session

import app.services.auth_service as auth_service_module
from app.core.config import settings
from app.core.database import Base
from app.dtos.auth_dto import ConfirmarRecuperacion, Credenciales, SolicitarRecuperacion
from app.entities.token_recuperacion import TokenRecuperacion  # noqa: F401
from app.repositories.token_recuperacion_repository import TokenRecuperacionRepository
from app.repositories.usuario_repository import UsuarioRepository
from app.services.auth_service import MENSAJE_RECUPERACION, AuthService
from app.services.correo_service import CorreoService

CRED = {"email": "recuperar@mail.com", "password": "secreto123"}


def _ahora() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def test_tabla_de_recuperacion_esta_registrada() -> None:
    assert "tokens_recuperacion" in Base.metadata.tables


def test_modulo_de_recuperacion_carga(client_anon: TestClient) -> None:
    assert client_anon.get("/health").status_code == 200


def test_repository_consumir_cambia_clave_y_no_reutiliza(db_session: Session) -> None:
    usuarios = UsuarioRepository()
    tokens = TokenRecuperacionRepository()
    usuario = usuarios.crear(db_session, CRED["email"], "hash-inicial")
    token = tokens.crear(db_session, usuario.id, "a" * 64, _ahora() + timedelta(minutes=30))

    primero = tokens.consumir(db_session, token.token_hash, "hash-nuevo", _ahora())
    segundo = tokens.consumir(db_session, token.token_hash, "hash-otro", _ahora())

    assert primero is not None
    assert segundo is None
    db_session.refresh(usuario)
    assert usuario.password_hash == "hash-nuevo"


def test_correo_sin_smtp_imprime_link_en_desarrollo(monkeypatch, capsys) -> None:
    monkeypatch.setattr(settings, "smtp_host", "")
    monkeypatch.setattr(settings, "entorno", "desarrollo")
    link = "http://localhost:5173/?recuperacion=token-de-prueba"

    CorreoService().enviar_link_recuperacion("x@y.com", link)

    assert link in capsys.readouterr().out


def test_correo_sin_smtp_falla_en_produccion(monkeypatch) -> None:
    monkeypatch.setattr(settings, "smtp_host", "")
    monkeypatch.setattr(settings, "entorno", "produccion")

    with pytest.raises(RuntimeError, match="SMTP_HOST"):
        CorreoService().enviar_link_recuperacion("x@y.com", "http://x/?recuperacion=abc")


@pytest.fixture
def correos_enviados(monkeypatch):
    enviados: list[tuple[str, str]] = []
    monkeypatch.setattr(
        auth_service_module,
        "enviar_link_recuperacion",
        lambda destino, link: enviados.append((destino, link)),
    )
    return enviados


def _token_de(enviados: list[tuple[str, str]], indice: int = 0) -> str:
    assert len(enviados) > indice
    return parse_qs(urlparse(enviados[indice][1]).query)["recuperacion"][0]


def test_solicitar_recuperacion_no_devuelve_token(db_session, correos_enviados) -> None:
    service = AuthService()
    service.registrar(db_session, Credenciales(**CRED))

    respuesta = service.solicitar_recuperacion(
        db_session, SolicitarRecuperacion(email=CRED["email"])
    )

    assert respuesta.mensaje == MENSAJE_RECUPERACION
    assert "token" not in respuesta.model_dump()
    assert "link" not in respuesta.model_dump()
    assert correos_enviados[0][0] == CRED["email"]
    assert _token_de(correos_enviados)


def test_solicitar_para_email_inexistente_da_el_mismo_mensaje(
    db_session, correos_enviados
) -> None:
    respuesta = AuthService().solicitar_recuperacion(
        db_session, SolicitarRecuperacion(email="nadie@mail.com")
    )

    assert respuesta.mensaje == MENSAJE_RECUPERACION
    assert correos_enviados == []


def test_solicitar_con_email_invalido_422() -> None:
    with pytest.raises(ValidationError):
        SolicitarRecuperacion(email="no-es-un-email")


def test_recuperacion_cambia_la_clave(db_session, correos_enviados) -> None:
    service = AuthService()
    service.registrar(db_session, Credenciales(**CRED))
    service.solicitar_recuperacion(db_session, SolicitarRecuperacion(email=CRED["email"]))

    respuesta = service.confirmar_recuperacion(
        db_session,
        ConfirmarRecuperacion(token=_token_de(correos_enviados), password_nueva="nueva123"),
    )

    assert respuesta.email == CRED["email"]
    with pytest.raises(HTTPException) as vieja:
        service.login(db_session, Credenciales(**CRED))
    assert vieja.value.status_code == 401
    assert service.login(
        db_session, Credenciales(email=CRED["email"], password="nueva123")
    ).access_token


def test_token_usado_no_sirve(db_session, correos_enviados) -> None:
    service = AuthService()
    service.registrar(db_session, Credenciales(**CRED))
    service.solicitar_recuperacion(db_session, SolicitarRecuperacion(email=CRED["email"]))
    datos = ConfirmarRecuperacion(
        token=_token_de(correos_enviados), password_nueva="nueva123"
    )

    service.confirmar_recuperacion(db_session, datos)
    with pytest.raises(HTTPException) as segunda:
        service.confirmar_recuperacion(db_session, datos)
    assert segunda.value.status_code == 400


def test_segundo_link_invalida_el_primero(db_session, correos_enviados) -> None:
    service = AuthService()
    service.registrar(db_session, Credenciales(**CRED))
    solicitud = SolicitarRecuperacion(email=CRED["email"])
    service.solicitar_recuperacion(db_session, solicitud)
    service.solicitar_recuperacion(db_session, solicitud)

    with pytest.raises(HTTPException) as primero:
        service.confirmar_recuperacion(
            db_session,
            ConfirmarRecuperacion(
                token=_token_de(correos_enviados, 0), password_nueva="nueva123"
            ),
        )
    assert primero.value.status_code == 400
    assert service.confirmar_recuperacion(
        db_session,
        ConfirmarRecuperacion(
            token=_token_de(correos_enviados, 1), password_nueva="nueva123"
        ),
    ).email == CRED["email"]


def test_token_vencido_400(db_session, correos_enviados, monkeypatch) -> None:
    monkeypatch.setattr(settings, "recuperacion_minutos_validez", -1)
    service = AuthService()
    service.registrar(db_session, Credenciales(**CRED))
    service.solicitar_recuperacion(db_session, SolicitarRecuperacion(email=CRED["email"]))

    with pytest.raises(HTTPException) as vencido:
        service.confirmar_recuperacion(
            db_session,
            ConfirmarRecuperacion(
                token=_token_de(correos_enviados), password_nueva="nueva123"
            ),
        )
    assert vencido.value.status_code == 400


def test_token_falso_400(db_session) -> None:
    with pytest.raises(HTTPException) as falso:
        AuthService().confirmar_recuperacion(
            db_session,
            ConfirmarRecuperacion(token="token-falso", password_nueva="nueva123"),
        )
    assert falso.value.status_code == 400


def test_confirmar_sin_token_o_con_clave_corta_422() -> None:
    with pytest.raises(ValidationError):
        ConfirmarRecuperacion(password_nueva="nueva123")
    with pytest.raises(ValidationError):
        ConfirmarRecuperacion(token="a" * 43, password_nueva="123")


def test_produccion_sin_smtp_503(db_session, monkeypatch) -> None:
    monkeypatch.setattr(settings, "smtp_host", "")
    monkeypatch.setattr(settings, "entorno", "produccion")
    service = AuthService()
    service.registrar(db_session, Credenciales(**CRED))

    with pytest.raises(HTTPException) as sin_smtp:
        service.solicitar_recuperacion(
            db_session, SolicitarRecuperacion(email=CRED["email"])
        )
    assert sin_smtp.value.status_code == 503


def test_endpoint_solicitar_no_devuelve_token(
    client_anon: TestClient, correos_enviados
) -> None:
    client_anon.post("/api/auth/registro", json=CRED)

    respuesta = client_anon.post("/api/auth/recuperacion", json={"email": CRED["email"]})

    assert respuesta.status_code == 200
    assert "token" not in respuesta.json()
    assert "link" not in respuesta.json()
    assert _token_de(correos_enviados)


def test_endpoint_recuperacion_completa(
    client_anon: TestClient, correos_enviados
) -> None:
    client_anon.post("/api/auth/registro", json=CRED)
    client_anon.post("/api/auth/recuperacion", json={"email": CRED["email"]})
    token = _token_de(correos_enviados)

    confirmar = client_anon.post(
        "/api/auth/recuperacion/confirmar",
        json={"token": token, "password_nueva": "nueva123"},
    )

    assert confirmar.status_code == 200
    assert client_anon.post("/api/auth/login", json=CRED).status_code == 401
    assert (
        client_anon.post(
            "/api/auth/login", json={**CRED, "password": "nueva123"}
        ).status_code
        == 200
    )


def test_endpoint_token_falso_400(client_anon: TestClient) -> None:
    respuesta = client_anon.post(
        "/api/auth/recuperacion/confirmar",
        json={"token": "token-falso", "password_nueva": "nueva123"},
    )
    assert respuesta.status_code == 400
