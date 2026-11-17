"""Unit tests for the signal toolbox (SM-013)."""

import numpy as np
import pytest

from smartmill.signals.features import extract_features
from smartmill.signals.spectrum import compute_fft


def test_compute_fft_peak() -> None:
    """Test that the FFT finds the correct frequency and amplitude."""
    fs = 1000
    t = np.arange(0, 1.0, 1.0 / fs)

    # Create a 25 Hz sine wave with amplitude 2.0
    signal = 2.0 * np.sin(2 * np.pi * 25.0 * t)

    freqs, amps = compute_fft(signal, fs)

    # Find the peak frequency
    peak_idx = np.argmax(amps)
    peak_freq = freqs[peak_idx]
    peak_amp = amps[peak_idx]

    # The peak should be at exactly 25 Hz
    assert peak_freq == pytest.approx(25.0, abs=0.1)
    # The amplitude should be very close to 2.0
    assert peak_amp == pytest.approx(2.0, abs=0.1)

def test_extract_features() -> None:
    """Test the time-domain feature extraction."""
    # A pure sine wave has RMS = A / sqrt(2), Peak = A, Kurtosis = 1.5
    fs = 1000
    t = np.arange(0, 1.0, 1.0 / fs)
    amplitude = 10.0
    signal = amplitude * np.sin(2 * np.pi * 25.0 * t)

    features = extract_features(signal)

    assert features["rms"] == pytest.approx(amplitude / np.sqrt(2), abs=0.1)
    assert features["peak"] == pytest.approx(amplitude, abs=0.1)
    assert features["crest_factor"] == pytest.approx(np.sqrt(2), abs=0.1)
    # Kurtosis of a sine wave is 1.5
    assert features["kurtosis"] == pytest.approx(1.5, abs=0.1)

def test_empty_signal() -> None:
    """Test that empty signals raise errors."""
    with pytest.raises(ValueError):
        compute_fft(np.array([]), 1000)
    with pytest.raises(ValueError):
        extract_features(np.array([]))
