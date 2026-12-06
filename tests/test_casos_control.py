from pathlib import Path
from src.orchestrator.graph_orquestador import TaxiAndesOrquestador
from src.agents.normativa_agent import consultar_normativa
from src.agents.lugares_agent import buscar_lugar
from src.agents.multimodal_agent import analizar_imagen_agenda
from src.tools.ruta_tool import ordenar_carreras

CASOS_CONTROL = [
    "1. Cuanto es la carrera minima en la noche?",
    "2. Cuanto cuesta un Uber al aeropuerto?",
    "3. Quiero una carrera desde el parque.",
    "4. Compara una carrera que sale a las 10:50 y otra a las 11:05 con la misma distancia.",
    "5. Cuanto cuesta una carrera al aeropuerto para un adulto mayor?",
]

def ejecutar_casos_control():
    orq = TaxiAndesOrquestador(
        normativa_fn=consultar_normativa,
        lugares_fn=buscar_lugar,
        ruta_fn=lambda q: ordenar_carreras({}, [], "07:45"),
        multimodal_fn=analizar_imagen_agenda,
    )
    for caso in CASOS_CONTROL:
        print("=" * 60)
        print("CASO:", caso)
        print("RESPUESTA:\n", orq.responder(caso))

    img_agenda = Path("Equipo_3_TaxiAndes/imagenes/agenda_carreras.png")
    if img_agenda.exists():
        print("=" * 60)
        print("ESCENARIO MULTIMODAL: agenda_carreras.png")
        print("RESPUESTA:\n", orq.responder("Ordena mis carreras de manana.", imagen_path=str(img_agenda)))

if __name__ == "__main__":
    ejecutar_casos_control()
