"""Bearing physics calculations: defect frequencies from geometry."""

import math


def bearing_multipliers(
    n_balls: int,
    ball_diameter_mm: float,
    pitch_diameter_mm: float,
    contact_angle_deg: float = 0.0
) -> dict[str, float]:
    """Calculate the multipliers for bearing defect frequencies.

    All multipliers are relative to the shaft frequency (f_r).
    Contact angle is assumed to be 0 unless specified.
    """
    if n_balls <= 0 or ball_diameter_mm <= 0 or pitch_diameter_mm <= 0:
        raise ValueError("Bearing geometry dimensions must be strictly positive.")

    if ball_diameter_mm >= pitch_diameter_mm:
        raise ValueError("Ball diameter must be smaller than pitch diameter.")

    # Convert contact angle to radians
    phi = math.radians(contact_angle_deg)
    ratio = ball_diameter_mm / pitch_diameter_mm

    # Standard rolling element bearing formulas
    # BPFO: Ball Pass Frequency Outer race
    bpfo = (n_balls / 2.0) * (1.0 - ratio * math.cos(phi))

    # BPFI: Ball Pass Frequency Inner race
    bpfi = (n_balls / 2.0) * (1.0 + ratio * math.cos(phi))

    # BSF: Ball Spin Frequency
    bsf = (pitch_diameter_mm / (2.0 * ball_diameter_mm)) * (1.0 - (ratio * math.cos(phi))**2)

    # FTF: Fundamental Train Frequency (Cage)
    ftf = 0.5 * (1.0 - ratio * math.cos(phi))

    return {
        "bpfo": bpfo,
        "bpfi": bpfi,
        "bsf": bsf,
        "ftf": ftf,
    }

def defect_frequencies_hz(
    shaft_freq_hz: float,
    n_balls: int,
    ball_diameter_mm: float,
    pitch_diameter_mm: float,
    contact_angle_deg: float = 0.0
) -> dict[str, float]:
    """Calculate the actual defect frequencies in Hz for a given shaft speed."""
    if shaft_freq_hz <= 0:
        raise ValueError("Shaft frequency must be strictly positive.")

    multipliers = bearing_multipliers(n_balls, ball_diameter_mm, pitch_diameter_mm, contact_angle_deg)

    return {
        "bpfo": shaft_freq_hz * multipliers["bpfo"],
        "bpfi": shaft_freq_hz * multipliers["bpfi"],
        "bsf": shaft_freq_hz * multipliers["bsf"],
        "ftf": shaft_freq_hz * multipliers["ftf"],
    }
