import os
import json
import requests
import logging

from .utils.logger          import get_logger
from .parsers.talend_parser import parse_talend_xml
from .exporters.dbt_exporter import write_dbt_project
from .prompts.templates     import DBT_PROMPT

# configure root logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
log = get_logger(__name__)

class Agent:
    def __init__(self, endpoint: str, api_key: str):
        self.endpoint = endpoint.rstrip("/")
        self.api_key  = api_key

        if not self.api_key:
            log.error("EYQ_INCUBATOR_KEY missing in environment")
            raise RuntimeError("Set EYQ_INCUBATOR_KEY in your .env")

        log.info(f"Using endpoint: {self.endpoint}")

    def process(self, xml_path: str, output_dir: str):
        # 1) Parse the Talend XML
        log.info(f"Parsing Talend XML: {xml_path}")
        parsed = parse_talend_xml(xml_path)

        # 2) Iterate each job
        for job in parsed.get("jobs", []):
            job_name = job.get("name", "job")
            job_folder = os.path.join(output_dir, job_name)
            os.makedirs(job_folder, exist_ok=True)

            # Save parsed.json for reference
            parsed_file = os.path.join(job_folder, 'parsed.json')
            with open(parsed_file, 'w', encoding='utf-8') as pf:
                json.dump(job, pf, indent=2)
            log.info(f"Saved parsed JSON for job '{job_name}' to {parsed_file}")

            system_msg = {"role": "system", "content": "You are a data engineering assistant."}
            components = job.get("components", [])

            # Split components into two roughly equal chunks
            mid = (len(components) + 1) // 2
            component_chunks = [components[:mid], components[mid:]]

            combined_files = {}
            # 3) Process each chunk separately
            for idx, chunk in enumerate(component_chunks, start=1):
                if not chunk:
                    continue
                log.info(f"Calling LLM for job '{job_name}', chunk {idx}/{len(component_chunks)} ({len(chunk)} components)")

                chunk_json = json.dumps(chunk, indent=2)
                prompt = DBT_PROMPT.format(parsed=chunk_json)
                user_msg = {"role": "user", "content": prompt}
                body = {"messages": [system_msg, user_msg]}

                try:
                    resp = requests.post(
                        self.endpoint,
                        json=body,
                        headers={"api-key": self.api_key, "Content-Type": "application/json"},
                        params={"api-version": os.getenv("EYQ_API_VERSION", "2023-05-15")},
                        timeout=(10, 3600)
                    )
                    resp.raise_for_status()
                except Exception as e:
                    log.error(f"LLM call failed for job '{job_name}', chunk {idx}: {e}")
                    continue

                # Extract content
                content = resp.json()["choices"][0]["message"]["content"]
                log.debug(f"LLM returned for job '{job_name}', chunk {idx}: {content}")

                # 4) Parse and merge chunk outputs
                files_map = self._parse_llm_output(content)
                combined_files.update(files_map)

            # 5) Write out full DBT project for this job
            if combined_files:
                write_dbt_project(combined_files, job_folder)
                log.info(f"✅ Wrote {len(combined_files)} files to {job_folder}")
            else:
                log.warning(f"No files generated for job '{job_name}'")

    def _parse_llm_output(self, llm_output: str) -> dict:
        text = llm_output.strip()
        # remove markdown fences if present
        if text.startswith("```"):
            parts = text.split("```", 2)
            if len(parts) >= 3:
                inner = parts[1]
                if "\n" in inner and inner.split("\n", 1)[0].isalpha():
                    inner = inner.split("\n", 1)[1]
                text = inner.rsplit("```", 1)[0]

        try:
            files_map = json.loads(text)
        except json.JSONDecodeError:
            log.error("Failed to parse chunk as JSON:")
            log.error(text)
            return {}

        # normalize filenames and content
        normalized = {}
        for rel, content in files_map.items():
            name, ext = os.path.splitext(rel)
            if not ext:
                rel = f"{rel}.json"
            if not isinstance(content, str):
                content = json.dumps(content, indent=2)
            normalized[rel] = content
        return normalized
