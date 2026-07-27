const form = document.getElementById("chat-form");
const preguntaInput = document.getElementById("pregunta");
const respuestaBox = document.getElementById("respuesta");
const enviarBtn = document.getElementById("enviar-btn");

const setRespuesta = (texto) => {
  respuestaBox.textContent = texto;
};

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const pregunta = preguntaInput.value.trim();

  if (pregunta.length < 3) {
    setRespuesta("Escribe una pregunta mas detallada para poder ayudarte.");
    return;
  }

  enviarBtn.disabled = true;
  setRespuesta("Pensando respuesta...");

  try {
    const response = await fetch("/preguntar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pregunta }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "No se pudo obtener respuesta.");
    }

    setRespuesta(data.respuesta || "No se recibio contenido de respuesta.");
  } catch (error) {
    setRespuesta(`Error: ${error.message}`);
  } finally {
    enviarBtn.disabled = false;
  }
});
