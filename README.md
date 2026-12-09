# 🌱 Florencio, el bestie de tus matas — chat especialista en huerta urbana y cuidado de plantas

Proyecto final del Módulo 3 (*Inteligencia Artificial Aplicada a Datos*, Nodo – EAFIT).
Un chat de IA que responde sobre **huertas urbanas y cuidado de plantas en casa** apoyándose en guías técnicas,
**citando sus fuentes** y **admitiendo cuando no sabe**.

> **Tema en una frase (ajústala):** Asistente de huerta urbana y cuidado de plantas en casa, basado en guías técnicas del Jardín Botánico de Bogotá, Agrosavia, la FAO y el MITECO.

**Autora:** _TODO tu nombre_ · **Endpoint del agente:** _TODO pega aquí la URL cuando lo despliegues_

## ¿Cómo funciona? (RAG con arquitectura medallón)

```
PDFs ──► BRONCE ──► PLATA ──► ORO ──► ÍNDICE VECTORIAL ──► AGENTE ──► ENDPOINT
        (archivos   (texto    (chunks   (búsqueda por       (prompt +   (URL para
         tal cual)   limpio)   + id)     significado)        búsqueda)   consumirlo)
```

1. **Bronce:** se guardan los PDFs sin transformar.
2. **Plata:** `ai_parse_document` extrae el texto y un modelo lo convierte en markdown limpio.
3. **Oro:** el texto se parte en *chunks* (con *overlap*) y se les asigna un `id`.
4. **Vector Search:** los chunks se convierten en *embeddings* y se indexan.
5. **Agente:** un modelo con un prompt (personalidad + reglas) que **busca en el índice** antes de responder (ciclo ReAct).
6. **Evaluación:** jueces de IA + preguntas de prueba (*golden set*).
7. **Despliegue:** el agente queda expuesto como endpoint en Model Serving.

## Estructura del repositorio

```
├── README.md
├── fuentes/LISTA_DE_FUENTES.md     # origen y permiso de uso de cada documento
├── docs/
│   ├── BITACORA.md                 # qué investigué, probé, falló y aprendí
│   └── PREGUNTAS_DE_PRUEBA.md      # golden set (13 preguntas, borrador)
└── notebooks/
    ├── 00_config.py                # nombres de catálogo, esquema, tablas, modelos
    ├── 01_bronce_ingesta.py
    ├── 02_plata_extraccion.py
    ├── 03_oro_chunks.py
    ├── 04_vector_search.py
    ├── agent.py                    # código del agente (personalidad en SYSTEM_PROMPT)
    ├── 05_agente_driver.py         # probar, registrar y desplegar el agente
    └── 06_evaluacion.py            # evaluación con jueces de IA
```

Los notebooks están en el formato de código fuente de Databricks (`.py`), así que se importan directo al workspace y se leen bien en GitHub.

## Cómo ejecutarlo (Databricks)

1. **Sube este repo a GitHub** (repositorio nuevo).
2. En Databricks: *Workspace → Create → Git folder* y pega la URL de tu repositorio.
3. Abre `notebooks/00_config.py` y ejecútalo (crea el esquema y los volúmenes). **Revisa los `TODO`** (endpoint de Vector Search y modelo de embeddings).
4. Descarga tus PDFs (ver `fuentes/LISTA_DE_FUENTES.md`) y súbelos al volumen `docs`
   (*Catalog → tu catálogo → `huerta_urbana` → Volumes → `docs` → Upload to this volume*).
5. Ejecuta **en orden y esperando a que cada uno termine**: `01` → `02` → `03` → `04`.
6. Revisa `notebooks/agent.py` (catálogo, esquema, **SYSTEM_PROMPT**) y ejecuta `05_agente_driver.py` hasta antes del despliegue.
7. Evalúa con `06_evaluacion.py`, ajusta, vuelve a evaluar.
8. Despliega (última celda de `05`) cerca de la demo y copia la URL del endpoint.

## Decisiones de diseño

- **Solo RAG, sin herramientas extra:** el agente usa una única herramienta (búsqueda en los documentos). Las herramientas adicionales son opcionales según el enunciado.
- **Reglas de seguridad en el prompt:** no da dosis ni productos químicos específicos, no identifica plantas por foto, no habla de precios, resiste intentos de cambiarle las reglas. *(Son decisiones tuyas: cámbialas y explica por qué en la bitácora.)*
- **Aclara las diferencias de clima:** algunas fuentes son de España y el chat debe advertir que el clima de Bogotá es distinto.

## Alcance y limitaciones

- Solo texto: no identifica plantas por fotos, únicamente orienta con base en descripciones de las fuentes.
- Información orientativa; **no reemplaza la asesoría de un técnico agrícola**.
- Solo conoce lo que está en los documentos cargados.

## Fuentes y licencias

Ver [`fuentes/LISTA_DE_FUENTES.md`](fuentes/LISTA_DE_FUENTES.md). Los PDFs no se incluyen en el repositorio.

## Créditos

Basado en el material del curso (repositorio `genaibootcamcourse` del profesor Alejandro Jaramillo) y adaptado a este proyecto.
