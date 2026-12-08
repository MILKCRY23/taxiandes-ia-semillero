"""Agente RAG de Normativa de TaxiAndes.

Modulo de Victor Ivan Moran Baque.

Flujo (mismo patron de las Practicas 5 y 6):
    1. Se leen los .txt de base_conocimiento/ y se cortan por seccion numerada
       (1 chunk = 1 seccion), anteponiendo el nombre del documento para que cada
       chunk valga por si solo.
    2. Cada chunk se vectoriza con los embeddings de Gemini y se guarda en una
       coleccion propia de Chroma con metrica coseno.
    3. Ante una consulta se recuperan los top_k chunks mas cercanos, se inyectan
       como CONTEXTO en el prompt y el LLM responde SOLO con ese contexto,
       citando documento y seccion.
    4. Si el dato no esta en los documentos, responde "No tengo esa informacion".

Contrato con el orquestador: consultar_normativa(consulta: str) -> str
"""

import re
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.tools import tool

from src.config import get_gemini_embeddings, get_gemini_llm

# Se ancla a la raiz del repositorio para que funcione sin importar desde donde se ejecute.
RAIZ_REPO = Path(__file__).resolve().parents[2]
RUTA_BASE_CONOCIMIENTO = RAIZ_REPO / "Equipo_3_TaxiAndes" / "base_conocimiento"

NOMBRE_COLECCION = "normativa_taxiandes"
TOP_K_POR_DEFECTO = 3

MENSAJE_SIN_INFORMACION = (
    "No tengo esa informacion en la Ordenanza Tarifaria ni en el Reglamento de TaxiAndes."
)

# Nombre "humano" de cada documento, usado en las citas. Si se agrega un documento nuevo
# que no este aqui, se deriva automaticamente del nombre del archivo.
NOMBRES_DOCUMENTO = {
    "01_Ordenanza_Tarifaria_TaxiAndes.txt": "Ordenanza Tarifaria",
    "02_Reglamento_Operacion_Conductores.txt": "Reglamento de Operacion",
}

# Cabecera de seccion de nivel 1: "4. CARRERA MINIMA" (titulo en mayusculas).
# Las vinetas ("- Diurna: ...") y las frases del cuerpo no coinciden.
PATRON_SECCION = re.compile(
    r"^(\d+)\.\s+([A-ZÁÉÍÓÚÜÑ][A-ZÁÉÍÓÚÜÑ0-9 ,/()\-]*?)[ \t]*\r?$", flags=re.MULTILINE
)

PROMPT_SISTEMA = """Eres el asistente de normativa de la cooperativa de taxis TaxiAndes (Quito). Respondes sobre dos documentos oficiales:
- ORDENANZA TARIFARIA: componentes de la tarifa, horario diurno/nocturno, carrera minima, tarifas fijas, equipaje y recargos, descuentos, redondeo y kilometros en vacio.
- REGLAMENTO DE OPERACION: inicio de turno, carreras agendadas, puntualidad, tiempo de espera, velocidades de planificacion, prioridades, capacidad del vehiculo, datos obligatorios para registrar una carrera y conducta.

Reglas estrictas:
- Responde UNICAMENTE con base en el CONTEXTO entregado. Esta prohibido usar conocimiento general: las tarifas reales de Quito, de Uber o de otras empresas NO aplican aqui.
- Cita siempre la fuente con el nombre del documento y el numero de seccion tal como aparece en la etiqueta [CITA] del contexto, por ejemplo "(Ordenanza Tarifaria, seccion 4)".
- Copia los valores tal cual estan en el contexto (montos, porcentajes, horas). No inventes ni estimes valores.
- Si la pregunta es sobre un caso concreto, puedes aplicar las reglas del contexto mostrando el desglose, usando solo valores del contexto.
- Si el contexto no contiene la respuesta (por ejemplo, otras empresas, otros servicios o temas que los documentos no tratan), responde exactamente: "No tengo esa informacion en la Ordenanza Tarifaria ni en el Reglamento de TaxiAndes." y nada mas.
- No calcules rutas ni distancias entre lugares.
- Responde en espanol, breve y directo.

Ejemplos:
Pregunta: Cuanto cuesta un Uber al aeropuerto?
Respuesta: No tengo esa informacion en la Ordenanza Tarifaria ni en el Reglamento de TaxiAndes.

Pregunta: Cual es la carrera minima de noche?
Respuesta: USD 1,75 (Ordenanza Tarifaria, seccion 4)."""


# --------------------------------------------------------------------------- #
# 1. Carga y chunking
# --------------------------------------------------------------------------- #
def nombre_documento(nombre_archivo: str) -> str:
    """Nombre legible del documento para las citas."""
    if nombre_archivo in NOMBRES_DOCUMENTO:
        return NOMBRES_DOCUMENTO[nombre_archivo]
    base = re.sub(r"^\d+_", "", Path(nombre_archivo).stem)
    return base.replace("_", " ")


def chunkear_por_seccion(texto: str, nombre_archivo: str) -> list[Document]:
    """Un chunk por seccion numerada de nivel 1.

    El encabezado del archivo (titulo y aviso de documento ficticio) no es una seccion
    y se descarta. A cada chunk se le antepone "<Documento> - Seccion N. TITULO" para
    que no pierda contexto al quedar aislado.
    """
    doc = nombre_documento(nombre_archivo)
    stem = Path(nombre_archivo).stem
    cabeceras = list(PATRON_SECCION.finditer(texto))

    chunks = []
    for i, m in enumerate(cabeceras):
        numero = int(m.group(1))
        titulo = m.group(2).strip()
        fin = cabeceras[i + 1].start() if i + 1 < len(cabeceras) else len(texto)
        cuerpo = texto[m.end():fin].strip()

        chunks.append(
            Document(
                page_content=f"{doc} - Seccion {numero}. {titulo}\n{cuerpo}",
                metadata={
                    "fuente": nombre_archivo,
                    "documento": doc,
                    "seccion": numero,
                    "titulo": titulo,
                    "cita": f"{doc}, seccion {numero}",
                    "chunk_id": f"{stem}_s{numero:02d}",
                },
            )
        )
    return chunks


def cargar_chunks(ruta: Path = RUTA_BASE_CONOCIMIENTO) -> list[Document]:
    """Lee todos los .txt de la base de conocimiento y devuelve sus chunks por seccion."""
    archivos = sorted(Path(ruta).glob("*.txt"))
    if not archivos:
        raise FileNotFoundError(f"No hay archivos .txt en {ruta}")
    chunks = []
    for archivo in archivos:
        texto = archivo.read_text(encoding="utf-8-sig")
        chunks.extend(chunkear_por_seccion(texto, archivo.name))
    return chunks


# --------------------------------------------------------------------------- #
# 2. Agente RAG
# --------------------------------------------------------------------------- #
def _extraer_texto(contenido) -> str:
    """Gemini puede devolver el contenido como str o como lista de bloques."""
    if isinstance(contenido, str):
        return contenido
    if isinstance(contenido, list):
        partes = []
        for bloque in contenido:
            if isinstance(bloque, str):
                partes.append(bloque)
            elif isinstance(bloque, dict) and "text" in bloque:
                partes.append(bloque["text"])
        return "\n".join(partes)
    return str(contenido)


class AgenteNormativa:
    """RAG sobre la Ordenanza Tarifaria y el Reglamento de Operacion de TaxiAndes.

    embeddings y llm son inyectables (para pruebas sin red); si no se pasan, se usan los
    de Gemini definidos en src/config.py. El indice se construye en el primer uso.
    """

    def __init__(
        self,
        embeddings=None,
        llm=None,
        top_k: int = TOP_K_POR_DEFECTO,
        ruta: Path = RUTA_BASE_CONOCIMIENTO,
        nombre_coleccion: str = NOMBRE_COLECCION,
    ):
        self._embeddings = embeddings
        self._llm = llm
        self.top_k = top_k
        self.ruta = Path(ruta)
        self.nombre_coleccion = nombre_coleccion
        self._vectorstore = None

    @property
    def vectorstore(self) -> Chroma:
        if self._vectorstore is None:
            chunks = cargar_chunks(self.ruta)
            embeddings = self._embeddings or get_gemini_embeddings()
            self._vectorstore = Chroma.from_documents(
                documents=chunks,
                embedding=embeddings,
                ids=[c.metadata["chunk_id"] for c in chunks],
                collection_name=self.nombre_coleccion,
                collection_metadata={"hnsw:space": "cosine"},
            )
        return self._vectorstore

    @property
    def llm(self):
        if self._llm is None:
            self._llm = get_gemini_llm(temperature=0)
        return self._llm

    def recuperar(self, consulta: str, top_k: int | None = None) -> list[tuple[Document, float]]:
        """Devuelve [(chunk, distancia_coseno)] de los top_k chunks mas cercanos."""
        k = top_k or self.top_k
        return self.vectorstore.similarity_search_with_score(consulta, k=k)

    @staticmethod
    def armar_contexto(resultados: list[tuple[Document, float]]) -> str:
        """Cada chunk va etiquetado con su [CITA] para que el LLM pueda citarla tal cual."""
        bloques = [
            f"[CITA: {doc.metadata['cita']}]\n{doc.page_content}" for doc, _ in resultados
        ]
        return "\n\n---\n\n".join(bloques)

    def responder(self, consulta: str, top_k: int | None = None) -> str:
        if not consulta or not consulta.strip():
            return "Indica tu pregunta sobre la tarifa o el reglamento de TaxiAndes."

        resultados = self.recuperar(consulta, top_k)
        contexto = self.armar_contexto(resultados)
        mensaje = self.llm.invoke(
            [
                {"role": "system", "content": PROMPT_SISTEMA},
                {"role": "user", "content": f"CONTEXTO:\n{contexto}\n\nPREGUNTA: {consulta}"},
            ]
        )
        return _extraer_texto(mensaje.content).strip()


@lru_cache(maxsize=1)
def _agente_por_defecto() -> AgenteNormativa:
    # Una unica instancia por proceso: el indice se embebe una sola vez.
    return AgenteNormativa(nombre_coleccion=f"{NOMBRE_COLECCION}_{uuid4().hex[:8]}")


# --------------------------------------------------------------------------- #
# 3. Interfaces publicas
# --------------------------------------------------------------------------- #
def consultar_normativa(consulta: str) -> str:
    """Contrato con el orquestador: responde con la normativa de TaxiAndes citando la seccion.

    Si el dato no existe en los documentos, devuelve MENSAJE_SIN_INFORMACION.
    """
    return _agente_por_defecto().responder(consulta)


@tool
def consultar_normativa_tool(pregunta: str) -> str:
    """Responde preguntas sobre la normativa de TaxiAndes: tarifa (arranque, km, espera), horario
    diurno/nocturno, carrera minima, tarifas fijas (aeropuerto, terminales), recargos de equipaje,
    descuentos, redondeo, km en vacio, carreras agendadas, puntualidad, prioridades, capacidad del
    vehiculo y datos obligatorios para registrar una carrera. Cita documento y seccion. Si el dato
    no esta en los documentos, responde que no tiene esa informacion."""
    return consultar_normativa(pregunta)
