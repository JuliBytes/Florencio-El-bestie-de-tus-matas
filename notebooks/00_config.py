# Databricks notebook source
# MAGIC %md
# MAGIC # 00 · Configuración común
# MAGIC Este notebook reemplaza al `Lab_Setup` del curso. Todos los demás notebooks lo ejecutan con `%run ./00_config`.
# MAGIC
# MAGIC Aquí se definen **en un solo lugar** los nombres de catálogo, esquema, volúmenes, tablas, índice y modelos.
# MAGIC Si algo cambia (por ejemplo el modelo de embeddings), se cambia aquí.
# MAGIC
# MAGIC **Después de ejecutarlo**, sube tus PDFs al volumen `docs` (Catalog → tu esquema → Volumes → docs → *Upload to this volume*).

# COMMAND ----------

# ── Nombres del proyecto ───────────────────────────────────────────────
CATALOG = spark.sql("SELECT current_catalog()").collect()[0][0]
SCHEMA = "huerta_urbana"

DOCS_VOLUME = "docs"   # aquí van tus PDFs
IMGS_VOLUME = "imgs"   # aquí deja imágenes el parser de documentos

# Tablas del medallón
BRONZE_TABLE = "bronze_docs_raw"
SILVER_TABLE = "silver_docs_parsed"
GOLD_TABLE = "gold_docs_chunked"

# Vector Search
# TODO: si en clase ya creaste un endpoint ("vs_endpoint"), REÚSALO (en cuenta free probablemente hay pocos endpoints permitidos).
VS_ENDPOINT_NAME = "vs_endpoint"
VS_INDEX_NAME = f"{CATALOG}.{SCHEMA}.huerta_vs_index"

# Modelos
# TODO (importante): este modelo de embeddings es el del curso y es en INGLÉS.
# Tus fuentes están en español: revisa en "Serving" si tu cuenta tiene uno multilingüe y cámbialo aquí.
EMBEDDING_MODEL = "databricks-gte-large-en"
PARSER_LLM = "databricks-gpt-oss-20b"      # convierte el PDF parseado en texto limpio (Plata)
AGENT_LLM = "databricks-gpt-oss-120b"      # el "cerebro" del agente

# Agente registrado en Unity Catalog
UC_MODEL_NAME = f"{CATALOG}.{SCHEMA}.huerta_agent"

# ── Crear esquema y volúmenes (si no existen) ─────────────────────────
spark.sql(f"USE CATALOG {CATALOG}")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}")
spark.sql(f"USE SCHEMA {SCHEMA}")
spark.sql(f"CREATE VOLUME IF NOT EXISTS {DOCS_VOLUME}")
spark.sql(f"CREATE VOLUME IF NOT EXISTS {IMGS_VOLUME}")

DOCS_PATH = f"/Volumes/{CATALOG}/{SCHEMA}/{DOCS_VOLUME}"
IMGS_PATH = f"/Volumes/{CATALOG}/{SCHEMA}/{IMGS_VOLUME}"

print(f"Catálogo : {CATALOG}")
print(f"Esquema  : {SCHEMA}")
print(f"PDFs en  : {DOCS_PATH}")
print(f"Índice   : {VS_INDEX_NAME}")
