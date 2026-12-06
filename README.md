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
