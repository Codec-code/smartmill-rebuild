"""Stage 1: Residual-based detection against a frozen baseline."""

from datetime import datetime, timezone

from smartmill.detect.alerts import Alert, AlertLevel


def compute_residuals(
    current_features: dict[str, float],
    baseline_stats: dict[str, dict[str, float]]
) -> dict[str, float]:
    """Compute robust z-scores for each feature against the baseline.

    baseline_stats format: {"rms": {"median": 1.2, "mad": 0.1}, ...}
    """
    residuals = {}
    for feature_name, value in current_features.items():
        if feature_name in baseline_stats:
            median = baseline_stats[feature_name]["median"]
            mad = baseline_stats[feature_name]["mad"]

            # Prevent division by zero
            if mad < 1e-6:
                mad = 1e-6

            # Robust Z-score
            residuals[feature_name] = (value - median) / mad

    return residuals

def check_stage1(
    machine_id: str,
    residuals: dict[str, float],
    threshold: float = 3.0,
    baseline_version: str = "v1"
) -> list[Alert]:
    """Check if any residual exceeds the threshold."""
    alerts = []
    now = datetime.now(timezone.utc)

    for feature_name, z_score in residuals.items():
        if abs(z_score) > threshold:
            alerts.append(Alert(
                id=f"{machine_id}-s1-{feature_name}-{now.timestamp()}",
                t_utc=now,
                level=AlertLevel.WARNING,
                rule_id=f"stage1_{feature_name}",
                machine_id=machine_id,
                residual=z_score,
                baseline_version=baseline_version
            ))

    return alerts
