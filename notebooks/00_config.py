# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 00_Configuración
# MAGIC Aquí se definen los nombres de catálogo, esquema, volúmenes, tablas, índice y modelos.
# MAGIC Si algo requiere un cambio se debe hacer aquí.
# MAGIC
# MAGIC Después de ejecutarlo, sube la documentación (PDFs) al volumen **docs**                                                         
# MAGIC (Catalog → nombre_esquema → Volumes → docs → Upload to this volume).

# COMMAND ----------

# _____________________ Florencio Chatbot _____________________
CATALOG = spark.sql("SELECT current_catalog()").collect()[0][0]
SCHEMA = "florencio_bot"

DOCS_VOLUME = "docs"   # Aquí van la documentación
IMGS_VOLUME = "imgs"   # Aquí deja imágenes el parser de documentos

# Tablas
BRONZE_TABLE = "bronze_docs_raw"
SILVER_TABLE = "silver_docs_parsed"
GOLD_TABLE = "gold_docs_chunked"

# Vector Search
# TODO
VS_ENDPOINT_NAME = "vs_endpoint"
VS_INDEX_NAME = f"{CATALOG}.{SCHEMA}.florencio_vs_index"

# Modelos
EMBEDDING_MODEL = "databricks-gte-large-en"
PARSER_LLM = "databricks-gpt-oss-20b"      # Convierte el PDF parseado en texto limpio (Plata)
AGENT_LLM = "databricks-gpt-oss-120b"      # El cerebro del agente

# Agente registrado en Unity Catalog
UC_MODEL_NAME = f"{CATALOG}.{SCHEMA}.florencio_agent"

# ____ Crear esquema y volúmenes _____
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