from dataclasses import dataclass
from typing import Optional

@dataclass
class LugarResultado:
    nombre_lugar: str
    tipo_ficha: str
    lat: Optional[float] = None
    lon: Optional[float] = None
    detalle: str = ""

@dataclass
class RutaResultado:
    origen: str
    destino: str
    distancia_km: Optional[float] = None
    duracion_estimada: Optional[str] = None
    algoritmo_usado: str = "Dijkstra"
    resumen_ruta: str = ""
