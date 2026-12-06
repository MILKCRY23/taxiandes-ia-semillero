from langchain_core.messages import HumanMessage, SystemMessage
from src.config import get_gemini_llm

SYSTEM_PROMPT = """Eres el asistente conversacional de TaxiAndes para planificacion y operacion con mapa real de Quito.
Reglas:
1. Para tarifas, ordenanzas o reglas de conductores, usa exclusivamente el modulo de normativa.
2. Para ubicar lugares o estacionamientos en Quito y obtener coordenadas, usa el modulo de lugares.
3. Nunca calcules rutas, distancias ni tiempos de memoria: delega siempre a la herramienta de ruta.
4. Si se adjunta o menciona una imagen, usa el modulo multimodal.
Responde en espanol de forma clara y precisa."""

def _extraer_texto(contenido) -> str:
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

class TaxiAndesOrquestador:
    def __init__(self, normativa_fn=None, lugares_fn=None, ruta_fn=None, multimodal_fn=None):
        self.llm = get_gemini_llm(temperature=0.2)
        self.normativa_fn = normativa_fn
        self.lugares_fn = lugares_fn
        self.ruta_fn = ruta_fn
        self.multimodal_fn = multimodal_fn

    def responder(self, consulta: str, imagen_path: str | None = None) -> str:
        contexto_extra = []
        if imagen_path and self.multimodal_fn:
            contexto_extra.append(f"[Imagen]: {self.multimodal_fn(imagen_path)}")

        router_prompt = (
            "Clasifica la consulta en una o mas etiquetas separadas por coma "
            "entre: NORMATIVA, LUGARES, RUTA, MULTIMODAL, GENERAL.\n"
            f"Consulta: {consulta}"
        )
        raw_intenciones = self.llm.invoke([HumanMessage(content=router_prompt)]).content
        intenciones = _extraer_texto(raw_intenciones).upper()

        if "NORMATIVA" in intenciones and self.normativa_fn:
            contexto_extra.append(f"[Normativa]: {self.normativa_fn(consulta)}")
        if ("LUGARES" in intenciones or "RUTA" in intenciones) and self.lugares_fn:
            contexto_extra.append(f"[Lugares]: {self.lugares_fn(consulta)}")
        if "RUTA" in intenciones and self.ruta_fn:
            contexto_extra.append(f"[Ruta]: {self.ruta_fn(consulta)}")

        contenido_usuario = consulta
        if contexto_extra:
            contenido_usuario += "\n\nContexto obtenido de los modulos:\n" + "\n".join(contexto_extra)

        respuesta = self.llm.invoke([
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=contenido_usuario),
        ])
        return _extraer_texto(respuesta.content)
