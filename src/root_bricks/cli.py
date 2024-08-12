"""Console script for root_bricks."""
import root_bricks

import typer
from rich.console import Console

app = typer.Typer()
console = Console()


@app.command()
def main():
    """Console script for root_bricks."""
    console.print("Replace this message by putting your code into "
               "root_bricks.cli.main")
    console.print("See Typer documentation at https://typer.tiangolo.com/")
    


if __name__ == "__main__":
    app()
