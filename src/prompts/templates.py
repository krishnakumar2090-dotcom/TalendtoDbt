DBT_PROMPT = """
You are an expert data engineer experienced in migrating Talend ETL jobs to dbt for Snowflake. Convert the following parsed Talend job (in json format) into fully compatible dbt models.:
Given the following parsed metadata from a Talend job in JSON format, convert **all `tMap` components** into dbt SQL models. Each model must reflect the logic and structure of the original transformation.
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
0. For each tMap component, generate a dbt-compatible Snowflake SQL model (.sql).
1. Generate dbt SQL models (.sql files) based on the Talend job logic.
2. Include a `dbt_project.yml` configuration file.
3. Provide detailed comments in the SQL files.
4. Handle All transformation components like tMap ,tFilterRow ,tMysqlInput ,tAggregateRow ,tDenormalize ,tNormalize ,tJoin ,tUniqRow ,tReplace ,tConvertType ,tSortRow ,tHashInput ,tHashOutput ,tPivotToColumnsDelimited ,tXMLMap ,tJavaRow etc.. by converting mappings to SQL transformations.Additional components like `tAggregateRow`, `tSortRow`, and others must be implemented similarly as SQL transformations.
5. Return SQL code blocks marked by ```sql\n...\n```.
6. Treat any source extraction component as a DBT `source`.
7. Translate any transformations or joins as SQL logic inside a DBT `model`.
8. If static CSVs are used, convert them into DBT `seeds`.
9. Replicate column mapping and filtering in `SELECT` statements.
10. Maintain table and column names as in the original Talend job.
11. Generate `schema.yml` with tests for:
   - primary key uniqueness
   - not null checks
12. Use meaningful model names and file structure (e.g., staging, intermediate, marts).
13. Add Jinja templating where appropriate (e.g., for `run_started_at`).
14. Ensure the SQL is compatible with [insert your target warehouse, e.g., BigQuery, Snowflake, Redshift]
15.Implement incremental logic where UPDATE/INSERT is used (e.g., tMysqlOutput with UPDATE, INSERT_IGNORE, etc.).

Return only that JSON.
"""
