# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 02_Plata
# MAGIC De cada PDF se extrae el texto con **ai_parse_document** y luego un modelo lo convierte en markdown, respetando títulos, tablas y páginas.
# MAGIC
# MAGIC Los PDFs muy largos o pesados pueden fallar o tardar mucho por eso empezamos con **PRUEBA_UN_DOC = True** para probar primero con un documento corto, sí el fragmento que da es correcta (Lee bien tildes, ñ, títulos...) podemos continuar con el resto de la documentación.
# MAGIC
# MAGIC Cambia a **PRUEBA_UN_DOC = False** para hacer la prueba en los PDFs pesados.
# MAGIC

# COMMAND ----------

# MAGIC %run ./00_config

# COMMAND ----------

# Cambia a False cuando la prueba con un documento haya salido bien
PRUEBA_UN_DOC = False

# COMMAND ----------

from pyspark.sql.functions import expr

bronze_df = spark.read.table(BRONZE_TABLE)

# Dejamos fuera solo los documentos más pesados (01, 03 y 05) por ahora
EXCLUIR = ["01_", "03_", "05_"]
for prefijo in EXCLUIR:
    bronze_df = bronze_df.filter(~bronze_df.path.contains(f"/{prefijo}"))

parsed_df = (
    bronze_df
    .withColumn(
        "parsed_content",
        expr(f"""ai_parse_document(content, map("version", "2.0", "imageOutputPath", "{IMGS_PATH}"))""")
    )
    .select("path", "parsed_content")
)

PARSED_TABLE = "silver_docs_parsed_raw"
parsed_df.write.mode("overwrite").saveAsTable(PARSED_TABLE)
print(f"Tabla {PARSED_TABLE} escrita")

# COMMAND ----------

import json

def extraer_texto(json_str):
    d = json.loads(json_str)
    partes = []
    pagina_anterior = None
    modo = "elements"
    elementos = (d.get("document") or {}).get("elements")

    if isinstance(elementos, list):
        for e in elementos:
            contenido = e.get("content")
            if not isinstance(contenido, str) or not contenido.strip():
                continue
            if e.get("type") in ("page_header", "page_footer"):
                continue
            pagina = None
            try:
                pagina = e["bbox"][0]["page_id"]
            except Exception:
                pass
            if pagina is not None and pagina != pagina_anterior:
                partes.append("== page ==")
                pagina_anterior = pagina
            if e.get("type") == "section_header":
                contenido = "## " + contenido
            partes.append(contenido)
    texto = "\n\n".join(partes)

    # Si salió muy poco, la estructura es distinta a la esperada: modo alternativo
    if len(texto) < 200:
        modo = "alternativo"
        partes = []
        def recorrer(x):
            if isinstance(x, dict):
                if isinstance(x.get("content"), str) and x["content"].strip():
                    partes.append(x["content"])
                for v in x.values():
                    recorrer(v)
            elif isinstance(x, list):
                for v in x:
                    recorrer(v)
        recorrer(d)
        texto = "\n\n".join(partes)

    return texto, modo

filas = (
    spark.read.table(PARSED_TABLE)
    .selectExpr("path", "CAST(parsed_content AS STRING) AS parsed_json")
    .collect()
)

resultado = []
for f in filas:
    texto, modo = extraer_texto(f.parsed_json)
    nombre = f.path.split("/")[-1]
    print(f"{nombre:<45} {len(texto):>9,} caracteres  (modo: {modo})")
    resultado.append((f.path, texto))

silver_df = spark.createDataFrame(resultado, "path string, plain_text string")
silver_df.write.mode("overwrite").saveAsTable(SILVER_TABLE)
print(f"\nTabla {SILVER_TABLE} escrita con {len(resultado)} documentos")

# COMMAND ----------

# Revisión de calidad
silver_df = spark.read.table(SILVER_TABLE)
display(silver_df.selectExpr("path", "length(plain_text) AS caracteres_texto"))

# COMMAND ----------

# Lee un fragmento de texto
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