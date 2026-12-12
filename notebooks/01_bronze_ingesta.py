# Databricks notebook source
# MAGIC %md
# MAGIC # 01_Bronce
# MAGIC Bronce guarda la documentación (PDFs) sin transformar.
# MAGIC
# MAGIC Antes de correr, los PDFs deben estar subidos en el volumen **docs** (ver **00_confi**g).

# COMMAND ----------

# MAGIC
# MAGIC %run ./00_config

# COMMAND ----------

# Verificamos qué hay en el volumen
archivos = dbutils.fs.ls(DOCS_PATH)
for f in archivos:
    print(f"{f.name:<90} {f.size/1_000_000:8.2f} MB")
print(f"\nTotal de archivos: {len(archivos)}")

# COMMAND ----------

from pyspark.sql.functions import current_timestamp

docs_raw_df = (
    spark.read.format("binaryfile")
    .option("pathGlobFilter", "*.pdf")          #solo PDFs
    .load(DOCS_PATH)
    .withColumn("ingestion_time", current_timestamp())
)

display(docs_raw_df.orderBy("length"))

# COMMAND ----------

docs_raw_df.write.mode("overwrite").saveAsTable(BRONZE_TABLE)
print(f"Tabla {BRONZE_TABLE} lista con {spark.read.table(BRONZE_TABLE).count()} documentos")

# COMMAND ----------

# MAGIC %md
# MAGIC ### ✅ Check de Bronce
# MAGIC - [ ] Aparecen todos mis PDFs (revisa contra `fuentes/LISTA_DE_FUENTES.md`).
# MAGIC - [ ] Ningún archivo pesa 0 MB.
# MAGIC
# MAGIC **Bitácora:** ¿qué documentos pude descargar y cuáles no? ¿por qué?