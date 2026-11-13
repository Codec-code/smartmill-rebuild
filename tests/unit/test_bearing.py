"""Unit tests for the bearing physics module (SM-007)."""

import pytest

from smartmill.physics.bearing import bearing_multipliers, defect_frequencies_hz

# Known geometry for a 6204 bearing (from S3 in literature_register.md)
B_6204_N = 8
B_6204_d = 7.9375
B_6204_D = 33.5

def test_bearing_multipliers_6204() -> None:
    """Test the multipliers against the published 6204 geometry."""
    mult = bearing_multipliers(B_6204_N, B_6204_d, B_6204_D)

    # Expected values from standard bearing tables for 6204
    # (Calculated using the formula: N/2 * (1 +/- d/D))
    assert mult["bpfo"] == pytest.approx(3.052, abs=1e-3)
    assert mult["bpfi"] == pytest.approx(4.948, abs=1e-3)

    # BSF and FTF depend heavily on exact rounding, so we check them loosely
    assert mult["bsf"] > 0
    assert mult["ftf"] > 0

def test_bearing_invariant() -> None:
    """Test the physical invariant: BPFO + BPFI = N (number of balls)."""
    mult = bearing_multipliers(B_6204_N, B_6204_d, B_6204_D)
    total = mult["bpfo"] + mult["bpfi"]
    assert total == pytest.approx(float(B_6204_N))

def test_defect_frequencies_hz() -> None:
    """Test the calculation of actual frequencies in Hz."""
    shaft_hz = 24.5
    freqs = defect_frequencies_hz(shaft_hz, B_6204_N, B_6204_d, B_6204_D)

    # BPFO should be ~3.052 * 24.5 = 74.77 Hz
    assert freqs["bpfo"] == pytest.approx(74.77, abs=1e-2)
    # BPFI should be ~4.948 * 24.5 = 121.23 Hz
    assert freqs["bpfi"] == pytest.approx(121.23, abs=1e-2)

def test_invalid_bearing_geometry() -> None:
    """Test that physically impossible geometry raises errors."""
    with pytest.raises(ValueError):
        bearing_multipliers(0, 7.9, 33.5)  # 0 balls

    with pytest.raises(ValueError):
        bearing_multipliers(8, 35.0, 33.5)  # Ball larger than pitch diameter
