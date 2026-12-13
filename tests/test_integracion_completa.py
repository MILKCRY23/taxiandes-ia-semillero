import time

from src.agents.lugares_agent import buscar_lugar
from src.agents.multimodal_agent import analizar_imagen_agenda
from src.agents.normativa_agent import consultar_normativa
from src.orchestrator.graph_orquestador import TaxiAndesOrquestador
from src.tools.ruta_tool import calcular_ruta


def main() -> None:
    orq = TaxiAndesOrquestador(
        normativa_fn=consultar_normativa,
        lugares_fn=buscar_lugar,
        ruta_fn=lambda q: calcular_ruta.invoke({
            "origen": {"lat": -0.210862, "lon": -78.483207},
            "destino": {"lat": -0.145460, "lon": -78.490646},
        }),
        multimodal_fn=analizar_imagen_agenda,
    )

    resp_lugar = orq.responder(
        "¿Dónde queda el estacionamiento del aeropuerto y cuál es la ruta?",
        thread_id="demo_1",
    )
    print("=== RESPUESTA ORQUESTADOR (LUGAR + RUTA) ===")
    print(resp_lugar)

    time.sleep(35)

    resp_norm = orq.responder(
        "¿Cuál es la tarifa mínima en Quito?",
        thread_id="demo_1",
    )
    print("=== RESPUESTA ORQUESTADOR (NORMATIVA + HISTORIAL) ===")
    print(resp_norm)


if __name__ == "__main__":
    main()
