"""Signal processing: FFT and spectral analysis."""

import numpy as np


def compute_fft(signal: np.ndarray, fs_hz: float) -> tuple[np.ndarray, np.ndarray]:
    """Compute the single-sided amplitude spectrum of a signal.

    Returns:
        freqs: Array of frequencies (Hz)
        amplitudes: Array of amplitudes (same units as input)
    """
    n = len(signal)
    if n == 0:
        raise ValueError("Signal cannot be empty.")

    # 1. Apply Hann window to reduce spectral leakage
    window = np.hanning(n)
    windowed_signal = signal * window

    # 2. Compute FFT
    fft_result = np.fft.fft(windowed_signal)

    # 3. Get single-sided spectrum (positive frequencies only)
    freqs = np.fft.fftfreq(n, 1.0 / fs_hz)
    positive_freqs = freqs[:n // 2]
    positive_fft = fft_result[:n // 2]

    # 4. Convert to amplitude (scale by 2/N, accounting for Hann window energy loss)
    amplitudes = (2.0 / (n * 0.5)) * np.abs(positive_fft)

    return positive_freqs, amplitudes
