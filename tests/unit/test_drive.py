"""Unit tests for the drive physics module (SM-006)."""

import pytest

from smartmill.physics.drive import (
    belt_speed,
    drive_ratio,
    driven_speed,
    tip_speed,
)


def test_drive_ratio() -> None:
    """Test speed ratio calculation."""
    # 280mm motor pulley, 140mm driven pulley -> 2.0 step-up
    assert drive_ratio(280.0, 140.0) == pytest.approx(2.0)
    # 150mm motor pulley, 300mm driven pulley -> 0.5 reduction
    assert drive_ratio(150.0, 300.0) == pytest.approx(0.5)

def test_driven_speed() -> None:
    """Test driven speed with creep."""
    # 1470 RPM, ratio 2.0, 1% creep -> 2910.6 RPM
    assert driven_speed(1470.0, 2.0, creep=0.01) == pytest.approx(2910.6)
    # No creep, just ratio
    assert driven_speed(1470.0, 2.0, creep=0.0) == pytest.approx(2940.0)

def test_belt_speed() -> None:
    """Test belt speed calculation."""
    # 0.2 m pulley at 1470 RPM -> 15.3938 m/s
    assert belt_speed(200.0, 1470.0) == pytest.approx(15.3938, abs=1e-4)

def test_tip_speed() -> None:
    """Test hammer tip speed."""
    # 0.50 m rotor at 2900 RPM -> 75.9218 m/s
    assert tip_speed(0.50, 2900.0) == pytest.approx(75.9218, abs=1e-4)

def test_invalid_drive_inputs() -> None:
    """Test that bad inputs raise appropriate errors."""
    with pytest.raises(ValueError):
        drive_ratio(280.0, 0.0)  # Can't have 0 diameter
    with pytest.raises(ValueError):
        driven_speed(1470.0, 2.0, creep=1.5)  # Creep must be <= 1
