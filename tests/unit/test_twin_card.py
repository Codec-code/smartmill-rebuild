"""Unit tests for the Twin Card generator (SM-018)."""

from pathlib import Path

import pytest

from smartmill.kb.loader import load_machine_model
from smartmill.twin.baseline import Baseline, calculate_baseline_stats, generate_config_hash
from smartmill.twin.card import generate_twin_card

MODEL_DIR = Path(__file__).parent.parent.parent / "machine_models"

@pytest.fixture
def hammer_mill_model():
    return load_machine_model(MODEL_DIR / "hammer_mill.yaml")

def test_twin_card_no_baseline(hammer_mill_model) -> None:
    """Test the twin card before a baseline is commissioned."""
    # Use a non-integer ratio to prevent mathematically identical frequencies
    card = generate_twin_card(hammer_mill_model, drive_ratio=2.1, n_samples=512)

    assert card["machine_id"] == "hammer_mill"
    assert card["baseline"]["status"] == "Not Commissioned"

    # The YAML has exactly 7 parameters
    assert card["knowledge_base"]["total_parameters"] == 7
    assert "MEASURED" in card["knowledge_base"]["status_counts"]
    assert "ESTIMATED" in card["knowledge_base"]["status_counts"]

    # At 512 samples, 49.0 and 50.0 Hz should collide
    collisions = card["frequency_map"]["collisions"]
    assert any("motor_2x" in c and "mains_1x" in c for c in collisions)

def test_twin_card_frozen_baseline(hammer_mill_model) -> None:
    """Test the twin card when a baseline is frozen."""
    records = [{"rms": 1.0}, {"rms": 1.1}]
    stats = calculate_baseline_stats(records)
    config_hash = generate_config_hash("hammer_mill", stats)

    baseline = Baseline(machine_id="hammer_mill", stats=stats)
    baseline.freeze(config_hash)

    # Again, use drive_ratio=2.1 to avoid the motor_2x vs driven_1x exact overlap
    card = generate_twin_card(hammer_mill_model, baseline=baseline, drive_ratio=2.1, n_samples=8192)

    assert card["baseline"]["status"] == "FROZEN"
    assert "v1" in card["baseline"]["version"]

    # At 8192 samples, the 49 vs 50 Hz collisions should disappear
    collisions = card["frequency_map"]["collisions"]
    assert len(collisions) == 0
