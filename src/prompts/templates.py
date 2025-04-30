DBT_PROMPT = """
You are a data engineering assistant. I will give you a parsed Talend job JSON:

{parsed}

**Produce a single JSON object** where:
- Keys are relative file paths (e.g. "models/staging/stg_myjob.sql").
- Values are the full file contents as strings.
- Include dbt_project.yml, packages.yml, models/staging/, models/marts/, 
  and any schema.yml files necessary.
- **Do not** wrap in markdown or include any extra text.

Return only that JSON.
"""
