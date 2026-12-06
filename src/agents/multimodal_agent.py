import base64
from pathlib import Path
from langchain_core.messages import HumanMessage
from src.config import get_gemini_llm

def analizar_imagen_agenda(imagen_path: str) -> str:
    """
    Modulo Multimodal (Geovanny + integracion):
    Extrae las carreras de Equipo_3_TaxiAndes/imagenes/agenda_carreras.png
    (pasajero, origen, destino, hora limite, edad o maletas) usando Gemini multimodal.
    """
    ruta = Path(imagen_path)
    if not ruta.exists():
        return f"No se encontro la imagen en {imagen_path}"
    llm = get_gemini_llm(temperature=0.1)
    img_b64 = base64.b64encode(ruta.read_bytes()).decode("utf-8")
    msg = HumanMessage(content=[
        {"type": "text", "text": "Extrae todas las carreras de esta agenda con pasajero, origen, destino, hora y observaciones (maletas, edad, citas)."},
        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_b64}"}},
    ])
    resp = llm.invoke([msg]).content
    if isinstance(resp, list):
        return "\n".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in resp)
    return str(resp)
