from collections import defaultdict
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from src.config import get_gemini_llm

SYSTEM_PROMPT = """Eres el asistente conversacional de TaxiAndes para planificacion y operacion en Quito.
Reglas obligatorias:
1. JAMAS inventes tarifas, valores en dolares, recargos, descuentos ni reglas de memoria. Usa UNICAMENTE la informacion provista por los modulos de normativa y cobro de TaxiAndes. Si no consta en los documentos disponibles, indica claramente que no tienes esa informacion. Habla siempre de forma natural y nunca menciones etiquetas internas ni nombres entre corchetes como [Normativa] o [Cobro].
2. Si falta un dato clave para ubicar un lugar (por ejemplo, "el parque" sin especificar cual), pregunta de forma clara cual es.
3. Nunca calcules rutas, distancias, km en vacio ni tiempos de memoria; delega siempre al modulo de ruta.
4. Si se adjunta una imagen (como agenda_carreras.png), usa el modulo multimodal, aplica las reglas del reglamento (capacidad, recargos, descuentos y excepciones como tarifa fija al aeropuerto) y recuerda la conversacion previa del mismo hilo (thread_id).
Responde en espanol de forma clara, precisa y verificable."""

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
    def __init__(
        self,
        normativa_fn=None,
        lugares_fn=None,
        cobro_fn=None,
        ruta_fn=None,
        multimodal_fn=None,
    ):
        self.llm = get_gemini_llm(temperature=0.1)
        self.normativa_fn = normativa_fn
        self.lugares_fn = lugares_fn
        self.cobro_fn = cobro_fn
        self.ruta_fn = ruta_fn
        self.multimodal_fn = multimodal_fn
        self.historiales: dict[str, list] = defaultdict(list)

    def responder(
        self,
        consulta: str,
        imagen_path: str | None = None,
        thread_id: str = "default",
    ) -> str:
        contexto_extra = []
        if imagen_path and self.multimodal_fn:
            contexto_extra.append(f"[Multimodal]: {self.multimodal_fn(imagen_path)}")

        router_prompt = (
            "Clasifica la consulta en una o mas etiquetas separadas por coma "
            "entre: NORMATIVA, LUGARES, COBRO, RUTA, MULTIMODAL, GENERAL.\n"
            "Usa NORMATIVA siempre que se pregunte por tarifas, carrera minima, descuentos, recargos, ordenanzas o reglas.\n"
            f"Consulta: {consulta}"
        )
        raw_intenciones = self.llm.invoke([HumanMessage(content=router_prompt)]).content
        intenciones = _extraer_texto(raw_intenciones).upper()

        if ("NORMATIVA" in intenciones or "COBRO" in intenciones) and self.normativa_fn:
            contexto_extra.append(f"[Normativa]: {self.normativa_fn(consulta)}")
        if ("LUGARES" in intenciones or "RUTA" in intenciones) and self.lugares_fn:
            contexto_extra.append(f"[Lugares]: {self.lugares_fn(consulta)}")
        if "COBRO" in intenciones and self.cobro_fn:
            contexto_extra.append(f"[Cobro]: {self.cobro_fn(consulta)}")
        if "RUTA" in intenciones and self.ruta_fn:
            contexto_extra.append(f"[Ruta]: {self.ruta_fn(consulta)}")

        contenido_usuario = consulta
        if contexto_extra:
            contenido_usuario += "\n\nContexto obtenido de los modulos:\n" + "\n".join(contexto_extra)

        mensajes = [SystemMessage(content=SYSTEM_PROMPT)]
        mensajes.extend(self.historiales[thread_id])
        mensajes.append(HumanMessage(content=contenido_usuario))

        respuesta = self.llm.invoke(mensajes)
        texto_respuesta = _extraer_texto(respuesta.content)

        self.historiales[thread_id].append(HumanMessage(content=consulta))
        self.historiales[thread_id].append(AIMessage(content=texto_respuesta))

        return texto_respuesta
