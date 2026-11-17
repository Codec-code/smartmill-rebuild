"""Stage 0: Absolute rule-based thresholds."""

from datetime import datetime, timezone

from smartmill.detect.alerts import Alert, AlertLevel


def check_stage0(
    machine_id: str,
    current_a: float,
    rated_current_a: float,
    temp_c: float,
    vibration_rms_ms: float
) -> list[Alert]:
    """Apply Stage 0 rule-based checks.

    Returns a list of triggered Alerts.
    """
    alerts = []
    now = datetime.now(timezone.utc)

    # 1. Overcurrent Check (> 110% of rated)
    if current_a > (rated_current_a * 1.10):
        alerts.append(Alert(
            id=f"{machine_id}-oc-{now.timestamp()}",
            t_utc=now,
            level=AlertLevel.CRITICAL,
            rule_id="stage0_overcurrent",
            machine_id=machine_id,
            residual=current_a - rated_current_a
        ))

    # 2. Overtemperature Check (> 80% of Class F limit, assuming 40C ambient + 84K rise)
    # We will use a hardcoded limit of 124C for this example
    temp_limit_c = 124.0
    if temp_c > temp_limit_c:
        alerts.append(Alert(
            id=f"{machine_id}-ot-{now.timestamp()}",
            t_utc=now,
            level=AlertLevel.CRITICAL,
            rule_id="stage0_overtemperature",
            machine_id=machine_id,
            residual=temp_c - temp_limit_c
        ))

    # 3. Vibration Check (ISO 20816-3, Group 2, Rigid mount)
    # Zone C/D boundary is 4.5 mm/s
    vib_limit_ms = 4.5
    if vibration_rms_ms > vib_limit_ms:
        alerts.append(Alert(
            id=f"{machine_id}-vib-{now.timestamp()}",
            t_utc=now,
            level=AlertLevel.WARNING,
            rule_id="stage0_vibration",
            machine_id=machine_id,
            residual=vibration_rms_ms - vib_limit_ms
        ))

    return alerts
