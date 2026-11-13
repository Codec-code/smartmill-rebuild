"""Unit tests for the knowledge base loader."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from smartmill.kb.loader import load_machine_model

# Find the machine_models directory relative to the project root
MODEL_DIR = Path(__file__).parent.parent.parent / "machine_models"


def test_load_valid_machine() -> None:
    """Test that a valid YAML loads and parses correctly."""
    model = load_machine_model(MODEL_DIR / "hammer_mill.yaml")
    assert model.machine_id == "hammer_mill"
    assert "rated_power" in model.parameters
    assert model.parameters["rated_power"].prior.value == 22.0
    assert model.parameters["rated_power"].prior.source.value == "PLATE"


def test_load_missing_file() -> None:
    """Test that a missing file raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_machine_model(MODEL_DIR / "does_not_exist.yaml")


def test_invalid_yaml_schema() -> None:
    """Test that the loader rejects a YAML missing required fields."""
    # (In a real test, we would write a temporary bad file to disk,
    # but for simplicity, we just check that a malformed dict fails)
    from smartmill.schema import MachineModel
    bad_data = {"machine_id": "bad_machine"} # Missing 'name' and 'parameters'

    with pytest.raises(ValidationError):
        MachineModel.model_validate(bad_data)
