from pathlib import Path

RUTA_GRAFO = Path("Equipo_3_TaxiAndes/datos_mapa/grafo_taxiandes_drive.graphml")

def calcular_cobro(km: float, minutos_espera: float, hora_inicio: str, descuento: bool = False, tarifa_fija: str | None = None) -> str:
    """
    Tool de cobro (Edison / integracion con reglas de Victor):
    Aplica arranque + km + espera, tarifa nocturna, carrera minima, recargos,
    descuento (nunca sobre tarifa fija al aeropuerto) y redondeo.
    """
    # TODO (Edison): implementar formula exacta del tarifario
    return f"[Pendiente Edison - calcular_cobro] km={km}, espera={minutos_espera}, hora={hora_inicio}"

def ordenar_carreras(origen: dict, carreras: list[dict], hora_salida: str) -> str:
    """
    Tool de ruta (Edison Arturo Salinas Cruz):
    Carga grafo_taxiandes_drive.graphml con osmnx (ox.load_graphml), calcula distancias con Dijkstra
    y compara Fuerza Bruta (solucion exacta) contra Vecino Mas Cercano para minimizar km en vacio.
    """
    # TODO (Edison): implementar Dijkstra sobre RUTA_GRAFO + Fuerza Bruta vs Vecino Mas Cercano
    return f"[Pendiente Edison - ordenar_carreras] salida={hora_salida}, total_carreras={len(carreras)}"
