from pathlib import Path
from src.config import get_gemini_llm, get_gemini_embeddings

RUTA_BASE_CONOCIMIENTO = Path("Equipo_3_TaxiAndes/base_conocimiento")

def consultar_normativa(consulta: str) -> str:
    """
    Modulo de Victor Ivan Moran Baque:
    Debe indexar 01_Ordenanza_Tarifaria_TaxiAndes.txt y 02_Reglamento_Operacion_Conductores.txt
    con get_gemini_embeddings() y responder citando la seccion exacta.
    Si el dato no existe en los documentos (ej. Uber), debe responder: 'No tengo esa informacion'.
    """
    # TODO (Victor): conectar Chroma/FAISS con los documentos de RUTA_BASE_CONOCIMIENTO
    return f"[Pendiente Victor - RAG Normativa] Consulta recibida: {consulta}"
