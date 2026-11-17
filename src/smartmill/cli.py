"""Command Line Interface for SmartMill."""

import json
from pathlib import Path

import typer

from smartmill.kb.loader import load_machine_model
from smartmill.twin.card import generate_twin_card

app = typer.Typer(help="SmartMill: Physics-based, uncertainty-aware mill monitoring.")

@app.callback()
def callback() -> None:
    """
    SmartMill: Physics-based, uncertainty-aware mill monitoring.
    """
    pass

# Find the project root to locate the machine_models directory
# (src/smartmill/cli.py -> parent -> parent -> parent = project root)
PROJECT_ROOT = Path(__file__).parent.parent.parent
MODEL_DIR = PROJECT_ROOT / "machine_models"


@app.command()
def twin_card(
    machine_id: str = typer.Option(
        "hammer_mill",
        "--machine", "-m",
        help="The ID of the machine model to load (e.g., hammer_mill, dehuller, blower)"
    )
) -> None:
    """Generate and display the Twin Card for a specific machine."""
    filepath = MODEL_DIR / f"{machine_id}.yaml"

    if not filepath.exists():
        typer.echo(f"Error: Machine model '{machine_id}' not found at {filepath}", err=True)
        raise typer.Exit(code=1)

    try:
        model = load_machine_model(filepath)
        # Generate the card (using a non-integer drive ratio to prevent artificial exact overlaps)
        card = generate_twin_card(model, drive_ratio=2.1, n_samples=8192)

        # Print as nicely formatted JSON
        typer.echo(json.dumps(card, indent=2))

    except Exception as e:
        typer.echo(f"Error generating twin card: {e}", err=True)
        raise typer.Exit(code=1) from None


if __name__ == "__main__":
    app()
