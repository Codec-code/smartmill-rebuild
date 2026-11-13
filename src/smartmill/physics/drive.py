"""Drive physics calculations: ratios, belt speed, and tip speed."""

import math


def drive_ratio(motor_pulley_mm: float, driven_pulley_mm: float) -> float:
    """Calculate the speed ratio of a belt drive.

    r = D1 / D2
    """
    if driven_pulley_mm <= 0:
        raise ValueError("Driven pulley diameter must be strictly positive.")
    return motor_pulley_mm / driven_pulley_mm

def driven_speed(motor_rpm: float, ratio: float, creep: float = 0.01) -> float:
    """Calculate the driven shaft speed accounting for belt creep.

    n_driven = n_motor * ratio * (1 - creep)
    """
    if not 0 <= creep <= 1:
        raise ValueError("Creep must be between 0 and 1.")
    return motor_rpm * ratio * (1.0 - creep)

def belt_speed(pulley_diameter_mm: float, rpm: float) -> float:
    """Calculate linear belt speed in m/s.

    v = pi * D * n / 60
    """
    diameter_m = pulley_diameter_mm / 1000.0
    return (math.pi * diameter_m * rpm) / 60.0

def tip_speed(rotor_diameter_m: float, rpm: float) -> float:
    """Calculate hammer tip speed in m/s.

    v = pi * D * n / 60
    """
    return (math.pi * rotor_diameter_m * rpm) / 60.0
