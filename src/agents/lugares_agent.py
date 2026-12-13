from pathlib import Path
import re
from typing import Any, Dict, List, Optional

from langchain_chroma import Chroma
from langchain_core.documents import Document

from src.config import get_gemini_embeddings

RUTA_DATOS_MAPA = Path("Equipo_3_TaxiAndes/datos_mapa")
_VECTORSTORE: Optional[Chroma] = None
_DOCS_CACHE: Optional[List[Document]] = None


def _extraer_lat_lon(texto: str) -> tuple[Optional[float], Optional[float]]:
    lat_match = re.search(r"(?i)\blat(?:itud)?\s*[:=]\s*(-?\d+(?:\.\d+)?)", texto)
    lon_match = re.search(r"(?i)\b(?:lon|lng|longitud)\s*[:=]\s*(-?\d+(?:\.\d+)?)", texto)
    lat = float(lat_match.group(1)) if lat_match else None
    lon = float(lon_match.group(1)) if lon_match else None
    return lat, lon


def _extraer_nombre(bloque: str, fuente: str, idx: int) -> str:
    for linea in bloque.splitlines():
        limpia = linea.strip(" -*\t")
        if not limpia:
            continue
        m = re.match(
            r"(?i)^(?:nombre|lugar|estacionamiento|parada|titulo|título)\s*[:=-]\s*(.+)$",
            limpia,
        )
        if m:
            return m.group(1).strip()
        if not re.match(
            r"(?i)^(lat|lon|lng|longitud|latitud|tipo|categoria|categoría|zona|direccion|dirección|horario|tarifa)\s*[:=]",
            limpia,
        ):
            return limpia[:120]
    return f"{fuente}_{idx}"


def _cargar_documentos() -> List[Document]:
    global _DOCS_CACHE
    if _DOCS_CACHE is not None:
        return _DOCS_CACHE

    archivos = [
        RUTA_DATOS_MAPA / "fichas_estacionamientos_taxis.txt",
        RUTA_DATOS_MAPA / "fichas_lugares_referencia.txt",
    ]
    documentos: List[Document] = []

    for archivo in archivos:
        if not archivo.exists():
            continue
        contenido = archivo.read_text(encoding="utf-8", errors="replace").strip()
        if not contenido:
            continue

        bloques = [
            b.strip()
            for b in re.split(r"\n\s*(?:---+|\n\s*)+", contenido)
            if b.strip()
        ]
        for idx, bloque in enumerate(bloques, start=1):
            lat, lon = _extraer_lat_lon(bloque)
            nombre = _extraer_nombre(bloque, archivo.stem, idx)
            metadata: Dict[str, Any] = {
                "nombre": nombre,
                "fuente": archivo.name,
            }
            if lat is not None:
                metadata["lat"] = lat
            if lon is not None:
                metadata["lon"] = lon

            documentos.append(Document(page_content=bloque, metadata=metadata))

    _DOCS_CACHE = documentos
    return documentos


def _obtener_vectorstore(docs: List[Document]) -> Optional[Chroma]:
    global _VECTORSTORE
    if _VECTORSTORE is not None:
        return _VECTORSTORE
    if not docs:
        return None
    try:
        embeddings = get_gemini_embeddings()
        _VECTORSTORE = Chroma.from_documents(
            documents=docs,
            embedding=embeddings,
            collection_name="taxiandes_lugares",
        )
        return _VECTORSTORE
    except Exception:
        return None


def _es_consulta_ambigua(consulta: str, candidatos: List[Document]) -> bool:
    tokens = [
        t for t in re.findall(r"[a-záéíóúñ0-9]+", consulta.lower()) if len(t) > 2
    ]
    genericas = {
        "el", "la", "los", "las", "un", "una", "al", "del", "de", "en",
        "por", "para", "hasta", "desde", "taxi", "carrera", "lugar",
        "punto", "estacionamiento",
    }
    especificos = [t for t in tokens if t not in genericas]
    if len(especificos) == 0 and len(candidatos) > 1:
        return True
    if len(candidatos) >= 2:
        nombres = [str(c.metadata.get("nombre", "")).lower() for c in candidatos[:3]]
        coincidencias = sum(1 for n in nombres if any(t in n for t in especificos))
        if len(especificos) <= 1 and coincidencias >= 2:
            return True
    return False


def buscar_lugar(consulta: str) -> str:
    """
    Modulo de Geovanny Ezequiel Gomez Ruiz:
    Debe cargar fichas_estacionamientos_taxis.txt y fichas_lugares_referencia.txt
    usando 1 chunk por lugar y guardando lat/lon en la metadata de cada chunk.
    Si la ubicacion es ambigua (ej. 'el parque'), debe pedir aclaracion.
    """
    q = (consulta or "").strip()
    if not q:
        return "Por favor indica el nombre o referencia del lugar o estacionamiento al que deseas ir."

    docs = _cargar_documentos()
    if not docs:
        return f"No se encontraron fichas de lugares en {RUTA_DATOS_MAPA}."

    vs = _obtener_vectorstore(docs)
    resultados: List[Document] = []

    if vs is not None:
        try:
            resultados = vs.similarity_search(q, k=4)
        except Exception:
            resultados = []

    if not resultados:
        palabras = [
            p for p in re.findall(r"[a-záéíóúñ0-9]+", q.lower()) if len(p) > 2
        ]
        puntuados = []
        for d in docs:
            texto_busqueda = f"{d.metadata.get('nombre', '')} {d.page_content}".lower()
            score = sum(1 for p in palabras if p in texto_busqueda)
            puntuados.append((score, d))
        puntuados.sort(key=lambda x: x[0], reverse=True)
        resultados = [d for score, d in puntuados[:4] if score > 0] or docs[:3]

    if _es_consulta_ambigua(q, resultados):
        opciones = [
            f"- {d.metadata.get('nombre', 'Lugar')} ({d.metadata.get('fuente', '')})"
            for d in resultados[:4]
        ]
        return (
            f"La consulta '{q}' es ambigua. ¿A cuál de estas opciones te refieres exactamente?\n"
            + "\n".join(opciones)
        )

    top = resultados[0]
    nombre = top.metadata.get("nombre", "Lugar")
    lat = top.metadata.get("lat")
    lon = top.metadata.get("lon")
    coords_txt = (
        f"lat={lat}, lon={lon}"
        if lat is not None and lon is not None
        else "coordenadas no especificadas"
    )
    return f"Lugar encontrado: {nombre} ({coords_txt}).\nDetalle: {top.page_content.strip()}"
