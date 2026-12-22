import { useState } from "react";
import { api } from "../api.js";

const VACIO = {
  email: "",
  password: "",
  password_actual: "",
  password_nueva: "",
  token: "",
};

function limpiarUrl() {
  window.history.replaceState({}, "", window.location.pathname);
}

export default function Login({ onEntrar }) {
  const tokenDelLink = new URLSearchParams(window.location.search).get("recuperacion") || "";
  const [modo, setModo] = useState(tokenDelLink ? "nueva-clave" : "login");
  const [f, setF] = useState({ ...VACIO, token: tokenDelLink });
  const [error, setError] = useState("");
  const [ok, setOk] = useState("");

  function volverAlLogin() {
    limpiarUrl();
    setModo("login");
    setF(VACIO);
    setError("");
    setOk("");
  }

  async function enviar(e) {
    e.preventDefault();
    setError("");
    setOk("");
    try {
      if (modo === "registro") {
        await api.registro({ email: f.email, password: f.password });
        const { access_token } = await api.login({ email: f.email, password: f.password });
        localStorage.setItem("token", access_token);
        onEntrar(await api.me());
      } else if (modo === "reset") {
        await api.resetPassword({
          email: f.email,
          password_actual: f.password_actual,
          password_nueva: f.password_nueva,
        });
        setOk("Contraseña actualizada. Ahora ingresá con la nueva.");
        volverAlLogin();
      } else if (modo === "recuperar") {
        await api.recuperar(f.email);
        setOk("Si tu email está registrado, te enviamos un link. Revisá también el spam.");
        setF({ ...VACIO, email: f.email });
      } else if (modo === "nueva-clave") {
        await api.confirmarRecuperacion({
          token: f.token,
          password_nueva: f.password_nueva,
        });
        setOk("Contraseña actualizada. Ingresá con la nueva.");
        volverAlLogin();
      } else {
        const { access_token } = await api.login({ email: f.email, password: f.password });
        localStorage.setItem("token", access_token);
        onEntrar(await api.me());
      }
    } catch (err) {
      setError(err.message);
    }
  }

  const titulos = {
    login: "Ingresá a tu cuenta",
    registro: "Creá tu cuenta",
    reset: "Cambiar contraseña (con la actual)",
    recuperar: "Recuperá tu contraseña",
    "nueva-clave": "Elegí una contraseña nueva",
  };
  const botones = {
    login: "Entrar",
    registro: "Registrarme",
    reset: "Actualizar contraseña",
    recuperar: "Enviar link de recuperación",
    "nueva-clave": "Cambiar contraseña",
  };
  const muestraEmail = modo !== "nueva-clave";

  return (
    <form className="login card" onSubmit={enviar}>
      <h1>HorasClaras</h1>
      <p>{titulos[modo]}</p>

      {muestraEmail && (
        <input
          type="email"
          placeholder="Email"
          value={f.email}
          onChange={(e) => setF({ ...f, email: e.target.value })}
          required
        />
      )}

      {modo === "reset" && (
        <>
          <input
            type="password"
            placeholder="Contraseña actual"
            value={f.password_actual}
            onChange={(e) => setF({ ...f, password_actual: e.target.value })}
            required
            minLength={6}
          />
          <input
            type="password"
            placeholder="Nueva contraseña (mín. 6 caracteres)"
            value={f.password_nueva}
            onChange={(e) => setF({ ...f, password_nueva: e.target.value })}
            required
            minLength={6}
          />
        </>
      )}

      {modo === "nueva-clave" && (
        <input
          type="password"
          placeholder="Nueva contraseña (mín. 6 caracteres)"
          value={f.password_nueva}
          onChange={(e) => setF({ ...f, password_nueva: e.target.value })}
          required
          minLength={6}
        />
      )}

      {(modo === "login" || modo === "registro") && (
        <input
          type="password"
          placeholder="Contraseña (mín. 6 caracteres)"
          value={f.password}
          onChange={(e) => setF({ ...f, password: e.target.value })}
          required
          minLength={6}
        />
      )}

      {error && <p className="error">{error}</p>}
      {ok && <p className="ok">{ok}</p>}

      <button>{botones[modo]}</button>

      {modo === "login" && (
        <>
          <button type="button" className="sec" onClick={() => setModo("registro")}>
            No tengo cuenta → Registrarme
          </button>
          <button type="button" className="sec" onClick={() => setModo("reset")}>
            Cambiar mi contraseña (con la actual)
          </button>
          <button type="button" className="sec" onClick={() => setModo("recuperar")}>
            ¿Olvidaste tu contraseña?
          </button>
        </>
      )}

      {modo !== "login" && (
        <button type="button" className="sec" onClick={volverAlLogin}>
          Volver al login
        </button>
      )}
    </form>
  );
}
