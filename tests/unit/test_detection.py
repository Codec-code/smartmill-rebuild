"""Unit tests for the detection runtime (SM-015)."""

import pytest

from smartmill.detect.stage0 import check_stage0
from smartmill.detect.stage1 import check_stage1, compute_residuals


def test_stage0_no_alerts() -> None:
    """Test that healthy values trigger no alerts."""
    alerts = check_stage0(
        machine_id="hammer_mill",
        current_a=42.0, # Below 43.2 * 1.10 (47.5)
        rated_current_a=43.2,
        temp_c=80.0, # Below 124
        vibration_rms_ms=3.0 # Below 4.5
    )
    assert len(alerts) == 0

def test_stage0_alerts() -> None:
    """Test that extreme values trigger the correct Stage 0 alerts."""
    alerts = check_stage0(
        machine_id="hammer_mill",
        current_a=50.0, # Overcurrent
        rated_current_a=43.2,
        temp_c=130.0, # Overtemp
        vibration_rms_ms=5.0 # High vibration
    )

    assert len(alerts) == 3
    rule_ids = [a.rule_id for a in alerts]
    assert "stage0_overcurrent" in rule_ids
    assert "stage0_overtemperature" in rule_ids
    assert "stage0_vibration" in rule_ids

def test_compute_residuals() -> None:
    """Test the robust z-score calculation."""
    baseline = {
        "rms": {"median": 1.0, "mad": 0.1}
    }

    # 1. Value matches median -> 0 residual
    res1 = compute_residuals({"rms": 1.0}, baseline)
    assert res1["rms"] == 0.0

    # 2. Value is 3 MADs away -> 3.0 residual
    res2 = compute_residuals({"rms": 1.3}, baseline)
    assert res2["rms"] == pytest.approx(3.0)

def test_stage1_alerts() -> None:
    """Test that a high residual triggers a Stage 1 alert."""
    residuals = {"rms": 3.5, "kurtosis": 1.0}

    # Threshold is 3.0, so rms should trigger
    alerts = check_stage1("hammer_mill", residuals)

    assert len(alerts) == 1
    assert alerts[0].rule_id == "stage1_rms"
    assert alerts[0].residual == 3.5
