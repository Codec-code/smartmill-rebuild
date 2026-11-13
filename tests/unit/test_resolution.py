"""Unit tests for the resolution and collision module (SM-008)."""

import pytest

from smartmill.physics.resolution import detect_collisions, frequency_resolution


def test_frequency_resolution() -> None:
    """Test the calculation of FFT bin width."""
    # fs=1000, N=512 -> 1.953125 Hz
    assert frequency_resolution(1000.0, 512) == pytest.approx(1.953125)
    # fs=1000, N=8192 -> 0.12207 Hz
    assert frequency_resolution(1000.0, 8192) == pytest.approx(0.12207, abs=1e-5)

def test_invalid_resolution_inputs() -> None:
    """Test that bad inputs raise errors."""
    with pytest.raises(ValueError):
        frequency_resolution(0.0, 512)  # fs must be positive
    with pytest.raises(ValueError):
        frequency_resolution(1000.0, 0) # N must be positive

def test_collisions_at_512() -> None:
    """Test that N=512 fails to resolve the known site collisions."""
    # The critical frequencies from the hammer mill
    freqs = {
        "motor_2x": 49.0,
        "mains_1x": 50.0,
        "bpfo": 73.0,
        "motor_3x": 73.5,
        "motor_4x": 98.0,
        "mains_2x": 100.0,
    }

    collisions = detect_collisions(freqs, fs_hz=1000.0, n_samples=512)

    # We expect 3 collisions:
    # 49 vs 50 (diff 1.0 < 1.953)
    # 73 vs 73.5 (diff 0.5 < 1.953)
    # 98 vs 100 (diff 2.0 is actually > 1.953, so it shouldn't be flagged)

    assert len(collisions) == 2

    # Verify the specific pairs
    pairs = [(c[0], c[1]) for c in collisions]
    assert ("motor_2x", "mains_1x") in pairs or ("mains_1x", "motor_2x") in pairs
    assert ("bpfo", "motor_3x") in pairs or ("motor_3x", "bpfo") in pairs

def test_no_collisions_at_8192() -> None:
    """Test that N=8192 successfully resolves all known site collisions."""
    freqs = {
        "motor_2x": 49.0,
        "mains_1x": 50.0,
        "bpfo": 73.0,
        "motor_3x": 73.5,
    }

    collisions = detect_collisions(freqs, fs_hz=1000.0, n_samples=8192)

    # At 8192, delta_f is 0.122 Hz, which separates all of these
    assert len(collisions) == 0
