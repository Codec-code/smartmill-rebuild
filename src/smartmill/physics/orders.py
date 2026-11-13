"""Generate the expected frequency map (order table) for a machine."""

from smartmill.schema import MachineModel
from smartmill.physics.motor import pole_pass_frequency, shaft_frequency, synchronous_speed
from smartmill.physics.bearing import defect_frequencies_hz

# Geometry from HANDOFF.md (some are ASSUMED, to be verified)
BEARING_GEOMETRY = {
    "6204": {"n_balls": 8, "d": 7.9375, "D": 33.5},   # Verified (S3)
    "6309": {"n_balls": 8, "d": 17.462, "D": 72.5},   # Assumed (from memory)
    "6311": {"n_balls": 8, "d": 22.225, "D": 87.5},   # Assumed (from memory)
}

def generate_order_table(
    model: MachineModel, 
    bearing_type: str = "6311", 
    drive_ratio: float = 2.0
) -> dict[str, float]:
    """Generate a dictionary of expected frequencies (in Hz).
    
    Note: drive_ratio is currently a parameter because we have not 
    measured the physical pulleys yet. It defaults to 2.0 for the hammer mill.
    """
    # 1. Extract basic parameters from the model
    speed = model.parameters["rated_speed"].expected_value
    poles = int(model.parameters["poles"].expected_value)
    f_mains = 50.0 # Assumed for now, can be pulled from site_a.yaml later
    
    # 2. Motor calculations
    n_sync = synchronous_speed(f_mains, poles)
    f_r = shaft_frequency(speed)
    
    orders = {
        "mains_1x": f_mains,
        "mains_2x": f_mains * 2.0,
        "motor_1x": f_r,
        "motor_2x": f_r * 2.0,
        "motor_3x": f_r * 3.0,
        "motor_4x": f_r * 4.0,
        "pole_pass": pole_pass_frequency(n_sync, speed, poles),
        "slip_freq": abs(n_sync - speed) / 60.0,
    }
    
    # 3. Driven equipment calculations (rotor / roll)
    f_driven = f_r * drive_ratio
    orders["driven_1x"] = f_driven
    orders["driven_2x"] = f_driven * 2.0
    
    # 4. Belt pass frequency (assuming 3 belts, so 3x driven speed)
    orders["belt_pass"] = f_driven * 3.0
    
    # 5. Bearing defect frequencies
    if bearing_type in BEARING_GEOMETRY:
        geom = BEARING_GEOMETRY[bearing_type]
        freqs = defect_frequencies_hz(f_r, int(geom["n_balls"]), geom["d"], geom["D"])
        orders["bpfo"] = freqs["bpfo"]
        orders["bpfi"] = freqs["bpfi"]
    else:
        raise ValueError(f"Unknown bearing geometry: {bearing_type}")

    return orders