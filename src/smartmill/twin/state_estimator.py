"""Estimate the operating state of the machine based on current."""

from enum import Enum

from smartmill.schema import MachineModel


class OperatingState(str, Enum):
    OFF = "OFF"
    IDLE = "IDLE"
    LIGHT = "LIGHT"
    NORMAL = "NORMAL"
    OVERLOAD = "OVERLOAD"

def estimate_state(model: MachineModel, current_a: float) -> OperatingState:
    """Estimate the operating state based on the motor current."""
    rated_current = model.parameters["rated_current"].expected_value

    if rated_current <= 0:
        raise ValueError("Rated current must be positive.")

    load_ratio = current_a / rated_current

    if load_ratio < 0.05:
        return OperatingState.OFF
    elif load_ratio < 0.25:
        return OperatingState.IDLE
    elif load_ratio < 0.60:
        return OperatingState.LIGHT
    elif load_ratio <= 1.10:
        return OperatingState.NORMAL
    else:
        return OperatingState.OVERLOAD
