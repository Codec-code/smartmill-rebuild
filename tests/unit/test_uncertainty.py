"""Unit tests for the uncertainty engine (SM-014)."""

from pathlib import Path

import numpy as np
import pytest

from smartmill.kb.loader import load_machine_model
from smartmill.uncertainty.propagate import run_monte_carlo, sample_parameter

MODEL_DIR = Path(__file__).parent.parent.parent / "machine_models"

@pytest.fixture
def hammer_mill_model():
    return load_machine_model(MODEL_DIR / "hammer_mill.yaml")

def test_sample_point_prior(hammer_mill_model) -> None:
    """Test sampling from a Gaussian PointPrior."""
    param = hammer_mill_model.parameters["rated_speed"]  # 1470 +/- 5
    rng = np.random.default_rng(42)
    samples = sample_parameter(param, n_draws=10000, rng=rng)

    assert len(samples) == 10000
    # Mean should be close to 1470
    assert pytest.approx(samples.mean(), abs=0.2) == 1470.0
    # Standard deviation should be close to 5.0 (much more stable than min/max)
    assert pytest.approx(samples.std(), abs=0.2) == 5.0

def test_sample_interval_prior(hammer_mill_model) -> None:
    """Test sampling from a Uniform IntervalPrior."""
    param = hammer_mill_model.parameters["rotor_diameter"]  # [0.35, 0.60]
    rng = np.random.default_rng(42)
    samples = sample_parameter(param, n_draws=10000, rng=rng)

    # Check that no values fall outside the bounds
    assert samples.min() >= 0.35
    assert samples.max() <= 0.60
    # The mean of a uniform distribution should be exactly in the middle
    assert pytest.approx(samples.mean(), abs=0.01) == 0.475

def test_monte_carlo_propagation(hammer_mill_model) -> None:
    """Test the full Monte Carlo propagation."""
    results = run_monte_carlo(
        hammer_mill_model,
        drive_ratio_mean=2.0,
        drive_ratio_sigma=0.1,
        n_draws=10000,
        seed=42
    )

    # 1. Check the structure
    assert "motor_1x_hz" in results
    assert "driven_1x_hz" in results
    assert "tip_speed_ms" in results

    # 2. Motor 1x should be tightly clustered around 24.5 Hz
    m1x = results["motor_1x_hz"]
    assert m1x["p05"] < m1x["p50"] < m1x["p95"]
    assert pytest.approx(m1x["p50"], abs=0.1) == 24.5

    # 3. Driven 1x should be wider due to drive ratio uncertainty
    d1x = results["driven_1x_hz"]
    assert d1x["p05"] < d1x["p50"] < d1x["p95"]
    # Median should be roughly 24.5 * 2.0 * 0.99 = 48.51 Hz
    assert pytest.approx(d1x["p50"], abs=0.5) == 48.51

    # 4. Tip speed should be very wide because rotor diameter is [0.35, 0.60]
    ts = results["tip_speed_ms"]
    assert ts["p95"] > ts["p05"] + 20.0
