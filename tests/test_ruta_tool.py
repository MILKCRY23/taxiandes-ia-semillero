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
    print("\n[PRUEBA 1] Calculo de ruta con grafo sintetico")
    rt._grafo = crear_grafo_prueba()

    resultado = json.loads(
        calcular_ruta.invoke({
            "origen": {"node": 0},
            "destino": {"node": 5}
        })
    )

    assert resultado["ok"] is True
    assert resultado["distancia_km"] == 5.0
    assert resultado["n_nodos_ruta"] == 6

    print("  Origen: nodo 0")
    print("  Destino: nodo 5")
    print(f"  Distancia: {resultado['distancia_km']} km")
    print(f"  Nodos de la ruta: {resultado['n_nodos_ruta']}")
    print("  Resultado: CORRECTO")

def test_calcular_cobro():
    print("\n[PRUEBA 2] Calculo de cobros")
    print("\n  Caso 1: Tarifa diurna con descuento")

    resultado = json.loads(
        calcular_cobro.invoke({
            "km": 10,
            "minutos_espera": 5,
            "hora_inicio": "08:00",
            "descuento": True
        })
    )

    assert resultado["ok"] is True
    assert resultado["tipo_tarifa"] == "diurna"
    assert resultado["total_a_pagar"] == 2.5

    print(f"  Tipo: {resultado['tipo_tarifa']}")
    print(f"  Total: ${resultado['total_a_pagar']:.2f}")
    print("  Resultado: CORRECTO")

    print("\n  Caso 2: Tarifa nocturna")

    resultado = json.loads(
        calcular_cobro.invoke({
            "km": 0.5,
            "minutos_espera": 0,
            "hora_inicio": "22:10"
        })
    )

    assert resultado["tipo_tarifa"] == "nocturna"
    assert resultado["total_a_pagar"] == 1.75

    print(f"  Tipo: {resultado['tipo_tarifa']}")
    print(f"  Total: ${resultado['total_a_pagar']:.2f}")
    print("  Resultado: CORRECTO")

    print("\n  Caso 3: Tarifa fija")

    resultado = json.loads(
        calcular_cobro.invoke({
            "km": 10,
            "minutos_espera": 0,
            "hora_inicio": "08:00",
            "tarifa_fija": "26.00"
        })
    )

    assert resultado["tipo_tarifa"] == "fija"
    assert resultado["total_a_pagar"] == 26.0

    print(f"  Tipo: {resultado['tipo_tarifa']}")
    print(f"  Total: ${resultado['total_a_pagar']:.2f}")
    print("  Resultado: CORRECTO")

def test_ordenar_carreras():
    print("\n[PRUEBA 3] Ordenamiento de carreras")

    rt._grafo = crear_grafo_prueba()

    carreras = [
        {"pasajero": "A", "recogida": {"node": 4}, "destino": {"node": 1}},
        {"pasajero": "B", "recogida": {"node": 5}, "destino": {"node": 3}},
        {"pasajero": "C", "recogida": {"node": 2}, "destino": {"node": 0}},
    ]

    resultado = json.loads(
        ordenar_carreras.invoke({
            "origen": {"node": 0},
            "carreras": carreras,
            "hora_salida": "07:45"
        })
    )

    assert resultado["ok"] is True

    assert (
        resultado["km_vacio_fuerza_bruta"]
        <= resultado["km_vacio_vecino_mas_cercano"]
    )

    assert (
        resultado["km_vacio_fuerza_bruta"]
        <= resultado["km_vacio_agenda_original"]
    )

    print(f"  Orden original: {resultado['orden_agenda_original']}")
    print(f"  Km en vacio: {resultado['km_vacio_agenda_original']}")

    print(f"\n  Vecino mas cercano: {resultado['orden_vecino_mas_cercano']}")
    print(f"  Km en vacio: {resultado['km_vacio_vecino_mas_cercano']}")

    print(f"\n  Fuerza bruta: {resultado['orden_fuerza_bruta']}")
    print(f"  Km en vacio: {resultado['km_vacio_fuerza_bruta']}")

    print("\n  Resultado: CORRECTO")

def test_ruta_con_grafo_real():
    print("\n[PRUEBA 4] Calculo de ruta con el grafo real de Quito")

    if not rt.RUTA_GRAFO.exists():
        print("  Resultado: OMITIDA (no existe el archivo del grafo)")
        return

    rt._grafo = None

    resultado = json.loads(
        calcular_ruta.invoke({
            "origen": {
                "nombre": "Parque La Carolina",
                "lat": -0.183571,
                "lon": -78.484458
            },
            "destino": {
                "nombre": "Plaza Grande",
                "lat": -0.219922,
                "lon": -78.512084
            }
        })
    )

    assert resultado["ok"] is True
    assert resultado["distancia_km"] > 0

    print("  Origen: Parque La Carolina")
    print("  Destino: Plaza Grande")
    print(f"  Distancia: {resultado['distancia_km']} km")
    print(f"  Nodos de la ruta: {resultado['n_nodos_ruta']}")
    print("  Resultado: CORRECTO")

if __name__ == "__main__":
    print("=" * 50)
    print("      PRUEBAS DEL MODULO RUTA_TOOL")
    print("=" * 50)

    pruebas = [
        test_calcular_ruta,
        test_calcular_cobro,
        test_ordenar_carreras,
        test_ruta_con_grafo_real
    ]

    completadas = 0

    for prueba in pruebas:
        prueba()
        completadas += 1

    print("\n" + "=" * 50)
    print(f"PRUEBAS COMPLETADAS: {completadas}/{len(pruebas)}")
    print("ESTADO: TODAS LAS PRUEBAS EJECUTADAS CORRECTAMENTE")
    print("=" * 50)
