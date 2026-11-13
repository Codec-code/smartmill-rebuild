"""Unit tests for the motor physics module (SM-005)."""

import pytest

from smartmill.physics.motor import (
    pole_pass_frequency,
    rated_torque,
    shaft_frequency,
    slip,
    synchronous_speed,
)


def test_synchronous_speed() -> None:
    """Test synchronous speed calculation."""
    # 50 Hz, 4 poles -> 1500 RPM
    assert synchronous_speed(50.0, 4) == pytest.approx(1500.0)
    # 50 Hz, 2 poles -> 3000 RPM
    assert synchronous_speed(50.0, 2) == pytest.approx(3000.0)

def test_slip() -> None:
    """Test slip calculation."""
    # 1500 sync, 1470 rated -> 2.0%
    assert slip(1500.0, 1470.0) == pytest.approx(0.02)
    # 3000 sync, 2830 rated -> 5.67%
    assert slip(3000.0, 2830.0) == pytest.approx(0.056667, abs=1e-5)

def test_shaft_frequency() -> None:
    """Test shaft frequency calculation."""
    # 1470 RPM -> 24.5 Hz
    assert shaft_frequency(1470.0) == pytest.approx(24.5)
    # 2830 RPM -> 47.166... Hz
    assert shaft_frequency(2830.0) == pytest.approx(47.16667, abs=1e-5)

def test_pole_pass_frequency() -> None:
    """Test pole pass frequency calculation."""
    # 1500 sync, 1470 rated, 4 poles -> 2.0 Hz
    assert pole_pass_frequency(1500.0, 1470.0, 4) == pytest.approx(2.0)

def test_rated_torque() -> None:
    """Test torque calculation."""
    # 22 kW at 24.5 Hz -> exact value using T = P / (2*pi*f)
    assert rated_torque(22.0, 24.5) == pytest.approx(142.9146, abs=1e-4)
    # 0.75 kW at 47.166... Hz -> 2.53 N·m
    assert rated_torque(0.75, 47.16667) == pytest.approx(2.5309, abs=1e-3)

def test_invalid_inputs() -> None:
    """Test that bad inputs raise appropriate errors."""
    with pytest.raises(ValueError):
        synchronous_speed(50.0, 0)  # Can't have 0 poles
    with pytest.raises(ValueError):
        slip(0.0, 1470.0)  # Can't divide by 0 sync speed
