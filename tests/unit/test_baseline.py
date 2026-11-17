"""Unit tests for the baseline manager (SM-016)."""

import pytest

from smartmill.twin.baseline import (
    Baseline,
    BaselineError,
    calculate_baseline_stats,
    generate_config_hash,
)


def test_calculate_stats() -> None:
    """Test the median and MAD calculation."""
    # A simple dataset
    records = [
        {"rms": 1.0, "kurtosis": 3.0},
        {"rms": 1.1, "kurtosis": 3.1},
        {"rms": 0.9, "kurtosis": 2.9},
        {"rms": 1.0, "kurtosis": 3.0},
    ]

    stats = calculate_baseline_stats(records)

    # Median of rms should be 1.0
    assert stats["rms"]["median"] == 1.0
    # MAD of rms: absolute deviations are [0, 0.1, 0.1, 0], median is 0.05
    assert stats["rms"]["mad"] == pytest.approx(0.05)

def test_baseline_freezing() -> None:
    """Test that a baseline can be frozen and not mutated."""
    records = [{"rms": 1.0}, {"rms": 1.1}]
    stats = calculate_baseline_stats(records)

    baseline = Baseline(machine_id="hammer_mill", stats=stats)
    assert baseline.is_frozen is False

    config_hash = generate_config_hash("hammer_mill", stats)
    baseline.freeze(config_hash)

    assert baseline.is_frozen is True
    assert baseline.config_hash == config_hash

    # Attempting to freeze again should raise an error
    with pytest.raises(BaselineError):
        baseline.freeze("new_hash")

def test_rebaseline_requires_reason() -> None:
    """Test that re-baselining requires a reason and increments the version."""
    baseline = Baseline(machine_id="hammer_mill", stats={"rms": {"median": 1.0, "mad": 0.1}})
    baseline.freeze("hash1")

    new_stats = {"rms": {"median": 1.2, "mad": 0.1}}

    # Attempting to re-baseline without a reason should fail
    with pytest.raises(BaselineError):
        baseline.rebaseline(new_stats, "")

    # Re-baseline with a reason
    baseline.rebaseline(new_stats, "Replaced bearing")

    assert baseline.version == 2
    assert baseline.is_frozen is False
    assert baseline.stats["rms"]["median"] == 1.2
