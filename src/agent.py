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

CHUNK_SIZE_THRESHOLD = 10
DEFAULT_JOB_NAME = "job"


class Agent:
    def __init__(self, endpoint: str, api_key: str, api_version: str,chunk_size: int = 10):
        self.endpoint = endpoint.rstrip("/")
        self.api_key  = api_key
        self.api_version = api_version
        self.chunk_size = chunk_size
        if not self.api_key:
            log.error("EYQ_INCUBATOR_KEY missing in environment")
            raise RuntimeError("Set EYQ_INCUBATOR_KEY in your .env")

        log.info(f"Using endpoint: {self.endpoint}")
    
    def chunk_equal_parts(self, data, chunk_size):
        """Split data into chunks of a fixed size."""
        chunks = [data[i:i + chunk_size] for i in range(0, len(data), chunk_size)]
        return chunks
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

            system_msg = {"role": "system", "content": "You are a DBT data engineering assistant."}
            components = job.get("components", [])

            # Decide chunking strategy: if fewer than 30 components, process together
            print("Len of Components:", len(components))
            if len(components) < CHUNK_SIZE_THRESHOLD:
                component_chunks = [components]
            else:
                mid = (len(components) + 1) // 2
                component_chunks = [components[:mid], components[mid:]]
            component_chunks=self.chunk_equal_parts(components, self.chunk_size)
            combined_files = {}
            # 3) Process each chunk separately
            for idx, chunk in enumerate(component_chunks, start=1):
                if not chunk:
                    continue
                log.info(
                    f"Calling LLM for job '{job_name}', chunk {idx}/{len(component_chunks)} ({len(chunk)} components)"
                )

                chunk_json = json.dumps(chunk, indent=2)
                prompt = DBT_PROMPT.format(parsed=chunk_json)
                user_msg = {"role": "user", "content": prompt}
                body = {"messages": [system_msg, user_msg], "temperature": 0.7}

                try:
                    resp = requests.post(
                        self.endpoint,
                        json=body,
                        headers={"api-key": self.api_key, "Content-Type": "application/json"},
                        params={"api-version": self.api_version},
                        timeout=(10, 3600)
                    )
                    resp.raise_for_status()
                except Exception as e:
                    log.error(
                        f"LLM call failed for job '{job_name}', chunk {idx}: {e}"
                    )
                    continue

                # Extract content
                content = resp.json()["choices"][0]["message"]["content"]
                log.debug(
                    f"LLM returned for job '{job_name}', chunk {idx}: {content}"
                )

                # Save raw LLM output
                llm_raw_file = os.path.join(job_folder, f"llm_chunk_{idx}.json")
                self._save_llm_response(content, llm_raw_file)

                # 4) Parse and merge chunk outputs
                files_map = self._parse_llm_output(content)
                combined_files.update(files_map)

            # 5) Write out full DBT project for this job
            if combined_files:
                write_dbt_project(combined_files, job_folder)
                log.info(f"Wrote {len(combined_files)} files to {job_folder}")
            else:
                log.warning(f"No files generated for job '{job_name}'")

    def _parse_llm_output(self, llm_output: str) -> dict:
        text = llm_output.strip()
        # remove markdown fences if present
        if text.startswith("```"):
            parts = text.split("```")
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

    def _save_llm_response(self, content: str, output_path: str):
        """Save LLM response content to a JSON file."""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump({"llm_response": content}, f, indent=2)
            log.info(f"Saved LLM response to {output_path}")
        except Exception as e:
            log.error(f"Failed to write LLM response to {output_path}: {e}")

