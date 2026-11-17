"""Data structures for detection alerts."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class AlertLevel(str, Enum):
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"

class Alert(BaseModel):
    """A record of a detection event."""
    id: str
    t_utc: datetime
    level: AlertLevel
    rule_id: str
    machine_id: str
    state: str = "UNKNOWN"
    residual: float = 0.0
    baseline_version: str = "none"
