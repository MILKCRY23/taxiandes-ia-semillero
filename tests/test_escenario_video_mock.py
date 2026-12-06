from pathlib import Path
from src.orchestrator.graph_orquestador import TaxiAndesOrquestador
from src.agents.multimodal_agent import analizar_imagen_agenda

def mock_normativa(consulta: str) -> str:
    q = consulta.lower()
    if "uber" in q:
        return "No tengo esa informacion en la Ordenanza Tarifaria ni en el Reglamento de TaxiAndes."
    if "minima" in q and "noche" in q:
        return "Ordenanza Tarifaria Seccion 4: La carrera minima nocturna es USD 1,75."
    if "aeropuerto" in q and ("adulto" in q or "mayor" in q or "descuento" in q):
        return "Ordenanza Tarifaria: La tarifa al aeropuerto de Tababela es fija de USD 26,00 y nunca admite descuentos (tampoco adulto mayor)."
    if "10:50" in q or "11:05" in q:
        return "Ordenanza Tarifaria: La tarifa diurna y nocturna se define por la hora de inicio de la carrera; a las 10:50 y 11:05 aplican tramos horarios distintos segun el tarifario."
    return "Ordenanza Tarifaria y Reglamento: Adulto mayor 50% descuento (excepto tarifa fija aeropuerto USD 26,00); recargo terminal USD 1,00; maximo 2 maletas grandes (Seccion 7), segunda maleta grande recargo USD 0,50."

def mock_lugares(consulta: str) -> str:
    if "el parque" in consulta.lower() and "carolina" not in consulta.lower() and "ejido" not in consulta.lower():
        return "AMBIGUEDAD: Existen varios parques en Quito (Parque La Carolina, Parque El Ejido, Parque Metropolitano Sur, Parque de la Mujer, entre otros). Solicitar al usuario que especifique cual."
    return "Lugares y coordenadas cargados desde fichas_lugares_referencia.txt y fichas_estacionamientos_taxis.txt."

def mock_ruta(consulta: str) -> str:
    return (
        "Algoritmo: Dijkstra sobre grafo_taxiandes_drive.graphml + Fuerza Bruta (120 ordenes) vs Vecino Mas Cercano.\n"
        "Orden sugerido (ejemplo simulado): Luis -> Marta -> Ana -> Jorge -> Sra. Carmen.\n"
        "Ahorro de km en vacio logrado frente al orden original de la agenda."
    )

def main():
    orq = TaxiAndesOrquestador(
        normativa_fn=mock_normativa,
        lugares_fn=mock_lugares,
        ruta_fn=mock_ruta,
        multimodal_fn=analizar_imagen_agenda,
    )

    print("=== PRUEBA CASOS DE CONTROL (MOCK) ===")
    for pregunta in [
        "Cuanto es la carrera minima en la noche?",
        "Cuanto cuesta un Uber al aeropuerto?",
        "Quiero una carrera desde el parque.",
        "Una carrera sale a las 10:50 y otra a las 11:05 con la misma distancia.",
        "Cuanto cuesta una carrera al aeropuerto para un adulto mayor?",
    ]:
        print("\nP:", pregunta)
        print("R:", orq.responder(pregunta))

    img = Path("Equipo_3_TaxiAndes/imagenes/agenda_carreras.png")
    if img.exists():
        print("\n=== ESCENARIO AGENDA_CARRERAS.PNG (MULTIMODAL REAL + MOCKS) ===")
        print(orq.responder("Ordena mis carreras de manana.", imagen_path=str(img)))

if __name__ == "__main__":
    main()
