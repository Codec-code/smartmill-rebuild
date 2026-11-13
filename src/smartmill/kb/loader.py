"""Loader for the knowledge base YAML files."""

from pathlib import Path

from ruamel.yaml import YAML

from smartmill.schema import MachineModel


def load_machine_model(filepath: str | Path) -> MachineModel:
    """Load a machine model from a YAML file and validate it."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Knowledge base file not found: {path}")

    yaml = YAML(typ="safe")
    with open(path, encoding="utf-8") as f:
        data = yaml.load(f)

    # Pydantic validates the dictionary automatically
    return MachineModel.model_validate(data)
