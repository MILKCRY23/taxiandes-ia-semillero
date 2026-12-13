from src.agents.lugares_agent import buscar_lugar
from src.agents.multimodal_agent import analizar_imagen_agenda
from src.agents.normativa_agent import consultar_normativa
from src.orchestrator.graph_orquestador import TaxiAndesOrquestador
from src.tools.ruta_tool import calcular_ruta


def main() -> None:
    print("=" * 60)
    print("TaxiAndes - Asistente Conversacional (Quito)")
    print("Escribe tu consulta o 'salir' para terminar.")
    print("Para analizar una agenda, escribe: imagen: ruta/a/imagen.png")
    print("=" * 60)

    orq = TaxiAndesOrquestador(
        normativa_fn=consultar_normativa,
        lugares_fn=buscar_lugar,
        ruta_fn=lambda q: calcular_ruta.invoke({
            "origen": {"lat": -0.210862, "lon": -78.483207},
            "destino": {"lat": -0.145468, "lon": -78.490646},
        }),
        multimodal_fn=analizar_imagen_agenda,
    )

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

        mensaje = entrada
        if entrada.lower().startswith("imagen:"):
            ruta_img = entrada.split(":", 1)[1].strip()
            mensaje = (
                f"Analiza esta agenda de carreras ({ruta_img}) y calcula el orden y cobros."
            )

        respuesta = orq.responder(
            mensaje,
            thread_id="sesion_interactiva",
        )
        print(f"\nTaxiAndes: {respuesta}")


if __name__ == "__main__":
    main()
