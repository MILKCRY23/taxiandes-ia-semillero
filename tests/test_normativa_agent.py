"""Pruebas OFFLINE del agente de normativa (no usan Internet ni GOOGLE_API_KEY).

Se reemplazan los embeddings y el LLM de Gemini por versiones falsas para verificar la
logica propia del modulo: chunking por seccion, metadata, coleccion Chroma con coseno,
etiquetado de citas en el contexto y manejo de consultas vacias.

Ejecutar:  python -m tests.test_normativa_agent      (o)      pytest tests/test_normativa_agent.py
Las pruebas con Gemini real estan en tests/test_normativa_agent_live.py
"""

import hashlib
import re
import unicodedata
from types import SimpleNamespace
from uuid import uuid4

from langchain_core.embeddings import Embeddings

from src.agents.normativa_agent import (
    MENSAJE_SIN_INFORMACION,
    PROMPT_SISTEMA,
    RUTA_BASE_CONOCIMIENTO,
    AgenteNormativa,
    cargar_chunks,
    chunkear_por_seccion,
)


class EmbeddingsFalsos(Embeddings):
    """Bolsa de palabras hasheada (sin acentos): sirve para probar el cableado, no la semantica."""

    DIM = 512

    def _vec(self, texto: str) -> list[float]:
        texto = unicodedata.normalize("NFD", texto.lower())
        texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
        v = [0.0] * self.DIM
        for palabra in re.findall(r"[a-z0-9]+", texto):
            v[int(hashlib.md5(palabra.encode()).hexdigest(), 16) % self.DIM] += 1.0
        return v

    def embed_documents(self, texts):
        return [self._vec(t) for t in texts]

    def embed_query(self, text):
        return self._vec(text)


class LLMFalso:
    """Guarda los mensajes recibidos y devuelve una respuesta fija."""

    def __init__(self, respuesta="respuesta de prueba"):
        self.respuesta = respuesta
        self.mensajes = None

    def invoke(self, mensajes):
        self.mensajes = mensajes
        return SimpleNamespace(content=self.respuesta)


def _agente(llm=None, top_k=4):
    # Nombre de coleccion unico para que las pruebas no se pisen entre si.
    return AgenteNormativa(
        embeddings=EmbeddingsFalsos(),
        llm=llm or LLMFalso(),
        top_k=top_k,
        nombre_coleccion=f"test_{uuid4().hex[:8]}",
    )


def _por_cita(chunks):
    return {c.metadata["cita"]: c for c in chunks}


def test_un_chunk_por_seccion_en_cada_documento():
    chunks = cargar_chunks(RUTA_BASE_CONOCIMIENTO)
    por_doc = {}
    for c in chunks:
        por_doc.setdefault(c.metadata["documento"], []).append(c.metadata["seccion"])
    assert por_doc["Ordenanza Tarifaria"] == list(range(1, 10))
    assert por_doc["Reglamento de Operacion"] == list(range(1, 10))


def test_cada_chunk_vale_por_si_solo_y_tiene_metadata():
    for c in cargar_chunks(RUTA_BASE_CONOCIMIENTO):
        m = c.metadata
        assert c.page_content.startswith(f"{m['documento']} - Seccion {m['seccion']}.")
        assert m["cita"] == f"{m['documento']}, seccion {m['seccion']}"
        assert m["fuente"].endswith(".txt")
        # El encabezado del archivo (aviso de documento ficticio) no debe colarse en el chunk.
        assert "Documento ficticio" not in c.page_content


def test_los_valores_clave_quedan_en_su_seccion():
    chunks = _por_cita(cargar_chunks(RUTA_BASE_CONOCIMIENTO))
    assert "1,75" in chunks["Ordenanza Tarifaria, seccion 4"].page_content  # minima nocturna
    assert "26,00" in chunks["Ordenanza Tarifaria, seccion 5"].page_content  # aeropuerto
    assert "0,45" in chunks["Ordenanza Tarifaria, seccion 3"].page_content  # km nocturno
    assert "50 %" in chunks["Ordenanza Tarifaria, seccion 7"].page_content  # descuento
    assert "2 maletas grandes" in chunks["Reglamento de Operacion, seccion 7"].page_content
    assert "valor cobrado" in chunks["Reglamento de Operacion, seccion 8"].page_content


def test_no_mezcla_secciones_vecinas():
    chunks = _por_cita(cargar_chunks(RUTA_BASE_CONOCIMIENTO))
    s4 = chunks["Ordenanza Tarifaria, seccion 4"].page_content
    assert "CARRERA MÍNIMA" in s4 and "TARIFAS FIJAS" not in s4 and "REDONDEO" not in s4


def test_chunking_tolera_saltos_de_linea_windows():
    texto = "TITULO\r\n\r\n1. OBJETIVO\r\nTexto uno.\r\n\r\n2. COMPONENTES\r\n- Valor: USD 1,00.\r\n"
    chunks = chunkear_por_seccion(texto, "01_Ordenanza_Tarifaria_TaxiAndes.txt")
    assert [c.metadata["seccion"] for c in chunks] == [1, 2]
    assert chunks[1].page_content.endswith("USD 1,00.")


def test_la_coleccion_usa_metrica_coseno():
    agente = _agente()
    coleccion = agente.vectorstore._collection
    assert coleccion.metadata["hnsw:space"] == "cosine"
    assert coleccion.count() == 18


def test_recuperar_devuelve_la_seccion_correcta_y_respeta_top_k():
    agente = _agente()
    for k in (2, 4):
        resultados = agente.recuperar("carrera minima nocturna", top_k=k)
        assert len(resultados) == k
    citas = [d.metadata["cita"] for d, _ in agente.recuperar("carrera minima nocturna", top_k=2)]
    assert "Ordenanza Tarifaria, seccion 4" in citas


def test_responder_inyecta_contexto_con_citas_y_devuelve_texto_del_llm():
    llm = LLMFalso("USD 1,75 (Ordenanza Tarifaria, seccion 4).")
    agente = _agente(llm)
    respuesta = agente.responder("carrera minima nocturna")
    assert respuesta == "USD 1,75 (Ordenanza Tarifaria, seccion 4)."

    sistema, usuario = llm.mensajes
    assert sistema["content"] == PROMPT_SISTEMA
    assert "[CITA: Ordenanza Tarifaria, seccion 4]" in usuario["content"]
    assert "PREGUNTA: carrera minima nocturna" in usuario["content"]


def test_prompt_exige_el_mensaje_de_sin_informacion():
    assert MENSAJE_SIN_INFORMACION in PROMPT_SISTEMA
    assert "UNICAMENTE" in PROMPT_SISTEMA


def test_consulta_vacia_no_llama_al_llm():
    llm = LLMFalso()
    assert "pregunta" in _agente(llm).responder("   ").lower()
    assert llm.mensajes is None


def test_contenido_en_bloques_de_gemini():
    llm = LLMFalso([{"type": "text", "text": "Respuesta en bloque"}])
    assert _agente(llm).responder("tarifa") == "Respuesta en bloque"


if __name__ == "__main__":
    pruebas = [(n, f) for n, f in globals().items() if n.startswith("test_") and callable(f)]
    for nombre, fn in pruebas:
        fn()
        print(f"OK  {nombre}")
    print(f"\n{len(pruebas)} pruebas offline del agente de normativa: todas pasaron.")
