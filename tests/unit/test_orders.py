"""Unit tests for the order table generator (SM-009)."""

from pathlib import Path

import pytest

from smartmill.kb.loader import load_machine_model
from smartmill.physics.orders import generate_order_table

MODEL_DIR = Path(__file__).parent.parent.parent / "machine_models"

@pytest.fixture
def hammer_mill_model():
    return load_machine_model(MODEL_DIR / "hammer_mill.yaml")

def test_generate_order_table(hammer_mill_model) -> None:
    """Test the full order table for the 22 kW hammer mill."""
    # We use the 6311 bearing and assume a 2.0 step-up ratio
    orders = generate_order_table(hammer_mill_model, bearing_type="6311", drive_ratio=2.0)

    # Motor orders (24.5 Hz base)
    assert orders["motor_1x"] == pytest.approx(24.5)
    assert orders["motor_2x"] == pytest.approx(49.0)
    assert orders["motor_3x"] == pytest.approx(73.5)
    assert orders["motor_4x"] == pytest.approx(98.0)

    # Driven orders (24.5 * 2.0 = 49.0 Hz base)
    assert orders["driven_1x"] == pytest.approx(49.0)
    assert orders["driven_2x"] == pytest.approx(98.0)
    assert orders["belt_pass"] == pytest.approx(147.0)

    # Bearing orders (using 6311 geometry)
    # BPFO for 6311 is ~3.0x, BPFI is ~5.0x
    assert orders["bpfo"] == pytest.approx(73.5, abs=1.0)
    assert orders["bpfi"] == pytest.approx(122.5, abs=1.0)

def test_unknown_bearing_raises(hammer_mill_model) -> None:
    """Test that an unknown bearing throws an error."""
    with pytest.raises(ValueError):
        generate_order_table(hammer_mill_model, bearing_type="9999")
