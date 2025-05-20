# src/parsers/talend_parser.py
import yaml
import json
import os
import xml.etree.ElementTree as ET

def parse_talend_xml(xml_path: str) -> dict:
    tree = ET.parse(xml_path)
    root = tree.getroot()

    # 1) Global job parameters
    global_params = {
        p.get("name"): p.get("value")
        for p in root.findall("./parameters/elementParameter")
    }
    # 2) Routines
    routines = [
        r.get("name")
        for r in root.findall("./parameters/routinesParameter")
    ]

    # 3) Build the single Talend job dict
    job = {
        "name": root.get("jobName") or root.get("name") or "talend_job",
        "globalParameters": global_params,
        "routines": routines,
        "components": [],
        "connections": [],
        "subjobs": []
    }

    # 4) Subjobs (logical grouping in Talend)
    for sub in root.findall(".//subjob"):
        sj_params = {
            p.get("name"): p.get("value")
            for p in sub.findall("./elementParameter")
        }
        job["subjobs"].append({"parameters": sj_params})

    # 5) Nodes → components
    for node in root.findall(".//node"):
        comp = {
            "cid": node.get("cid") or node.get("UNIQUE_NAME") or "",
            "componentName": node.get("componentName"),
            "componentVersion": node.get("componentVersion"),
            "position": {
                "x": node.get("posX"),
                "y": node.get("posY")
            },
            "parameters": {},
            "metadata": [],
            "nodeData": {}
        }
        # a) elementParameter (flat)
        for p in node.findall("./elementParameter"):
            name, value, field = p.get("name"), p.get("value"), p.get("field")
            comp["parameters"][name] = {"field": field, "value": value}

        # b) metadata connectors
        for md in node.findall("./metadata"):
            md_dict = {
                "connector": md.get("connector"),
                "name": md.get("name"),
                "columns": []
            }
            for col in md.findall("./column"):
                md_dict["columns"].append({
                    "name":     col.get("name"),
                    "type":     col.get("type"),
                    "length":   col.get("length"),
                    "nullable": col.get("nullable")
                })
            comp["metadata"].append(md_dict)

        # c) nodeData for tMap (vars, inputTables, outputTables)
        nd = node.find("./nodeData")
        if nd is not None:
            vars = [
                {"name": e.get("name"), "expression": e.get("expression")}
                for e in nd.findall(".//varTables/mapperTableEntries")
            ]
            outputs = [
                {"name": e.get("name"), "expression": e.get("expression")}
                for e in nd.findall(".//outputTables/mapperTableEntries")
            ]
            inputs = [
                {"name": e.get("name"), "expression": e.get("expression")}
                for e in nd.findall(".//inputTables/mapperTableEntries")
            ]
            comp["nodeData"] = {"vars": vars, "outputs": outputs, "inputs": inputs}

        job["components"].append(comp)

    # 6) Connections
    for conn in root.findall(".//connection"):
        job["connections"].append({
            "source":        conn.get("source"),
            "target":        conn.get("target"),
            "connectorName": conn.get("connectorName") or conn.get("label"),
            "label":         conn.get("label")
        })
    save_metadata_yml(job)
    return {"jobs": [job]}

def save_metadata_yml(metadata, output_path="talend_metadata.json"):
    with open(output_path, "w") as f:
        json.dump(metadata, f, sort_keys=False)
    with open("talend_metadata.yml", "w") as f:
        yaml.dump(metadata, f, sort_keys=False)
    print(f"✅ Metadata saved to {output_path}")