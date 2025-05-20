def parse_talend_xml1(xml_file_path):
    tree = ET.parse(xml_file_path)
    root = tree.getroot()

    metadata = {
        "job": {
            "name": root.attrib.get("label"),
            "version": root.attrib.get("version")
        },
        "components": [],
        "connections": []
    }

    for node in root.findall(".//node"):
        component = {
            "component_name": node.attrib.get("componentName"),
            "unique_name": node.attrib.get("componentName") + "_" + node.attrib.get("componentVersion", "1.0"),
            "parameters": {param.attrib['name']: param.attrib.get('value') for param in node.findall("elementParameter")},
            "metadata": []
        }

        for md in node.findall(".//metadata"):
            schema = {
                "name": md.attrib.get("name"),
                "columns": []
            }
            for col in md.findall(".//column"):
                schema["columns"].append({
                    "name": col.attrib.get("name"),
                    "type": col.attrib.get("type")
                })
            component["metadata"].append(schema)

        metadata["components"].append(component)

    for conn in root.findall(".//connection"):
        metadata["connections"].append({
            "source": conn.attrib.get("source"),
            "target": conn.attrib.get("target"),
            "label": conn.attrib.get("label"),
            "type": conn.attrib.get("connectorName")
        })
    save_metadata_yml(metadata)
    return {"jobs": [metadata]}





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
def chunk_equal_parts1(self,data, num_chunks):
        avg = len(data) // num_chunks
        remainder = len(data) % num_chunks
        chunks = []
        start = 0
        for i in range(num_chunks):
            end = start + avg + (1 if i < remainder else 0)
            chunks.append(data[start:end])
            start = end
        return chunks