import { useState } from "react";
import { api } from "../api.js";

export default function Tarifario() {
  const [nombre, setNombre] = useState("");
  const [error, setError] = useState("");

  async function descargar() {
    setError("");
    try {
      const blob = await api.descargarPdf(nombre);
      const url = URL.createObjectURL(blob);
      const enlace = document.createElement("a");
      enlace.href = url;
      enlace.download = "tarifario.pdf";
      enlace.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="card">
      <h3>Tarifario en PDF</h3>
      <p className="nota">Genera un PDF con tus clientes y tarifas para enviarlo a quien necesites. El PDF se calcula al momento y no se guarda en el servidor.</p>
      <div className="fila" style={{ marginTop: 12 }}>
        <input placeholder="Tu nombre (opcional, aparece en el PDF)" value={nombre} onChange={(e) => setNombre(e.target.value)} />
        <button className="boton" type="button" onClick={descargar}>Descargar PDF</button>
      </div>
      {error && <p className="error">{error}</p>}
    </div>
  );
}
