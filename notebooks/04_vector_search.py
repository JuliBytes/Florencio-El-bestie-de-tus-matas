# Databricks notebook source
# MAGIC %md
# MAGIC # 04 · Vector Search — crear el índice de búsqueda
# MAGIC **Idea:** cada chunk de Oro se convierte en números (*embedding*) y se guarda en un índice. Cuando alguien pregunta,
# MAGIC la pregunta también se convierte en números y se buscan los chunks más parecidos. Equivale a `1.2 Creating Vector Search`.
# MAGIC
# MAGIC ⚠️ Es la etapa que más puede toparse con **límites de la cuenta free**. Pruébala temprano.

# COMMAND ----------

# MAGIC %pip install --quiet --upgrade databricks-vectorsearch

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

# MAGIC %run ./00_config

# COMMAND ----------

from databricks.vector_search.client import VectorSearchClient

vs_client = VectorSearchClient(disable_notice=True)

# Reutiliza el endpoint si ya existe (por ejemplo, el de clase); si no, lo crea
if vs_client.endpoint_exists(VS_ENDPOINT_NAME):
    vs_client.wait_for_endpoint(VS_ENDPOINT_NAME)
else:
    vs_client.create_endpoint_and_wait(VS_ENDPOINT_NAME, endpoint_type="STANDARD")

print(f"Endpoint listo: {VS_ENDPOINT_NAME}")

# COMMAND ----------

# La tabla fuente necesita Change Data Feed para sincronizarse con el índice
source_table_fullname = f"{CATALOG}.{SCHEMA}.{GOLD_TABLE}"
spark.sql(f"ALTER TABLE {source_table_fullname} SET TBLPROPERTIES (delta.enableChangeDataFeed = true)")

# COMMAND ----------

if not vs_client.index_exists(VS_ENDPOINT_NAME, VS_INDEX_NAME):
    vs_index = vs_client.create_delta_sync_index_and_wait(
        source_table_name=source_table_fullname,
        index_name=VS_INDEX_NAME,
        primary_key="id",
        embedding_source_column="chunk",
        embedding_model_endpoint_name=EMBEDDING_MODEL,
        endpoint_name=VS_ENDPOINT_NAME,
        pipeline_type="TRIGGERED",
    )
else:
    vs_index = vs_client.get_index(VS_ENDPOINT_NAME, VS_INDEX_NAME)
    vs_index.wait_until_ready(wait_for_updates=True)

print(f"Índice listo: {VS_INDEX_NAME}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Probando la búsqueda
# MAGIC Antes de crear el agente, comprobamos que el índice **recupera los chunks correctos**.
# MAGIC Si la búsqueda trae basura, el agente responderá mal aunque el prompt sea perfecto.

# COMMAND ----------

def buscar(pregunta, k=4, tipo=None):
    kwargs = dict(query_text=pregunta, columns=["source_name", "chunk"], num_results=k)
    if tipo:
        kwargs["query_type"] = tipo
    res = vs_index.similarity_search(**kwargs)
    filas = res.get("result", {}).get("data_array", [])
    for i, (fuente, chunk, *_resto) in enumerate(filas, 1):
        print(f"--- Resultado {i} · {fuente}")
        print(chunk[:400].replace("\n", " "))
        print()

# Búsqueda semántica (por significado)
buscar("¿Cómo hago compost con residuos de cocina?")

# COMMAND ----------

# Búsqueda híbrida (significado + palabras exactas): útil con nombres de plagas o plantas
buscar("pulgón en hojas de hortalizas", tipo="hybrid")

# COMMAND ----------

# TODO: agrega aquí 3 o 4 preguntas más de tu tema y revisa si los chunks recuperados tienen sentido
buscar("¿Qué necesita una huerta en un balcón?")

# COMMAND ----------

# MAGIC %md
# MAGIC ### ✅ Check de Vector Search
# MAGIC - [ ] El índice quedó ONLINE.
# MAGIC - [ ] Los chunks recuperados responden a la pregunta (¡revísalos a ojo!).
# MAGIC - [ ] Probé búsqueda semántica e híbrida y anoté cuál funcionó mejor.
# MAGIC
# MAGIC **Bitácora:** ¿el modelo de embeddings funciona bien en español? ¿qué probé?
