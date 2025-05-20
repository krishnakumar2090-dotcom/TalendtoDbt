# Talend-to-dbt Agent (Custom Endpoint)

This CLI:
1. Parses a Talend XML under `input/`  
2. Calls your custom LLM endpoint (`EYQ_INCUBATOR_ENDPOINT`)  
3. Emits a versioned `output/dbt_project`, `output/dbt_project1`, …  

---

## Setup

```bash
git clone <this-repo>
cd talend-to-dbt-agent

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Running with Stramlite Application
 python -m streamlit run src\streamlite_app.py
# Running with CLI command
 python -m src.main --input-xml '.\input\testing.item' --base-output output\dbt_project
# edit .env → set EYQ_INCUBATOR_ENDPOINT
main.py :
- Load environment variables from .env (so we don’t hardcode secrets).
- Check that EYQ_INCUBATOR_ENDPOINT and EYQ_INCUBATOR_KEY exist; if not, show an error and quit.
- Find or create a fresh output folder (output/dbt_project, output/dbt_project1, etc.) so we never overwrite previous runs.
- Call our Agent with the XML path and output location.

logger.py :
- Creates a logger that prints INFO+ messages to your terminal.
- Also writes the same messages into logs/agent.log.
- Turns off “propagation” so we don’t see duplicate lines.

talend_parser.py :
Parse global job parameters into { name: value }.

List any routines the job uses.
- Gather all “subjobs”—Talend’s way of grouping logic—and their parameters.
- For each node (component like tFileInputDelimited or tMap):
    - Record its ID, type, version, screen position.
    - Capture every <elementParameter> (all component settings).
    - Read any <metadata> blocks (column names/types).
    - If it’s a tMap, collect the mapping expressions for inputs, outputs, and variables.
- For each <connection>, note the source, target, and link type (e.g. FLOW).
- Wrap everything in {"jobs": [ ... ]} so we could handle multiple jobs someday.

templates.py :
A single, multi-line string that says, in plain English this is the prompt.

agent.py :
- Takes the full LLM endpoint URL and your API key.
- Verifies the key is present, or else it stops immediately.
process(xml_path, output_dir)
- Parsing: Calls our Talend parser; gets back structured JSON.
- For each job (we usually have one):
   - Make a folder named after the job under output_dir.
   - Save parsed.json there—so you always have the raw data we sent to the LLM.
- Chunking: Split the list of components into two halves. This prevents huge payloads and timeouts.

- LLM Calls: For each half:
  - Build a chat request (system + user messages).
  - Send it with a 10 s connection timeout and up to 1 hr read timeout (so big jobs can finish).
  - If it fails, we log the error and move on.
  - If it succeeds, we grab choices[0].message.content.

- Parsing the LLM’s Reply:
  - Strip out any triple-backtick fencing.
  - json.loads it into a dict of {"file/path.sql": "…", …}.
  - Normalize names (add .json if no extension) and ensure every value is a string.

- Writing Files:
  - Merge all chunks’ outputs.
  - Call write_dbt_project(...) to materialize every path/content to disk.
  - Log how many files we wrote or warn if none were generated.

dbt_exporter.py
- write_dbt_project(files_map, output_dir):
    - Loops through each relative_path → content pair.
    - Ensures the folder (os.makedirs) exists.
    - Writes the content to output_dir/relative_path exactly as given.
