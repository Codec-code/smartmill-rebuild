"""Unit tests for the Twin Core orchestrator (SM-017)."""

from pathlib import Path

import numpy as np
import pytest

from smartmill.kb.loader import load_machine_model
from smartmill.twin.baseline import generate_config_hash
from smartmill.twin.core import TwinCore
from smartmill.twin.state_estimator import OperatingState, estimate_state

MODEL_DIR = Path(__file__).parent.parent.parent / "machine_models"

@pytest.fixture
def hammer_mill_model():
    return load_machine_model(MODEL_DIR / "hammer_mill.yaml")

def test_estimate_state(hammer_mill_model) -> None:
    """Test the state estimator thresholds."""
    # Rated current is 43.2 A
    assert estimate_state(hammer_mill_model, 0.0) == OperatingState.OFF
    assert estimate_state(hammer_mill_model, 5.0) == OperatingState.IDLE
    assert estimate_state(hammer_mill_model, 15.0) == OperatingState.LIGHT
    assert estimate_state(hammer_mill_model, 40.0) == OperatingState.NORMAL
    assert estimate_state(hammer_mill_model, 50.0) == OperatingState.OVERLOAD

def test_twin_core_normal(hammer_mill_model) -> None:
    """Test a healthy window with no baseline attached."""
    twin = TwinCore(hammer_mill_model)

    # Generate a dummy sine wave (1.0 amplitude)
    fs = 1000
    t = np.arange(0, 1.0, 1.0 / fs)
    signal = 1.0 * np.sin(2 * np.pi * 25.0 * t)

    # Process normal window
    result = twin.process_window(signal, current_a=40.0, temp_c=50.0, vibration_rms_ms=2.0)

    assert result["state"] == OperatingState.NORMAL.value
    assert "rms" in result["features"]
    assert len(result["alerts"]) == 0 # No Stage 0 alerts, no baseline yet

def test_twin_core_baseline_alert(hammer_mill_model) -> None:
    """Test the full pipeline: Baseline freeze + Fault detection."""
    twin = TwinCore(hammer_mill_model)

    # 1. Commission a baseline
    # Let's say the healthy RMS is 1.0 with a MAD of 0.05
    baseline_stats = {
        "rms": {"median": 1.0, "mad": 0.05},
        "peak": {"median": 1.5, "mad": 0.1},
        "crest_factor": {"median": 1.5, "mad": 0.1},
        "kurtosis": {"median": 3.0, "mad": 0.5}
    }
    config_hash = generate_config_hash("hammer_mill", baseline_stats)
    twin.commission_baseline(baseline_stats, config_hash)

    # 2. Create a faulty signal (RMS jumps to 1.5)
    fs = 1000
    t = np.arange(0, 1.0, 1.0 / fs)
    faulty_signal = (1.5 * np.sqrt(2)) * np.sin(2 * np.pi * 25.0 * t)

    # 3. Process the faulty window
    result = twin.process_window(faulty_signal, current_a=40.0, temp_c=50.0, vibration_rms_ms=2.0)

    # The RMS residual should be exactly 10.0
    assert result["residuals"]["rms"] == pytest.approx(10.0)

    # Both RMS and Peak should trigger because they both increased
    assert len(result["alerts"]) == 2
    rule_ids = [a.rule_id for a in result["alerts"]]
    assert "stage1_rms" in rule_ids
    assert "stage1_peak" in rule_ids

    # Check that all alerts have the correct state
    for alert in result["alerts"]:
        assert alert.state == "NORMAL"
