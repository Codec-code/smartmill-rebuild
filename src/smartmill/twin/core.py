"""The Twin Core: orchestrates signals, physics, and detection."""

import numpy as np

from smartmill.detect.alerts import Alert
from smartmill.detect.stage0 import check_stage0
from smartmill.detect.stage1 import check_stage1, compute_residuals
from smartmill.schema import MachineModel
from smartmill.signals.features import extract_features
from smartmill.twin.baseline import Baseline
from smartmill.twin.state_estimator import OperatingState, estimate_state


class TwinCore:
    def __init__(self, model: MachineModel):
        self.model = model
        self.baseline: Baseline | None = None

        # Hardcoded for now, will be pulled from YAML later
        self.rated_current = model.parameters["rated_current"].expected_value
        self.machine_id = model.machine_id

    def commission_baseline(self, stats: dict[str, dict[str, float]], config_hash: str) -> None:
        """Attach a frozen baseline to the Twin."""
        self.baseline = Baseline(machine_id=self.machine_id, stats=stats)
        self.baseline.freeze(config_hash)

    def process_window(
        self,
        raw_signal: np.ndarray,
        current_a: float,
        temp_c: float,
        vibration_rms_ms: float
    ) -> dict:
        """Process a single window of data and return the state, features, and alerts."""

        # 1. Estimate state
        state = estimate_state(self.model, current_a)

        # 2. Extract time-domain features (RMS, Kurtosis, etc.)
        features = extract_features(raw_signal)

        # 3. Stage 0: Absolute rules
        alerts: list[Alert] = check_stage0(
            machine_id=self.machine_id,
            current_a=current_a,
            rated_current_a=self.rated_current,
            temp_c=temp_c,
            vibration_rms_ms=vibration_rms_ms
        )

        # 4. Stage 1: Baseline comparison (only if we have a frozen baseline and aren't OFF)
        residuals = {}
        if self.baseline and self.baseline.is_frozen and state != OperatingState.OFF:
            residuals = compute_residuals(features, self.baseline.stats)
            stage1_alerts = check_stage1(
                machine_id=self.machine_id,
                residuals=residuals,
                baseline_version=f"v{self.baseline.version}"
            )
            alerts.extend(stage1_alerts)

        # Add the state to all alerts
        for a in alerts:
            a.state = state.value

        return {
            "state": state.value,
            "features": features,
            "residuals": residuals,
            "alerts": alerts
        }
