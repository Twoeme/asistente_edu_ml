from __future__ import annotations

from microgrades_agent.orchestrator import AgenteOrquestador


def ejecutar_pregunta(orquestador: AgenteOrquestador, pregunta: str) -> str:
    respuesta = orquestador.agente.invoke({"messages": [("user", pregunta)]})
    mensajes = respuesta.get("messages", [])
    if not mensajes:
        return str(respuesta)
    return str(mensajes[-1].content)


def main() -> None:
    orquestador = AgenteOrquestador()
    print("Agente Microgrades LAB listo. Escribe tu pregunta ('salir' para terminar).")
    while True:
        pregunta = input("> ").strip()
        if pregunta.lower() in {"salir", "exit", "quit"}:
            print("Sesion finalizada.")
            break
        if not pregunta:
            print("Ingresa una pregunta valida.")
            continue
        print(ejecutar_pregunta(orquestador, pregunta))


if __name__ == "__main__":
    main()

