DBT_PROMPT = """
You are a data engineering assistant specialized in translating Talend ETL jobs into dbt models.

I will give you a parsed Talend job as JSON. Your job is to understand the ETL logic and convert it into SQL-based dbt models and related files.

---

Example Input (parsed Talend job JSON):
{{
  "name": "example_job",
  "components": [
    {{"type": "tInput", "table": "raw_orders", "schema": ["order_id", "amount", "created_at"]}},
    {{"type": "tMap", "mappings": [
      {{"input": "amount", "output": "order_total"}},
      {{"input": "created_at", "output": "order_date"}}
    ]}},
    {{"type": "tOutput", "table": "stg_orders"}}
  ]
}}

Expected Output (JSON):
{{
  "models/staging/stg_orders.sql": "-- Model: stg_orders\\nWITH source_data AS (\\n  SELECT\\n    order_id,\\n    amount AS order_total,\\n    created_at AS order_date\\n  FROM {{% raw %}}{{{{ source('raw', 'raw_orders') }}}}{{% endraw %}}\\n)\\nSELECT * FROM source_data;",
  
  "models/staging/schema.yml": "version: 2\\nmodels:\\n  - name: stg_orders\\n    description: Staging model for orders.\\n    columns:\\n      - name: order_id\\n        tests: [not_null, unique]\\n      - name: order_total\\n      - name: order_date"
}}

---

Now, process the following Talend job and return a **single JSON object** with:
- Keys: file paths like `"models/staging/stg_<job>.sql"`, `"models/marts/fct_<job>.sql"`, or `schema.yml`.
- Values: file contents as **strings**, suitable for direct use in a dbt project.

Use readable, idiomatic dbt SQL with:
- CTEs, aliases, clear formatting.
- Jinja templating (e.g. `{{{{ source(...) }}}}`)
- YAML structure for model metadata.

Do **not** wrap the response in markdown (no triple backticks), and **do not** include any explanation.

---

Parsed Talend job JSON:
{parsed}
"""
