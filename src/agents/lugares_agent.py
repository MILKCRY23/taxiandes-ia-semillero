from pathlib import Path
from src.config import get_gemini_embeddings

RUTA_DATOS_MAPA = Path("Equipo_3_TaxiAndes/datos_mapa")

def buscar_lugar(consulta: str) -> str:
    """
    Modulo de Geovanny Ezequiel Gomez Ruiz:
    Debe cargar fichas_estacionamientos_taxis.txt y fichas_lugares_referencia.txt
    usando 1 chunk por lugar y guardando lat/lon en la metadata de cada chunk.
    Si la ubicacion es ambigua (ej. 'el parque'), debe pedir aclaracion.
    """
    # TODO (Geovanny): indexar 1 chunk por lugar con metadata={'lat': ..., 'lon': ..., 'nombre': ...}
    return f"[Pendiente Geovanny - RAG Lugares] Busqueda recibida: {consulta}"
