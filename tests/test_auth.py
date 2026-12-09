from fastapi.testclient import TestClient

CRED = {"email": "luciano@mail.com", "password": "secreto123"}


def test_registro_y_login(client_anon: TestClient) -> None:
    assert client_anon.post("/api/auth/registro", json=CRED).status_code == 201
    r = client_anon.post("/api/auth/login", json=CRED)
    assert r.status_code == 200
    token = r.json()["access_token"]
    me = client_anon.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.json()["email"] == "luciano@mail.com"


def test_no_devuelve_password(client_anon: TestClient) -> None:
    assert "password" not in client_anon.post("/api/auth/registro", json=CRED).json()


def test_registro_duplicado_409(client_anon: TestClient) -> None:
    client_anon.post("/api/auth/registro", json=CRED)
    assert client_anon.post("/api/auth/registro", json=CRED).status_code == 409


def test_login_incorrecto_401(client_anon: TestClient) -> None:
    client_anon.post("/api/auth/registro", json=CRED)
    assert (
        client_anon.post("/api/auth/login", json={**CRED, "password": "otraotra"}).status_code
        == 401
    )
    assert (
        client_anon.post(
            "/api/auth/login", json={"email": "x@y.com", "password": "secreto123"}
        ).status_code
        == 401
    )


def test_password_corta_422(client_anon: TestClient) -> None:
    assert client_anon.post("/api/auth/registro", json={**CRED, "password": "123"}).status_code == 422


def test_me_sin_token_o_falso_401(client_anon: TestClient) -> None:
    assert client_anon.get("/api/auth/me").status_code == 401
    assert client_anon.get("/api/auth/me", headers={"Authorization": "Bearer falso"}).status_code == 401


def test_reset_exige_password_actual(client_anon: TestClient) -> None:
    client_anon.post("/api/auth/registro", json=CRED)

    # Con la contrasena actual equivocada no se puede cambiar.
    r = client_anon.post(
        "/api/auth/reset-password",
        json={"email": CRED["email"], "password_actual": "incorrecta", "password_nueva": "nueva123"},
    )
    assert r.status_code == 401
    assert client_anon.post("/api/auth/login", json=CRED).status_code == 200


def test_reset_con_password_actual_cambia_la_clave(client_anon: TestClient) -> None:
    client_anon.post("/api/auth/registro", json=CRED)

    r = client_anon.post(
        "/api/auth/reset-password",
        json={
            "email": CRED["email"],
            "password_actual": CRED["password"],
            "password_nueva": "nueva123",
        },
    )
    assert r.status_code == 200
    assert client_anon.post("/api/auth/login", json=CRED).status_code == 401
    assert (
        client_anon.post(
            "/api/auth/login", json={**CRED, "password": "nueva123"}
        ).status_code
        == 200
    )


def test_reset_de_email_inexistente_401(client_anon: TestClient) -> None:
    r = client_anon.post(
        "/api/auth/reset-password",
        json={"email": "nadie@mail.com", "password_actual": "secreto123", "password_nueva": "nueva123"},
    )
    assert r.status_code == 401
