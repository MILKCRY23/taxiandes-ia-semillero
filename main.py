from src.orchestrator.graph_orquestador import ejecutar_turno


def main() -> None:
    print("=" * 60)
    print("TaxiAndes - Asistente Conversacional (Quito)")
    print("Escribe tu consulta o 'salir' para terminar.")
    print("Si deseas analizar una imagen, escribe: imagen: ruta/a/imagen.png")
    print("=" * 60)

    historial: list[str] = []

    while True:
        try:
            entrada = input("\nTu: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego.")
            break

        if not entrada:
            continue
        if entrada.lower() in {"salir", "exit", "quit"}:
            print("Hasta luego.")
            break

        ruta_imagen = None
        mensaje = entrada

        if entrada.lower().startswith("imagen:"):
            ruta_imagen = entrada.split(":", 1)[1].strip()
            mensaje = "Analiza esta agenda de carreras y calcula el orden y cobros."

        respuesta = ejecutar_turno(
            mensaje=mensaje,
            historial=historial,
            ruta_imagen=ruta_imagen,
        )

        print(f"\nTaxiAndes: {respuesta}")
        historial.append(f"Usuario: {mensaje}")
        historial.append(f"Asistente: {respuesta}")


if __name__ == "__main__":
    main()
