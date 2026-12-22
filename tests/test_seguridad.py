from urllib.parse import parse_qs, urlparse

import pytest
from fastapi.testclient import TestClient

import app.services.auth_service as auth_service_module
from tests.conftest import autenticar, crear_cliente_payload

CLIENTE = crear_cliente_payload()
CRED = {"email": "seguro@mail.com", "password": "secreto123"}

RUTAS_PROTEGIDAS = [
    ("GET", "/api/clientes/", None),
    ("POST", "/api/clientes/", CLIENTE),
    ("GET", "/api/horas/", None),
    (
        "POST",
        "/api/horas/",
        {"cliente_id": 1, "fecha": "2026-05-10", "minutos": 60, "tipo": "facturable"},
    ),
    ("GET", "/api/traducciones/", None),
    (
        "POST",
        "/api/traducciones/",
        {"cliente_id": 1, "fecha": "2026-05-10", "palabras_totales": 100},
    ),
    ("POST", "/api/presupuestos", {"texto": "hola mundo", "cliente_id": 1}),
    ("GET", "/api/calculos/2026-05", None),
    ("GET", "/api/dashboard/2026-05", None),
    ("GET", "/api/tarifario/pdf", None),
    ("POST", "/api/chat", {"mensaje": "hola"}),
    ("GET", "/api/chat/conversacion", None),
]


@pytest.mark.parametrize(("metodo", "ruta", "cuerpo"), RUTAS_PROTEGIDAS)
def test_endpoints_de_negocio_sin_token_401(
    client_anon: TestClient, metodo: str, ruta: str, cuerpo
) -> None:
    respuesta = client_anon.request(metodo, ruta, json=cuerpo)

    assert respuesta.status_code == 401, f"{metodo} {ruta} devolvio {respuesta.status_code}"


def test_token_invalido_401(client_anon: TestClient) -> None:
    respuesta = client_anon.get(
        "/api/clientes/", headers={"Authorization": "Bearer token-inventado"}
    )

    assert respuesta.status_code == 401


def test_endpoints_publicos_siguen_abiertos(client_anon: TestClient) -> None:
    assert client_anon.get("/health").status_code == 200
    assert client_anon.post("/api/auth/login", json={"email": "x@y.com", "password": "secreto123"}).status_code == 401
    # La lista de espera se puede usar sin cuenta (alta publica).
    assert client_anon.post("/api/waitlist", json={"email": "publico@mail.com"}).status_code == 201


def test_aislamiento_entre_usuarios(client: TestClient) -> None:
    token_a = client.headers["Authorization"]

    cliente_a = client.post("/api/clientes/", json=crear_cliente_payload("Cliente A")).json()
    traduccion_a = client.post(
        "/api/traducciones/",
        json={
            "cliente_id": cliente_a["id"],
            "fecha": "2026-05-10",
            "palabras_totales": 1000,
            "palabras_repetidas": 200,
        },
    ).json()

    # Otro usuario no ve ni toca los datos del primero.
    autenticar(client, "otro@mail.com", "secreto123")
    assert client.get("/api/clientes/").json() == []
    assert client.get("/api/traducciones/").json() == []
    assert client.get(f"/api/clientes/{cliente_a['id']}").status_code == 404
    assert client.patch(f"/api/clientes/{cliente_a['id']}", json={"tarifa": "9.99"}).status_code == 404
    assert client.delete(f"/api/clientes/{cliente_a['id']}").status_code == 404
    assert client.get(f"/api/traducciones/{traduccion_a['id']}").status_code == 404
    assert client.delete(f"/api/traducciones/{traduccion_a['id']}").status_code == 404

    # Tampoco puede colgar datos de un cliente ajeno.
    respuesta = client.post(
        "/api/traducciones/",
        json={"cliente_id": cliente_a["id"], "fecha": "2026-05-10", "palabras_totales": 10},
    )
    assert respuesta.status_code == 404

    # Los calculos y el tarifario solo incluyen datos propios.
    assert client.get("/api/calculos/2026-05").json()["clientes"] == []
    assert client.get("/api/tarifario/pdf").content.startswith(b"%PDF")

    # Dos usuarios pueden tener un cliente con el mismo nombre.
    assert (
        client.post("/api/clientes/", json=crear_cliente_payload("Cliente A")).status_code
        == 201
    )

    # El primero sigue viendo lo suyo intacto.
    client.headers["Authorization"] = token_a
    assert client.get(f"/api/clientes/{cliente_a['id']}").status_code == 200
    assert client.get(f"/api/traducciones/{traduccion_a['id']}").status_code == 200


def test_maximo_de_clientes_es_por_usuario(client: TestClient) -> None:
    for i in range(10):
        assert (
            client.post(
                "/api/clientes/", json=crear_cliente_payload(f"Cliente {i}")
            ).status_code
            == 201
        )

    autenticar(client, "otro@mail.com", "secreto123")

    assert (
        client.post("/api/clientes/", json=crear_cliente_payload("Cliente Ajeno")).status_code
        == 201
    )


def test_secret_key_no_tiene_default_predecible() -> None:
    from app.core.config import Settings

    ajustes = Settings()
    assert ajustes.secret_key != "cambiar-en-produccion-usar-.env"
    assert ajustes.secret_key_efectiva


def test_produccion_exige_secret_key() -> None:
    from app.core.config import Settings

    with pytest.raises(RuntimeError):
        Settings(entorno="produccion", secret_key="").secret_key_efectiva


def test_recuperacion_no_expone_token_ni_cuenta(
    client_anon: TestClient, monkeypatch
) -> None:
    enviados: list[tuple[str, str]] = []
    monkeypatch.setattr(
        auth_service_module,
        "enviar_link_recuperacion",
        lambda destino, link: enviados.append((destino, link)),
    )
    client_anon.post("/api/auth/registro", json=CRED)
    client_anon.post(
        "/api/auth/registro", json={"email": "otro@mail.com", "password": "secreto123"}
    )

    existente = client_anon.post("/api/auth/recuperacion", json={"email": CRED["email"]})
    inexistente = client_anon.post(
        "/api/auth/recuperacion", json={"email": "nadie@mail.com"}
    )

    assert existente.status_code == inexistente.status_code == 200
    assert existente.json() == inexistente.json()
    assert "token" not in existente.text.lower()
    assert "http" not in existente.text.lower()
    assert "recuperacion=" not in existente.text.lower()
    assert len(enviados) == 1
    assert enviados[0][0] == CRED["email"]

    token = parse_qs(urlparse(enviados[0][1]).query)["recuperacion"][0]
    assert (
        client_anon.post(
            "/api/auth/recuperacion/confirmar",
            json={"token": token, "password_nueva": "nueva123"},
        ).status_code
        == 200
    )
    # El token era de CRED: no podia cambiar la clave del otro usuario.
    assert (
        client_anon.post(
            "/api/auth/login", json={"email": "otro@mail.com", "password": "secreto123"}
        ).status_code
        == 200
    )
