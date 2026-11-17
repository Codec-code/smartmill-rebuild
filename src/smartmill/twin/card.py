"""Generate the Twin Card: a summary of what the system knows and predicts."""

from smartmill.schema import MachineModel
from smartmill.physics.orders import generate_order_table
from smartmill.physics.resolution import detect_collisions
from smartmill.twin.baseline import Baseline

def generate_twin_card(
    model: MachineModel,
    baseline: Baseline | None = None,
    bearing_type: str = "6311",
    drive_ratio: float = 2.0,
    fs_hz: int = 1000,
    n_samples: int = 8192
) -> dict:
    """Generate a comprehensive summary of the machine's digital twin."""
    
       # 1. Summarize the Knowledge Base Status
    kb_summary: dict[str, int] = {}
    for param_name, param in model.parameters.items():
        status = param.current_status.value
        kb_summary[status] = kb_summary.get(status, 0) + 1
        
    # 2. Generate the expected frequency map
    orders = generate_order_table(model, bearing_type, drive_ratio)
    
    # 3. Detect frequency collisions at the current resolution
    collisions = detect_collisions(orders, fs_hz, n_samples)
    collision_list = [f"{c[0]} vs {c[1]} (diff: {c[2]:.3f} Hz)" for c in collisions]
    
    # 4. Baseline Status
    if baseline is None:
        baseline_status = "Not Commissioned"
        baseline_version = "N/A"
    elif baseline.is_frozen:
        baseline_status = "FROZEN"
        baseline_version = f"v{baseline.version} (Hash: {baseline.config_hash[:8]})"
    else:
        baseline_status = "Commissioning (Learning)"
        baseline_version = f"v{baseline.version} (Unfrozen)"
        
    # 5. Build the Twin Card
    card = {
        "machine_id": model.machine_id,
        "machine_name": model.name,
        "knowledge_base": {
            "total_parameters": len(model.parameters),
            "status_counts": kb_summary,
        },
        "baseline": {
            "status": baseline_status,
            "version": baseline_version,
        },
        "frequency_map": {
            "resolution_hz": fs_hz / n_samples,
            "window_size": n_samples,
            "orders": {k: round(v, 2) for k, v in orders.items()},
            "collisions": collision_list
        }
    }
    
    return card