# Databricks notebook source
# MAGIC %md
# MAGIC # 05 · Agente — probar, registrar y desplegar
# MAGIC Equivale a `2.4 driver (dphone_agent)`. El código del agente vive en `agent.py` (misma carpeta).
# MAGIC
# MAGIC **Antes de correr, abre `agent.py` y revisa:** `CATALOG`, `SCHEMA`, `VS_INDEX_NAME` y el `SYSTEM_PROMPT`
# MAGIC (la personalidad del chat: aquí es donde se vuelve *tuyo*).
# MAGIC
# MAGIC Pasos: probar → (evaluar en el notebook 06) → registrar en Unity Catalog → desplegar.
# MAGIC Despliega **cerca de la demo**: el endpoint se apaga tras un tiempo sin uso (el profe mencionó ~24 h) y la primera llamada tarda más.

# COMMAND ----------

# MAGIC %pip install -U -qqqq backoff databricks-openai uv databricks-agents mlflow-skinny[databricks] unitycatalog-ai

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

# MAGIC %run ./00_config

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1. Probar el agente (aún sin desplegar)

# COMMAND ----------

from agent import AGENT, CATALOG as AGENT_CATALOG, SCHEMA as AGENT_SCHEMA

# Si esto falla, agent.py y 00_config.py no coinciden
assert AGENT_CATALOG == CATALOG and AGENT_SCHEMA == SCHEMA, "Revisa CATALOG y SCHEMA en agent.py"

AGENT.predict({
    "input": [{"role": "user", "content": "¿Cómo empiezo una huerta en un balcón pequeño?"}],
    "custom_inputs": {"session_id": "test-session-123"},
})

# COMMAND ----------

# Con streaming, para ver el paso a paso (razonamiento → búsqueda → respuesta)
for chunk in AGENT.predict_stream({
    "input": [{"role": "user", "content": "¿Cómo hago compost en casa?"}],
    "custom_inputs": {"session_id": "test-session-123"},
}):
    print(chunk.model_dump(exclude_none=True))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 2. Registrar el agente como modelo de MLflow

# COMMAND ----------

import mlflow
from agent import LLM_ENDPOINT_NAME, VECTOR_SEARCH_TOOLS, uc_toolkit
from mlflow.models.resources import DatabricksFunction, DatabricksServingEndpoint
from pkg_resources import get_distribution

# Recursos que el agente necesita (para que el despliegue le dé permisos)
resources = [DatabricksServingEndpoint(endpoint_name=LLM_ENDPOINT_NAME)]
for tool in VECTOR_SEARCH_TOOLS:
    resources.extend(tool.resources)
if uc_toolkit is not None:
    for tool in uc_toolkit.tools:
        udf_name = tool.get("function", {}).get("name", "").replace("__", ".")
        resources.append(DatabricksFunction(function_name=udf_name))

input_example = {
    "input": [{"role": "user", "content": "¿Cómo empiezo una huerta en casa?"}],
    "custom_inputs": {"session_id": "test-session"},
}

with mlflow.start_run():
    logged_agent_info = mlflow.pyfunc.log_model(
        name="agent",
        python_model="agent.py",
        input_example=input_example,
        pip_requirements=[
            "databricks-openai",
            "backoff",
            f"databricks-connect=={get_distribution('databricks-connect').version}",
        ],
        resources=resources,
    )

# COMMAND ----------

# Validación previa al despliegue
mlflow.models.predict(
    model_uri=f"runs:/{logged_agent_info.run_id}/agent",
    input_data={"input": [{"role": "user", "content": "Hola"}], "custom_inputs": {"session_id": "validation-session"}},
    env_manager="uv",
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3. Registrar en Unity Catalog

# COMMAND ----------

mlflow.set_registry_uri("databricks-uc")

uc_registered_model_info = mlflow.register_model(
    model_uri=logged_agent_info.model_uri,
    name=UC_MODEL_NAME,
)
print(f"Modelo registrado: {UC_MODEL_NAME} · versión {uc_registered_model_info.version}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4. Desplegar (⚠️ hazlo cuando ya hayas evaluado en el notebook 06)
# MAGIC `scale_to_zero=True` ahorra recursos, pero la primera consulta tarda más mientras "se enciende".

# COMMAND ----------

from databricks import agents

agents.deploy(
    UC_MODEL_NAME,
    uc_registered_model_info.version,
    scale_to_zero=True,
    tags={"endpointSource": "playground"},   # así también aparece en el AI Playground
)

# COMMAND ----------

# MAGIC %md
# MAGIC ### ✅ Check del agente
# MAGIC - [ ] El agente responde y **llama a la búsqueda** (míralo en el streaming o en el trace de MLflow).
# MAGIC - [ ] Cita las fuentes y admite cuando no sabe.
# MAGIC - [ ] Registrado en Unity Catalog y desplegado.
# MAGIC - [ ] Copié la **URL del endpoint** para entregársela al profe (Serving → tu endpoint).
# MAGIC
# MAGIC **Bitácora:** ¿qué cambié del `SYSTEM_PROMPT` y por qué? ¿qué pasó antes y después del cambio?
