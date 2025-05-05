DBT_PROMPT = """
You are a DBT data engineering assistant. I will give you a parsed Talend job JSON:

{parsed}

**Produce a single JSON object** where:
- Keys are relative file paths (e.g. "models/staging/stg_myjob.sql").
- Values are the full file contents as strings.
- Include models/staging/, models/marts/, and any schema.yml files necessary.
- **Do not** wrap in markdown or include any extra text.

** Instructions below **
Your job is to:
- Understand the data flow and transformation logic.
- Translate it into a clean, standard dbt model SQL.
- Include Jinja templating (`{{ }}`) if needed for parameters.
- Follow best practices: CTEs, readable SQL, aliases, comments.

Return only that JSON.
"""
