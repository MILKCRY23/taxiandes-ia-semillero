from pathlib import Path
import json
from decimal import Decimal, ROUND_HALF_UP
from itertools import permutations

import networkx as nx
import osmnx as ox
from langchain_core.tools import tool

RUTA_GRAFO = Path(__file__).resolve().parents[2] / "Equipo_3_TaxiAndes" / "datos_mapa" / "grafo_taxiandes_drive.graphml"

_grafo = None

def _cargar_grafo():
    global _grafo
    if _grafo is None:
        _grafo = ox.load_graphml(str(RUTA_GRAFO))
    return _grafo

def _nodo(grafo, punto):
    if isinstance(punto, dict) and punto.get("node") is not None:
        return punto["node"]
    if isinstance(punto, dict):
        return ox.distance.nearest_nodes(grafo, X=float(punto["lon"]), Y=float(punto["lat"]))
    return punto

def _distancia_km(grafo, origen, destino, memoria):
    clave = (origen, destino)
    if clave not in memoria:
        metros, _ = nx.single_source_dijkstra(grafo, origen, destino, weight="length")
        memoria[clave] = metros / 1000
    return memoria[clave]

@tool("calcular_ruta_taxiandes")
def calcular_ruta(origen: dict, destino: dict) -> str:
    """Calcula la ruta mas corta con Dijkstra sobre el grafo de Quito."""
    grafo = _cargar_grafo()
    nodo_origen = _nodo(grafo, origen)
    nodo_destino = _nodo(grafo, destino)
    metros, camino = nx.single_source_dijkstra(grafo, nodo_origen, nodo_destino, weight="length")
    return json.dumps({
        "ok": True,
        "algoritmo": "Dijkstra (NetworkX, peso=length)",
        "origen": origen,
        "destino": destino,
        "distancia_km": round(metros / 1000, 4),
        "n_nodos_ruta": len(camino),
        "ruta_nodos": list(camino),
    }, ensure_ascii=False)

@tool("calcular_cobro_taxiandes")
def calcular_cobro(km: float, minutos_espera: float, hora_inicio: str, descuento: bool = False, tarifa_fija: str | None = None) -> str:
    """Calcula el cobro segun el tarifario (diurna/nocturna, minima, descuento, redondeo)."""
    horas, minutos = hora_inicio.split(":")
    minutos_inicio = int(horas) * 60 + int(minutos)
    es_nocturna = minutos_inicio >= 19 * 60 or minutos_inicio < 6 * 60

    if tarifa_fija is not None:
        total = (Decimal(str(float(tarifa_fija))) / Decimal("0.05")).quantize(Decimal("1"), rounding=ROUND_HALF_UP) * Decimal("0.05")
        return json.dumps({"ok": True, "tipo_tarifa": "fija", "total_a_pagar": float(total)}, ensure_ascii=False)

    minima = Decimal("1.75") if es_nocturna else Decimal("1.45")
    valor_km = Decimal("0.45") if es_nocturna else Decimal("0.40")
    subtotal = Decimal("0.50") + Decimal(str(km)) * valor_km + Decimal(str(minutos_espera)) * Decimal("0.10")
    base = subtotal if subtotal >= minima else minima
    if descuento:
        base = max(base * Decimal("0.50"), minima * Decimal("0.50"))

    total = (base / Decimal("0.05")).quantize(Decimal("1"), rounding=ROUND_HALF_UP) * Decimal("0.05")
    return json.dumps({
        "ok": True,
        "tipo_tarifa": "nocturna" if es_nocturna else "diurna",
        "km": km,
        "minutos_espera": minutos_espera,
        "hora_inicio": hora_inicio,
        "base_antes_descuento": float(subtotal if subtotal >= minima else minima),
        "total_a_pagar": float(total),
    }, ensure_ascii=False)

@tool("ordenar_carreras_taxiandes")
def ordenar_carreras(origen: dict, carreras: list[dict], hora_salida: str) -> str:
    """Ordena carreras minimizando km en vacio (Dijkstra + Vecino Mas Cercano + Fuerza Bruta)."""
    grafo = _cargar_grafo()
    memoria = {}
    punto_salida = _nodo(grafo, origen)

    carreras_lista = []
    for carrera in carreras:
        carreras_lista.append({
            "pasajero": carrera.get("pasajero", "Pasajero"),
            "recogida": _nodo(grafo, carrera["recogida"]),
            "destino": _nodo(grafo, carrera["destino"]),
        })

    def km_vacio_total(orden):
        actual = punto_salida
        total = 0
        for carrera in orden:
            total += _distancia_km(grafo, actual, carrera["recogida"], memoria)
            actual = carrera["destino"]
        return round(total, 4)

    pendientes = list(carreras_lista)
    orden_vecino = []
    actual = punto_salida
    while pendientes:
        siguiente = min(pendientes, key=lambda carrera: _distancia_km(grafo, actual, carrera["recogida"], memoria))
        orden_vecino.append(siguiente)
        pendientes.remove(siguiente)
        actual = siguiente["destino"]

    mejor_orden = list(carreras_lista)
    mejor_km = km_vacio_total(mejor_orden)
    for candidato in permutations(carreras_lista):
        km = km_vacio_total(candidato)
        if km < mejor_km:
            mejor_km = km
            mejor_orden = list(candidato)

    return json.dumps({
        "ok": True,
        "hora_salida": hora_salida,
        "algoritmo_ruta": "Dijkstra (NetworkX, peso=length)",
        "orden_agenda_original": [carrera["pasajero"] for carrera in carreras_lista],
        "km_vacio_agenda_original": km_vacio_total(carreras_lista),
        "orden_vecino_mas_cercano": [carrera["pasajero"] for carrera in orden_vecino],
        "km_vacio_vecino_mas_cercano": km_vacio_total(orden_vecino),
        "orden_fuerza_bruta": [carrera["pasajero"] for carrera in mejor_orden],
        "km_vacio_fuerza_bruta": mejor_km,
    }, ensure_ascii=False)
