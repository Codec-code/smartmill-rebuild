"""Baseline manager: commissioning, freezing, and immutability."""

import hashlib
from datetime import datetime, timezone

import numpy as np
from pydantic import BaseModel, Field, PrivateAttr


class BaselineError(Exception):
    """Raised when a baseline operation is invalid."""
    pass

class Baseline(BaseModel):
    """A frozen healthy baseline for a specific machine."""
    machine_id: str
    version: int = 1
    created_utc: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    config_hash: str = ""
    stats: dict[str, dict[str, float]] = Field(default_factory=dict)
    is_frozen: bool = False

    # A private attribute to store the reason for the last re-baseline
    _rebaseline_reason: str | None = PrivateAttr(default=None)

    def freeze(self, config_hash: str) -> None:
        """Freeze the baseline, preventing further changes."""
        if self.is_frozen:
            raise BaselineError("Baseline is already frozen.")
        if not self.stats:
            raise BaselineError("Cannot freeze an empty baseline. Commission it first.")

        self.config_hash = config_hash
        self.is_frozen = True

    def rebaseline(self, new_stats: dict[str, dict[str, float]], reason: str) -> None:
        """Create a new baseline version. Requires a human-readable reason."""
        if not reason:
            raise BaselineError("A reason is required to re-baseline.")

        self.version += 1
        self.stats = new_stats
        self.created_utc = datetime.now(timezone.utc)
        self.config_hash = "" # Must be re-frozen with a new hash
        self.is_frozen = False
        self._rebaseline_reason = reason

def calculate_baseline_stats(records: list[dict[str, float]]) -> dict[str, dict[str, float]]:
    """Calculate median and Median Absolute Deviation (MAD) for a set of records."""
    if not records:
        raise BaselineError("Cannot calculate statistics from an empty list.")

    # Extract all feature names from the first record
    feature_names = records[0].keys()

    stats = {}
    for feature in feature_names:
        values = np.array([r[feature] for r in records])
        median = float(np.median(values))

        # MAD = median(|X - median(X)|)
        mad = float(np.median(np.abs(values - median)))

        stats[feature] = {
            "median": median,
            "mad": mad
        }

    return stats

def generate_config_hash(machine_id: str, stats: dict[str, dict[str, float]]) -> str:
    """Generate a SHA-256 hash of the machine ID and baseline stats."""
    # Convert the stats dictionary to a stable string representation
    stats_str = str(sorted(stats.items()))
    raw_string = f"{machine_id}:{stats_str}"
    return hashlib.sha256(raw_string.encode('utf-8')).hexdigest()
