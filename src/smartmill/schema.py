"""Pydantic models for the SmartMill knowledge base.

This module enforces the data contracts defined in the DEVELOPMENT_PLAN.
It prevents untagged values, unitless values, and direct typing of posteriors.
"""

from datetime import date
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SourceTag(str, Enum):
    """The allowed sources for any value in the knowledge base."""
    PLATE = "PLATE"
    MEASURED = "MEASURED"
    CATALOGUE = "CATALOGUE"
    LITERATURE = "LITERATURE"
    DERIVED = "DERIVED"
    ASSUMED = "ASSUMED"
    PHOTO = "PHOTO"


class Status(str, Enum):
    """The confidence ladder for a parameter."""
    UNKNOWN = "UNKNOWN"
    ESTIMATED = "ESTIMATED"
    MEASURED = "MEASURED"
    VERIFIED = "VERIFIED"


# --- Prior Types ---

class PointPrior(BaseModel):
    """A point estimate with a standard deviation."""
    type: Literal["point"] = "point"
    value: float
    unit: str
    source: SourceTag
    sigma: float = Field(ge=0, description="Standard deviation (uncertainty)")


class IntervalPrior(BaseModel):
    """An interval with no assumed distribution."""
    type: Literal["interval"] = "interval"
    low: float
    high: float
    unit: str
    source: SourceTag


class DiscretePrior(BaseModel):
    """A set of hypotheses with initial probabilities."""
    type: Literal["discrete"] = "discrete"
    probabilities: dict[str, float]
    unit: str
    source: SourceTag


Prior = PointPrior | IntervalPrior | DiscretePrior


# --- Evidence Record ---

class Evidence(BaseModel):
    """An append-only record of a measurement or observation."""
    model_config = ConfigDict(frozen=True)  # Makes the record immutable after creation

    id: str
    parameter: str
    method: str
    value: float
    sigma: float = Field(gt=0)
    unit: str
    source: SourceTag
    date: date
    who: str
    ref: str | None = None


# --- Core Parameter Model ---

class Parameter(BaseModel):
    """A parameter in the knowledge base, with prior, evidence, and posterior."""
    name: str
    prior: Prior
    evidence: list[Evidence] = Field(default_factory=list)
    current_status: Status = Status.UNKNOWN
    conflict_flag: bool = False
    posterior: dict[str, float] = Field(default_factory=dict)

    @property
    def expected_value(self) -> float:
        """Extract a single expected value from the prior for calculations."""
        if isinstance(self.prior, PointPrior):
            return self.prior.value
        elif isinstance(self.prior, IntervalPrior):
            return (self.prior.low + self.prior.high) / 2.0
        else:
            raise NotImplementedError("Discrete priors do not have a single expected value.")

    @model_validator(mode="after")
    def compute_posterior_and_status(self) -> "Parameter":
        """Runs eagerly on initialization to compute posterior and set flags."""
        # 1. Set initial status based on the prior source
        if self.current_status == Status.UNKNOWN:
            if self.prior.source in (SourceTag.PLATE, SourceTag.MEASURED):
                self.current_status = Status.MEASURED
            else:
                self.current_status = Status.ESTIMATED

        # 2. Compute the posterior
        if isinstance(self.prior, DiscretePrior):
            self.posterior = self._compute_discrete_posterior(self.prior)
        elif isinstance(self.prior, IntervalPrior):
            self.posterior = self._compute_interval_posterior(self.prior)
        else:
            self.posterior = self._compute_gaussian_posterior(self.prior)

        return self

    def _compute_gaussian_posterior(self, prior: PointPrior) -> dict[str, float]:
        """Inverse-variance weighting for Gaussian evidence."""
        prior_var = prior.sigma**2

        # NEW: Guard against zero variance (exact values like nameplates)
        if prior_var == 0:
            if self.evidence:
                self.conflict_flag = True
                self.current_status = Status.ESTIMATED
                raise ValueError(f"Parameter {self.name} has zero prior uncertainty but received evidence.")
            return {"mean": prior.value, "variance": 0.0, "sigma": 0.0}

        # Start with the prior precision
        precision = 1.0 / prior_var
        weighted_sum = prior.value / prior_var

        # Add evidence precision
        for ev in self.evidence:
            ev_precision = 1.0 / (ev.sigma**2)
            precision += ev_precision
            weighted_sum += ev.value * ev_precision

        post_var = 1.0 / precision
        post_mean = weighted_sum * post_var

        # Conflict check
        if abs(post_mean - prior.value) > 2 * prior.sigma:
            self.conflict_flag = True
            self.current_status = Status.ESTIMATED

        return {"mean": post_mean, "variance": post_var, "sigma": post_var**0.5}

    def _compute_discrete_posterior(self, prior: DiscretePrior) -> dict[str, float]:
        """Bayesian update for discrete hypotheses (simplified for SM-003)."""
        return prior.probabilities

    def _compute_interval_posterior(self, prior: IntervalPrior) -> dict[str, float]:
        """Intersection of prior and evidence intervals."""
        low, high = prior.low, prior.high
        for ev in self.evidence:
            ev_low, ev_high = ev.value - 2*ev.sigma, ev.value + 2*ev.sigma
            low = max(low, ev_low)
            high = min(high, ev_high)

        if low > high:
            self.conflict_flag = True
            self.current_status = Status.ESTIMATED
            return {"low": float("nan"), "high": float("nan")}

        return {"low": low, "high": high}

class MachineModel(BaseModel):
    """A complete machine model, containing all its parameters."""
    machine_id: str
    name: str
    parameters: dict[str, Parameter]
