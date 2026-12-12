# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 03_Oro
# MAGIC El texto limpio se parte en pedazos (chunks) con un **id**. Esta tabla es la que se indexa para la búsqueda.
# MAGIC
# MAGIC No hay un tamaño del chunk y overlap determinados. Sí son chunks muy pequeños pierden contexto y si son muy grandes diluyen la respuesta.

# COMMAND ----------

# MAGIC %pip install --quiet --upgrade langchain_text_splitters

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

# MAGIC %run ./00_config

# COMMAND ----------

# Parámetros chunks experimentales
CHUNK_SIZE = 1500      # Caracteres por chunk
CHUNK_OVERLAP = 150    # Caracteres repetidos entre chunks vecinos

# COMMAND ----------

from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=["\n== page ==\n", "== page ==", "\n\n", "\n", " ", ""],
)

def chunk_text(text):
    chunks = []
    if isinstance(text, str) and text.strip():
        for c in splitter.split_text(text):
            if c and c.strip():
                chunks.append(c)
    return chunks

# Prueba rápida con un texto corto
prueba = "## Compostaje\nEl compostaje es un proceso biológico... \n== page ==\n## Riego\nEl riego debe ser regular..."
print(chunk_text(prueba))

# COMMAND ----------

from typing import Iterator
import pandas as pd
from pyspark.sql.functions import pandas_udf, explode, monotonically_increasing_id, regexp_extract

@pandas_udf("array<string>")
def get_chunks(batch_iter: Iterator[pd.Series]) -> Iterator[pd.Series]:
    for s in batch_iter:
        yield s.apply(chunk_text)

silver_df = spark.read.table(SILVER_TABLE)

df_chunks = (
    silver_df
    .withColumn("chunk", explode(get_chunks("plain_text")))
    .select("path", "chunk")
    .withColumn("source_name", regexp_extract("path", r"([^/]+)$", 1))   # Nombre del archivo, útil para citar
    .withColumn("id", monotonically_increasing_id())
)

df_chunks.write.mode("overwrite").saveAsTable(GOLD_TABLE)
print(f"Tabla {GOLD_TABLE} escrita")

# COMMAND ----------

# Cuántos chunks salieron por documento y de qué tamaño promedio
gold_df = spark.read.table(GOLD_TABLE)
display(
    gold_df.selectExpr("source_name", "length(chunk) AS len")
    .groupBy("source_name")
    .agg({"len": "avg", "source_name": "count"})
)

# COMMAND ----------

display(gold_df.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC ### ✅ Check de Oro
# MAGIC - [ ] Todos los documentos tienen chunks.
# MAGIC - [ ] Los chunks se leen completos y con sentido (no cortan una tabla o una frase a la mitad todo el tiempo).
# MAGIC
# MAGIC **Bitácora:** ¿qué `CHUNK_SIZE` y `CHUNK_OVERLAP` probé? ¿qué pasó con cada uno?