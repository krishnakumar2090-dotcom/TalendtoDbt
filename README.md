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

# edit .env → set EYQ_INCUBATOR_ENDPOINT
