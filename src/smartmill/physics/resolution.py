"""Resolution and collision detection for FFT analysis."""

from itertools import combinations


def frequency_resolution(fs_hz: float, n_samples: int) -> float:
    """Calculate the FFT frequency resolution (bin width).

    delta_f = fs / N
    """
    if fs_hz <= 0 or n_samples <= 0:
        raise ValueError("Sampling rate and number of samples must be positive.")
    return fs_hz / n_samples

def detect_collisions(
    frequencies: dict[str, float],
    fs_hz: float,
    n_samples: int
) -> list[tuple[str, str, float]]:
    """Detect pairs of frequencies that cannot be resolved by the FFT.

    Returns a list of tuples: (name_1, name_2, difference_hz).
    """
    delta_f = frequency_resolution(fs_hz, n_samples)
    collisions = []

    # Check every unique pair of frequencies
    for (name1, f1), (name2, f2) in combinations(frequencies.items(), 2):
        diff = abs(f1 - f2)
        if diff < delta_f:
            collisions.append((name1, name2, diff))

    return collisions
