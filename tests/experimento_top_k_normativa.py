"""Experimento de top_k para el agente de normativa (requisito de la Clase 5).

Para cada pregunta se define que secciones DEBERIAN recuperarse. Se prueban varios valores
de top_k y se mide cuantas de esas secciones aparecen (recall) y cuantos chunks sobran
(ruido). Solo usa embeddings de Gemini (no llama al LLM). Necesita GOOGLE_API_KEY en .env.

Ejecutar:  python -m tests.experimento_top_k_normativa
Pegar la tabla resultante en docs/normativa_rag.md (seccion "Experimento de top_k").
"""

from src.agents.normativa_agent import AgenteNormativa

ORD, REG = "Ordenanza Tarifaria", "Reglamento de Operacion"

# pregunta -> secciones que contienen la respuesta
PREGUNTAS = [
    ("Cuanto es la carrera minima en la noche?", {(ORD, 3), (ORD, 4)}),
    ("Cuanto cuesta una carrera al aeropuerto para un adulto mayor?", {(ORD, 5), (ORD, 7)}),
    ("Cuanto cobra por km una carrera que sale a las 19:05?", {(ORD, 2), (ORD, 3)}),
    ("Cuanto pago por la segunda maleta grande?", {(ORD, 6), (REG, 7)}),
    ("Que pasa si el pasajero no llega en 10 minutos?", {(REG, 4)}),
    ("Que carrera se atiende primero si dos coinciden en horario?", {(REG, 6)}),
    ("Que datos debo tener para registrar una carrera?", {(REG, 8)}),
    ("Cuanto me cuesta a mi manejar sin pasajero?", {(ORD, 9)}),
    ("A que velocidad se planifica una ruta en hora pico?", {(REG, 5)}),
]

VALORES_K = (2, 3, 4, 5)


def main():
    agente = AgenteNormativa()
    # Se recupera una sola vez con el k mas grande y se recorta: los resultados vienen ordenados.
    mayor = max(VALORES_K)
    recuperados = {
        q: [(d.metadata["documento"], d.metadata["seccion"]) for d, _ in agente.recuperar(q, mayor)]
        for q, _ in PREGUNTAS
    }

    print(f"{'k':>2} | {'recall':>7} | {'preguntas completas':>20} | {'chunks por consulta':>20}")
    print("-" * 60)
    for k in VALORES_K:
        encontrados = esperados = completas = 0
        for q, esperado in PREGUNTAS:
            top = set(recuperados[q][:k])
            hit = len(esperado & top)
            encontrados += hit
            esperados += len(esperado)
            completas += hit == len(esperado)
        print(f"{k:>2} | {encontrados / esperados:>6.0%} | {completas:>2}/{len(PREGUNTAS):<17} | {k:>20}")

    print("\nDetalle (orden de recuperacion, k=%d):" % mayor)
    for q, esperado in PREGUNTAS:
        marcas = [
            f"{'*' if (doc, n) in esperado else ' '}{doc[:3]}-s{n}" for doc, n in recuperados[q]
        ]
        print(f"  {q}\n     {'  '.join(marcas)}")
    print("\n* = seccion esperada")


if __name__ == "__main__":
    main()
