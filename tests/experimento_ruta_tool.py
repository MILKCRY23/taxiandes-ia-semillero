import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.tools.ruta_tool import calcular_ruta, calcular_cobro, ordenar_carreras

def demo_calcular_ruta():
    resultado = json.loads(calcular_ruta.invoke({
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
    }))

    print("\n===== DEMOSTRACION: CALCULAR RUTA =====")
    print("Operacion exitosa:", resultado["ok"])
    print("Distancia:", resultado["distancia_km"], "km")
    print("Cantidad de nodos:", resultado["n_nodos_ruta"])

def demo_cobro_diurno():
    resultado = json.loads(calcular_cobro.invoke({
        "km": 10,
        "minutos_espera": 5,
        "hora_inicio": "08:00",
        "descuento": True
    }))

    print("\n===== DEMOSTRACION: COBRO DIURNO =====")
    print("Tipo de tarifa:", resultado["tipo_tarifa"])
    print("Valor antes del descuento:", resultado["base_antes_descuento"])
    print("Total a pagar:", resultado["total_a_pagar"])

def demo_cobro_nocturno():
    resultado = json.loads(calcular_cobro.invoke({
        "km": 0.5,
        "minutos_espera": 0,
        "hora_inicio": "22:10"
    }))

    print("\n===== DEMOSTRACION: COBRO NOCTURNO =====")
    print("Tipo de tarifa:", resultado["tipo_tarifa"])
    print("Total a pagar:", resultado["total_a_pagar"])

def demo_ordenar_carreras():
    carreras = [
        {
            "pasajero": "A",
            "recogida": {"lat": -0.183571, "lon": -78.484458},
            "destino": {"lat": -0.190000, "lon": -78.490000}
        },
        {
            "pasajero": "B",
            "recogida": {"lat": -0.200000, "lon": -78.500000},
            "destino": {"lat": -0.219922, "lon": -78.512084}
        }
    ]

    resultado = json.loads(ordenar_carreras.invoke({
        "origen": {"lat": -0.180000, "lon": -78.480000},
        "carreras": carreras,
        "hora_salida": "08:00"
    }))

    print("\n===== DEMOSTRACION: ORDENAR CARRERAS =====")
    print("Orden original:", resultado["orden_agenda_original"])
    print("Km en vacio:", resultado["km_vacio_agenda_original"])
    print("Vecino mas cercano:", resultado["orden_vecino_mas_cercano"])
    print("Km en vacio:", resultado["km_vacio_vecino_mas_cercano"])
    print("Fuerza bruta:", resultado["orden_fuerza_bruta"])
    print("Km en vacio:", resultado["km_vacio_fuerza_bruta"])

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Indica una demostracion:")
        print("ruta")
        print("cobro_diurno")
        print("cobro_nocturno")
        print("ordenar")
    else:
        demos = {
            "ruta": demo_calcular_ruta,
            "cobro_diurno": demo_cobro_diurno,
            "cobro_nocturno": demo_cobro_nocturno,
            "ordenar": demo_ordenar_carreras
        }

        nombre = sys.argv[1]

        if nombre in demos:
            demos[nombre]()
        else:
            print("Demostracion no encontrada:", nombre)
