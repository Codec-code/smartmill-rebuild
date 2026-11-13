"""Motor physics calculations: synchronous speed, slip, torque, and frequencies."""

import math


def synchronous_speed(frequency_hz: float, poles: int) -> float:
    """Calculate synchronous speed in RPM.

    n_sync = 120 * f / p
    """
    if poles <= 0:
        raise ValueError("Number of poles must be strictly positive.")
    return (120.0 * frequency_hz) / poles

def slip(sync_speed_rpm: float, rated_speed_rpm: float) -> float:
    """Calculate fractional slip.

    s = (n_sync - n_rated) / n_sync
    """
    if sync_speed_rpm == 0:
        raise ValueError("Synchronous speed cannot be zero.")
    return (sync_speed_rpm - rated_speed_rpm) / sync_speed_rpm

def shaft_frequency(rated_speed_rpm: float) -> float:
    """Calculate shaft frequency in Hz.

    f_r = n_rated / 60
    """
    return rated_speed_rpm / 60.0

def pole_pass_frequency(sync_speed_rpm: float, rated_speed_rpm: float, poles: int) -> float:
    """Calculate pole pass frequency in Hz.

    f_pp = (n_sync - n_rated) / 60 * poles
    """
    return ((sync_speed_rpm - rated_speed_rpm) / 60.0) * poles

def rated_torque(power_kw: float, shaft_freq_hz: float) -> float:
    """Calculate rated torque in Newton-meters (N·m).

    T = P / (2 * pi * f_r)  where P is in Watts.
    """
    if shaft_freq_hz <= 0:
        raise ValueError("Shaft frequency must be strictly positive.")
    power_watts = power_kw * 1000.0
    return power_watts / (2.0 * math.pi * shaft_freq_hz)
