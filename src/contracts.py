from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class LugarResultado:
    nombre_lugar: str
    tipo_ficha: str
    lat: Optional[float] = None
    lon: Optional[float] = None
    detalle: str = ""

@dataclass
class CobroResultado:
    pasajero: str
    tarifa_base_o_fija: float
    recargos: float = 0.0
    descuento_aplicado: float = 0.0
    total_a_pagar: float = 0.0
    fundamento_normativo: str = ""

@dataclass
class RutaAgendaResultado:
    orden_optimo: List[str] = field(default_factory=list)
    km_vacio_optimo: Optional[float] = None
    km_vacio_agenda_original: Optional[float] = None
    km_vacio_vecino_cercano: Optional[float] = None
    ahorro_km_vs_agenda: Optional[float] = None
    algoritmos_usados: str = "Dijkstra + Fuerza Bruta vs Vecino Mas Cercano"
    observaciones: str = ""
