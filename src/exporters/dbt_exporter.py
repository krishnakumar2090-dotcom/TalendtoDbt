import os

def write_dbt_project(files_map: dict, output_dir: str):
    """
    Write each relative file path → content under output_dir.
    """
    for rel, content in files_map.items():
        full = os.path.join(output_dir, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)
