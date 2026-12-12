"""Pruebas basicas para ruta_tool.py."""
import json
import sys
from pathlib import Path

import networkx as nx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import src.tools.ruta_tool as rt
from src.tools.ruta_tool import calcular_cobro, calcular_ruta, ordenar_carreras

def crear_grafo_prueba():
    grafo = nx.MultiDiGraph()
    for nodo in range(6):
        grafo.add_node(nodo, y=0.0, x=float(nodo))
    for nodo in range(5):
        grafo.add_edge(nodo, nodo + 1, length=1000.0)
        grafo.add_edge(nodo + 1, nodo, length=1000.0)
    return grafo

def test_calcular_ruta():
    rt._grafo = crear_grafo_prueba()
    resultado = json.loads(calcular_ruta.invoke({"origen": {"node": 0}, "destino": {"node": 5}}))
    assert resultado["ok"] is True
    assert resultado["distancia_km"] == 5.0
    assert resultado["n_nodos_ruta"] == 6

def test_calcular_cobro():
    resultado = json.loads(calcular_cobro.invoke({"km": 10, "minutos_espera": 5, "hora_inicio": "08:00", "descuento": True}))
    assert resultado["ok"] is True
    assert resultado["tipo_tarifa"] == "diurna"
    assert resultado["total_a_pagar"] == 2.5

    resultado = json.loads(calcular_cobro.invoke({"km": 0.5, "minutos_espera": 0, "hora_inicio": "22:10"}))
    assert resultado["tipo_tarifa"] == "nocturna"
    assert resultado["total_a_pagar"] == 1.75

    resultado = json.loads(calcular_cobro.invoke({"km": 10, "minutos_espera": 0, "hora_inicio": "08:00", "tarifa_fija": "26.00"}))
    assert resultado["tipo_tarifa"] == "fija"
    assert resultado["total_a_pagar"] == 26.0

def test_ordenar_carreras():
    rt._grafo = crear_grafo_prueba()
    carreras = [
        {"pasajero": "A", "recogida": {"node": 4}, "destino": {"node": 1}},
        {"pasajero": "B", "recogida": {"node": 5}, "destino": {"node": 3}},
        {"pasajero": "C", "recogida": {"node": 2}, "destino": {"node": 0}},
    ]
    resultado = json.loads(ordenar_carreras.invoke({"origen": {"node": 0}, "carreras": carreras, "hora_salida": "07:45"}))
    assert resultado["ok"] is True
    assert resultado["km_vacio_fuerza_bruta"] <= resultado["km_vacio_vecino_mas_cercano"]
    assert resultado["km_vacio_fuerza_bruta"] <= resultado["km_vacio_agenda_original"]

def test_ruta_con_grafo_real():
    if not rt.RUTA_GRAFO.exists():
        print("SKIP: no existe el grafo")
        return
    rt._grafo = None
    resultado = json.loads(
        calcular_ruta.invoke(
            {
                "origen": {"nombre": "Parque La Carolina", "lat": -0.183571, "lon": -78.484458},
                "destino": {"nombre": "Plaza Grande", "lat": -0.219922, "lon": -78.512084},
            }
        )
    )
    assert resultado["ok"] is True
    assert resultado["distancia_km"] > 0

if __name__ == "__main__":
    test_calcular_ruta()
    test_calcular_cobro()
    test_ordenar_carreras()
    test_ruta_con_grafo_real()
    print("ok")
