# Databricks notebook source
# MAGIC %md
# MAGIC # 02 · Plata — extraer y limpiar el texto
# MAGIC **Idea:** de cada PDF sacamos el texto con `ai_parse_document` y luego un modelo lo convierte en *markdown* limpio
# MAGIC (respetando títulos, tablas y páginas). Es el equivalente a `1.1B Data Prep (Silver)`.
# MAGIC
# MAGIC ⚠️ **Ojo con los documentos muy largos:** el código del curso manda **el documento completo** al modelo en una sola llamada.
# MAGIC Con PDFs de cientos de páginas puede fallar o tardar mucho. Por eso empezamos con `PRUEBA_UN_DOC = True`:
# MAGIC prueba primero con **un solo documento corto** y recién ahí corre todos.

# COMMAND ----------

# MAGIC %run ./00_config

# COMMAND ----------

# Cambia a False cuando la prueba con un documento haya salido bien
PRUEBA_UN_DOC = True

# COMMAND ----------

from pyspark.sql.functions import expr

bronze_df = spark.read.table(BRONZE_TABLE)
if PRUEBA_UN_DOC:
    # El más pequeño, para probar rápido
    bronze_df = bronze_df.orderBy("length").limit(1)

# Instrucción para el modelo (sin comillas simples: va dentro de un string SQL)
prompt_prefix = '''
You are a helpful assistant. Given a JSON object representing a parsed document (with pages, elements, and metadata), convert the content into clean, readable markdown. Keep the original language of the document and do not translate it. Use "== page ==" to separate each page without adding page number. Preserve important structure such as pages, headers, tables, and captions. Do not include any JSON or code blocks in the output, just the clean markdown text.

JSON:

'''

parsed_df = (
    bronze_df
    .withColumn(
        "parsed_content",
        expr(f"""ai_parse_document(content, map("version", "2.0", "imageOutputPath", "{IMGS_PATH}"))""")
    )
    .withColumn(
        "plain_text",
        expr(f"""ai_query('{PARSER_LLM}',
                          CONCAT('{prompt_prefix}', CAST(parsed_content AS STRING)),
                          responseFormat => '{{"type":"text"}}')""")
    )
    .select("path", "parsed_content", "plain_text")
)

# Escribimos directo (así el cálculo, que es costoso, se hace una sola vez)
parsed_df.write.mode("overwrite").saveAsTable(SILVER_TABLE)
print(f"Tabla {SILVER_TABLE} escrita")

# COMMAND ----------

# Revisión de calidad: ¿salió texto? ¿cuánto?
silver_df = spark.read.table(SILVER_TABLE)
display(
    silver_df.selectExpr(
        "path",
        "length(plain_text) AS caracteres_texto",
        "length(CAST(parsed_content AS STRING)) AS caracteres_json",
    )
)

# COMMAND ----------

# Lee a ojo un fragmento: ¿se ven bien los títulos, las tablas y el español (tildes, ñ)?
muestra = silver_df.select("plain_text").limit(1).collect()[0]["plain_text"]
print(muestra[:3000] if muestra else "⚠️ plain_text vino vacío")

# COMMAND ----------

# MAGIC %md
# MAGIC ### ✅ Check de Plata
# MAGIC - [ ] La prueba con un documento funcionó → cambia `PRUEBA_UN_DOC = False` y vuelve a correr todo.
# MAGIC - [ ] Ningún documento tiene `plain_text` vacío o de muy pocos caracteres.
# MAGIC - [ ] El texto se lee bien (tildes, tablas, títulos).
# MAGIC
# MAGIC **Si un documento largo falla:** anótalo en la bitácora (¡es un buen obstáculo bien contado!) y prueba otra solución:
# MAGIC partirlo en PDFs más cortos antes de subirlo, o reemplazarlo por un documento más corto.
