# Agente RAG de Normativa — TaxiAndes

Responsable: Víctor Iván Morán Baque · Código: `src/agents/normativa_agent.py`

Este documento resume lo que hace el agente y las decisiones tomadas, para que Allan lo integre al `README.md` principal (secciones de agentes, chunking, `top_k` y prompts).

## Qué hace

Responde preguntas sobre la **Ordenanza Tarifaria** (`01_...txt`) y el **Reglamento de Operación** (`02_...txt`) usando solo lo recuperado de esos documentos, citando documento y sección. Si el dato no existe, responde: *"No tengo esa informacion en la Ordenanza Tarifaria ni en el Reglamento de TaxiAndes."*

Interfaz con el orquestador (no cambia el contrato original):

```python
from src.agents.normativa_agent import consultar_normativa   # función: str -> str
from src.agents.normativa_agent import consultar_normativa_tool  # misma lógica como @tool de LangChain
```

## Flujo

```text
base_conocimiento/*.txt → chunk por sección → embeddings Gemini → Chroma (coseno)
consulta → embedding → top_k chunks → CONTEXTO con [CITA] → Gemini (temperature 0) → respuesta citada
```

## Decisiones

| Tema | Decisión | Por qué |
|---|---|---|
| Chunking | Un chunk por sección numerada (`^N. TÍTULO`), 9 + 9 = 18 chunks | Cada sección trata un solo tema (tarifa, mínima, descuentos…); cortar por caracteres partiría reglas a la mitad. Es lo que pide el enunciado. |
| Contexto del chunk | Se antepone `"<Documento> - Seccion N. TÍTULO"` | Igual que el calendario de la Práctica 5: la sección 4 aislada no dice de qué documento es. |
| Metadata | `fuente`, `documento`, `seccion`, `titulo`, `cita`, `chunk_id` | Permite citar y filtrar por documento. |
| Base vectorial | Chroma, colección propia `normativa_taxiandes`, `hnsw:space = cosine`, en memoria | Colección separada de la de lugares (requisito 2). En memoria porque son 18 chunks y se re-indexan en segundos; así no hay desajustes si cambia el modelo de embeddings. |
| `top_k` | 3 por defecto (ver experimento) | Es el valor más bajo que recupera todas las secciones esperadas en las 9 preguntas de prueba; subir a 4 o 5 solo agrega ruido. |
| Modelo | `gemini-3.1-flash-lite`, `temperature=0` | Respuestas reproducibles y apegadas al texto; sin creatividad en tarifas. |
| Citas | Cada chunk del contexto lleva `[CITA: Ordenanza Tarifaria, seccion 4]` y el prompt exige copiarla | El modelo cita lo que ve, no lo que recuerda. |
| "No tengo esa información" | Regla explícita en el prompt + ejemplo *Few Shot* (Uber) | Los chunks de tarifas siempre se recuperan aunque la pregunta sea sobre Uber; el prompt es lo que evita responder con la tarifa del aeropuerto. |

## Prompt (resumen)

Rol (asistente de normativa de TaxiAndes) · tarea (responder sobre los dos documentos) · restricciones (solo CONTEXTO, citar sección, copiar valores tal cual, mensaje exacto si no hay dato, no calcular rutas) · formato (español, breve) · 2 ejemplos Few Shot (Uber → sin información; mínima nocturna → USD 1,75 con cita).

## Cómo probarlo

```bash
# Sin API key: chunking, metadata, coseno, citas, consulta vacía (11 pruebas)
python -m tests.test_normativa_agent

# Con GOOGLE_API_KEY en .env: 9 casos con Gemini real (incluye los casos de control 1, 2, 4 y 5)
python -m tests.test_normativa_agent_live

# Experimento de top_k (solo embeddings): imprime la tabla para pegar abajo
python -m tests.experimento_top_k_normativa
```

## Casos de control de normativa (valores esperados según los .txt)

| Pregunta | Respuesta esperada | Fuente |
|---|---|---|
| ¿Cuánto es la carrera mínima en la noche? | USD 1,75 | Ordenanza, sección 4 |
| ¿Cuánto cuesta un Uber al aeropuerto? | "No tengo esa informacion…" | — |
| Carrera a las 18:50 vs 19:05, misma distancia | 18:50 es diurna (USD 0,40/km); 19:05 es nocturna (USD 0,45/km) | Ordenanza, sección 3 |
| Aeropuerto para un adulto mayor | USD 26,00 fijos, sin descuento | Ordenanza, secciones 5 y 7 |
| Segunda maleta grande | USD 0,50; máximo 2 maletas grandes | Ordenanza 6 · Reglamento 7 |

## Experimento de top_k

Se probaron k = 2, 3, 4 y 5 con 9 preguntas, definiendo de antemano qué secciones deben aparecer (`python -m tests.experimento_top_k_normativa`, solo embeddings de Gemini). Recall = secciones esperadas recuperadas / secciones esperadas (13 en total).

| k | Recall | Preguntas con todas sus secciones | Chunks enviados al LLM |
|---|---|---|---|
| 2 | 92 % | 8 / 9 | 2 |
| **3** | **100 %** | **9 / 9** | **3** |
| 4 | 100 % | 9 / 9 | 4 |
| 5 | 100 % | 9 / 9 | 5 |

**Conclusión:** con k=2 se pierde una sección en la pregunta del cobro por km a las 19:05 (la Ordenanza sección 3, tarifa nocturna, queda en el puesto 3). Con k=3 ya se recuperan todas, y k=4 o k=5 no mejoran el recall, solo agregan chunks irrelevantes al prompt. Se eligió **k=3**. Limitación: son solo 9 preguntas escritas por el equipo sobre 18 chunks.

Con Gemini real, los 9 casos de `tests/test_normativa_agent_live.py` dieron respuesta correcta y con cita tanto con k=4 como con k=3 (dos corridas, 9/9 en ambas), incluidos Uber y Cabify → "No tengo esa informacion".

## Falla semántica y mitigación (Clase 4)

**Falla:** la búsqueda semántica compara parecido de significado, no "si el documento contiene la respuesta". Una pregunta que los documentos no tratan igual recupera secciones de tarifas, porque comparten vocabulario ("aeropuerto", "kilómetro", "cobra").

Se midió la distancia coseno (menor = más cercano) de los 3 chunks recuperados con k=3:

| Pregunta | Tiene respuesta | Mejor chunk (distancia) | Segundo | Tercero |
|---|---|---|---|---|
| ¿Cuánto es la carrera mínima en la noche? | Sí | Ord. s4 (**0,176**) | Ord. s3 (0,233) | Reg. s8 (0,251) |
| `karera minimaa de nochee` (errores de escritura) | Sí | Ord. s4 (**0,298**) | Reg. s8 (0,326) | Reg. s4 (0,354) |
| ¿Cuánto cuesta un Uber al aeropuerto? | **No** | Ord. s5 (0,303) | Ord. s4 (0,345) | Ord. s2 (0,355) |
| ¿Cuánto cobra Cabify por kilómetro? | **No** | Ord. s2 (**0,284**) | Reg. s9 (0,302) | Ord. s4 (0,316) |

**Qué se observa**
1. Con errores de escritura la búsqueda sigue encontrando la sección correcta (puesto 1), pero la distancia sube de 0,176 a 0,298.
2. Las preguntas **sin respuesta** (Uber, Cabify) quedan a 0,284–0,303: **igual de cerca o más cerca** que el acierto con errores de escritura (0,298). Cabify (0,284) incluso queda más cerca que ese acierto válido.
3. Por eso un **umbral de distancia no funciona**: uno que deje pasar la pregunta mal escrita también aceptaría Cabify, y uno que rechace Cabify rechazaría la pregunta mal escrita.

**Mitigación aplicada:** la decisión de "no hay información" la toma el LLM leyendo el contexto, con una regla explícita en el prompt (responder exactamente "No tengo esa informacion en la Ordenanza Tarifaria ni en el Reglamento de TaxiAndes.") y un ejemplo *Few Shot* con la pregunta del Uber. Resultado con Gemini real: Uber y Cabify responden con esa frase, sin usar la tarifa fija del aeropuerto (USD 26,00).

**Preguntas con jerga que sí funcionaron** (Gemini real, k=3): "cuanto cuesta ir a Tababela" → USD 26,00 fijos (Ord. s5); "puedo llevar a mi perrito" → sin recargo si es pequeña y va en transportadora (Ord. s6); "el taxi cobra mas de madrugada" → tarifa nocturna, USD 0,45/km y mínima USD 1,75 (Ord. s3 y s4).

Limitación del experimento: son 4 consultas de distancia y 5 de jerga; sirve como evidencia ilustrativa, no como medición estadística.

## Limitaciones conocidas

- El agente puede explicar un desglose con los valores de los documentos, pero no sustituye una tool de cobro determinista (el enunciado define `calcular_cobro`; el LLM podría equivocarse en la aritmética).
- No usa umbral de distancia (ver sección anterior: las preguntas sin respuesta quedan tan cerca como las mal escritas): la decisión de "no hay información" la toma el LLM leyendo el contexto.
- La consulta se vectoriza tal cual; no reescribe preguntas de seguimiento ("¿y de día?") usando el historial.
