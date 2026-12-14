# TaxiAndes — Asistente Conversacional con LangChain y Google Gemini

Proyecto del **Semillero de Inteligencia Artificial** desarrollado por el equipo **Jensen Never Left** para la planificacion, normativa, ubicacion de lugares y optimizacion de rutas/cobros de taxis en Quito.

## Integrantes y Roles
- **Allan Gabriel Bravo Guerrero:** Orquestacion (src/orchestrator/graph_orquestador.py), contratos (src/contracts.py), configuracion (src/config.py), repositorio GitHub, integracion final y edicion/coordinacion del video.
- **Victor Ivan Moran Baque:** Agente RAG de normativa y tarifas (Equipo_3_TaxiAndes/base_conocimiento/).
- **Geovanny Ezequiel Gomez Ruiz:** Agente RAG de lugares con coordenadas en metadata (1 chunk por lugar en Equipo_3_TaxiAndes/datos_mapa/) y apoyo multimodal/accion (Equipo_3_TaxiAndes/imagenes/agenda_carreras.png).
- **Edison Arturo Salinas Cruz:** Herramienta de ruta sobre el grafo vial de Quito (Equipo_3_TaxiAndes/datos_mapa/grafo_taxiandes_drive.graphml) con Dijkstra, optimizacion de km en vacio mediante fuerza bruta vs. vecino mas cercano, y apoyo en QA/pruebas.

## Instalacion y Uso Local
1. Clonar el repositorio: git clone [https://github.com/MILKCRY23/taxiandes-ia-semillero.git](https://github.com/MILKCRY23/taxiandes-ia-semillero.git)
2. Entrar a la carpeta: cd taxiandes-ia-semillero
3. Instalar dependencias: python -m pip install langchain-core langchain-google-genai python-dotenv
4. Crear el archivo .env a partir de .env.example y colocar GOOGLE_API_KEY.
5. Ejecutar prueba base: python -m tests.test_flujo_integrado

## Guion Sugerido para el Video (Max. 10 Minutos)
1. **Introduccion y arquitectura (0:00 - 1:30):** Presentacion del equipo, roles y flujo del orquestador con Gemini (gemini-3.1-flash-lite) y embeddings (gemini-embedding-001).
2. **Normativa y lugares (1:30 - 3:30):** Consulta de ordenanza/tarifario y busqueda de lugares/estacionamientos con coordenadas.
3. **Ruta, Dijkstra y fuerza bruta vs. vecino mas cercano (3:30 - 5:30):** Uso del grafo de Quito y comparacion de km en vacio frente al orden original de la agenda.
4. **Escenario con agenda_carreras.png (5:30 - 8:00):** Lectura de las 5 carreras, validacion de las 3 maletas de Ana ("una es de mano"), orden sugerido, ahorro de km en vacio y cobros de Luis, Ana y Sra. Carmen.
5. **5 casos de control y cierre (8:00 - 10:00):** Carrera minima nocturna (USD 1,75, seccion 4), Uber al aeropuerto ("No tengo esa informacion"), "el parque" sin especificar, carreras 10:50 vs. 11:05 con misma distancia y adulto mayor al aeropuerto (USD 26,00 fijos sin descuento).

## Decisiones de Ingeniería (Clases 1 a 5)

- **Ventana de contexto y tokens (Clase 1):** Enviar todas las fichas de lugares/estacionamientos y todo el grafo vial al LLM en cada turno consumiría decenas de miles de tokens innecesarios, aumentaría la latencia y diluiría la precisión en reglas puntuales. Por ello, los lugares se recuperan por similitud semántica (1 chunk por lugar) y las distancias se calculan sobre el grafo con Dijkstra.
- **Modelo, temperature y costo (Clase 2):** Se utiliza `gemini-3.1-flash-lite` con `temperature` baja (`0` a `0.1`) para favorecer respuestas consistentes, apego estricto a las reglas y extracción estructurada sin inventar datos, manteniendo bajo el costo por conversación.
- **System Prompt y Few Shot JSON (Clase 3):** El `SYSTEM_PROMPT` fija rol, restricciones anti-alucinación, desambiguación y delegación a tools; para extraer paradas desde `agenda_carreras.png` o consultas multi-parada se estructuran salidas JSON con ejemplos *Few Shot* (pasajero, origen, destino, hora y observaciones de equipaje o edad).
- **Fallo de búsqueda semántica y mitigación (Clase 4):** Expresiones ambiguas o coloquiales como "el parque" o variaciones de escritura pueden devolver candidatos múltiples o imprecisos; se mitiga guardando campos estructurados (`Nombre`, `Sector`, `Parroquia`, `LATITUD`, `LONGITUD`) en `metadata` y pidiendo aclaración cuando hay ambigüedad.
- **Experimentos de `top_k` (Clase 5):** Se contrastan valores bajos (`k=2` o `k=3`) frente a valores mayores (`k=5` o `k=6`) en las colecciones de Chroma con métrica coseno: un `top_k` acotado evita ruido en consultas normativas, mientras que un `top_k` moderado (`3`–`5`) ayuda a detectar múltiples lugares al desambiguar.

## Instalacion y uso local
1. Clonar el repositorio: git clone [https://github.com/MILKCRY23/taxiandes-ia-semillero.git](https://github.com/MILKCRY23/taxiandes-ia-semillero.git)
2. Entrar a la carpeta: cd taxiandes-ia-semillero
3. Crear y activar el entorno virtual (Python 3.12): python -m venv .venv y .\.venv\Scripts\Activate.ps1
4. Instalar todas las dependencias: pip install -r requirements.txt
5. Crear el archivo .env a partir de .env.example y configurar GOOGLE_API_KEY.
6. Iniciar el asistente en modo chat interactivo:
   - python main.py
7. Ejecutar pruebas de verificacion:
   - python -m tests.test_flujo_integrado
   - python -m tests.test_integracion_completa
   - python -m tests.test_escenario_video_mock

## Video de presentacion
Enlace al video: Pendiente de subir (se agregara aqui antes de enviar la entrega).
## Video Demostrativo
* [Ver demostración del proyecto TaxiAndes en Google Drive](https://drive.google.com/file/d/1RY55Ik2p2zyrnXksfb9NjWCvY2suFvYv/view?usp=sharing)

