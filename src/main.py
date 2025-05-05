import os
import typer
from dotenv import load_dotenv
from .agent import Agent

load_dotenv()
app = typer.Typer()

def get_next_output_dir(base: str = "output/dbt_project") -> str:
    if not os.path.exists(base):
        return base
    idx = 1
    while True:
        cand = f"{base}{idx}"
        if not os.path.exists(cand):
            return cand
        idx += 1

@app.command()
def main(
    input_xml:   str = typer.Option("input/sample2_talend.xml", help="Talend XML path"),
    base_output: str = typer.Option("output/dbt_project",    help="Base output folder")
):
    endpoint = os.getenv("EYQ_INCUBATOR_ENDPOINT")
    api_key  = os.getenv("EYQ_INCUBATOR_KEY")
    api_version  = os.getenv("EYQ_API_VERSION")
    if not endpoint or not api_key:
        typer.secho("Set EYQ_INCUBATOR_ENDPOINT and EYQ_INCUBATOR_KEY in .env", fg=typer.colors.RED)
        raise typer.Exit(1)

    out = get_next_output_dir(base_output)
    typer.secho(f"Generating into: {out}", fg=typer.colors.BLUE)

    Agent(endpoint, api_key, api_version).process(input_xml, out)
    typer.secho(f"Done: {out}", fg=typer.colors.GREEN)

if __name__ == "__main__":
    app()
