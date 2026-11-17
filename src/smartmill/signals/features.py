"""Signal processing: time-domain feature extraction."""

import numpy as np


def extract_features(signal: np.ndarray) -> dict[str, float]:
    """Extract time-domain statistical features from a signal."""
    if len(signal) == 0:
        raise ValueError("Signal cannot be empty.")

    # Basic statistics
    rms = float(np.sqrt(np.mean(signal**2)))
    peak = float(np.max(np.abs(signal)))
    mean = float(np.mean(signal))
    std = float(np.std(signal))

    # Shape features
    # Crest factor: Peak / RMS (indicates impulsiveness)
    crest = peak / rms if rms > 0 else 0.0

    # Kurtosis: 4th moment / variance^2 (indicates sharp impacts/bearing faults)
    # Pearson's standard definition (normal Gaussian = 3.0)
    kurtosis = float(np.mean((signal - mean) ** 4) / std ** 4) if std > 0 else 0.0

    return {
        "rms": rms,
        "peak": peak,
        "crest_factor": crest,
        "kurtosis": kurtosis,
    }
