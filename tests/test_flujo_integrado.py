from src.orchestrator.graph_orquestador import TaxiAndesOrquestador
from src.agents.normativa_agent import consultar_normativa
from src.agents.lugares_agent import buscar_lugar
from src.agents.multimodal_agent import analizar_imagen_agenda
from src.tools.ruta_tool import ordenar_carreras

def main():
    orq = TaxiAndesOrquestador(
        normativa_fn=consultar_normativa,
        lugares_fn=buscar_lugar,
        ruta_fn=lambda q: ordenar_carreras({}, [], "07:45"),
        multimodal_fn=analizar_imagen_agenda,
    )
    print(orq.responder("Cual es la carrera minima en la noche en Quito?"))

if __name__ == "__main__":
    main()
