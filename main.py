from orquestador import AgenteOrquestador

def main():
    agente = AgenteOrquestador()

    # Ejecutar el agente con un ejemplo de entrada
    pregunta = "Explica  un tema en nivel basico."
    respuesta_final = agente.agente.invoke({"messages": [("user", pregunta)]})
    mensajes = respuesta_final.get("messages", [])
    if mensajes:
        print(mensajes[-1].content)
    else:
        print(respuesta_final)

if __name__ == "__main__":
    main()