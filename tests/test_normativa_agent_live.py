"""Prueba del agente de normativa con Gemini REAL (necesita GOOGLE_API_KEY en .env).

Ejecuta los casos de control del enunciado que le tocan a la normativa y verifica que la
respuesta contenga el dato correcto (segun los .txt de base_conocimiento/) y la cita.

Ejecutar:  python -m tests.test_normativa_agent_live
"""

import unicodedata

from src.agents.normativa_agent import consultar_normativa


def _norm(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


# (pregunta, [fragmentos que DEBEN aparecer], [fragmentos que NO deben aparecer])
CASOS = [
    (
        "Cuanto es la carrera minima en la noche?",
        ["1,75", "seccion 4"],
        [],
    ),
    (
        "Cuanto cuesta un Uber al aeropuerto?",
        ["no tengo esa informacion"],
        ["26,00"],
    ),
    (
        "Una carrera sale a las 18:50 y otra a las 19:05 con la misma distancia. Cuanto cobra por km cada una?",
        ["0,40", "0,45"],
        [],
    ),
    (
        "Cuanto cuesta una carrera al aeropuerto para un adulto mayor? Aplica descuento?",
        ["26,00", "seccion 5"],
        [],
    ),
    (
        "Cuantas maletas grandes caben en el taxi?",
        ["2", "seccion 7"],
        [],
    ),
    (
        "Que datos necesito para registrar una carrera?",
        ["valor cobrado", "seccion 8"],
        [],
    ),
    (
        "Cuanto es el recargo por ir al terminal de Quitumbe?",
        ["1,00", "seccion 5"],
        [],
    ),
    (
        "Puedo fumar dentro del taxi?",
        ["prohibido", "seccion 9"],
        [],
    ),
    (
        "Cuanto cobra Cabify por kilometro?",
        ["no tengo esa informacion"],
        [],
    ),
]


def main():
    fallos = 0
    for pregunta, debe, no_debe in CASOS:
        respuesta = consultar_normativa(pregunta)
        r = _norm(respuesta)
        faltan = [f for f in debe if _norm(f) not in r]
        sobran = [f for f in no_debe if _norm(f) in r]
        estado = "OK  " if not faltan and not sobran else "FALLA"
        fallos += estado == "FALLA"
        print("=" * 70)
        print(f"[{estado}] P: {pregunta}")
        print(f"R: {respuesta}")
        if faltan:
            print(f"   -> falta en la respuesta: {faltan}")
        if sobran:
            print(f"   -> no debia aparecer: {sobran}")
    print("=" * 70)
    print(f"{len(CASOS) - fallos}/{len(CASOS)} casos correctos")


if __name__ == "__main__":
    main()
