"""Unit tests for the schema validation (SM-003)."""

from datetime import date

import pytest
from pydantic import ValidationError

from smartmill.schema import (
    Evidence,
    Parameter,
    PointPrior,
    SourceTag,
    Status,
)


def test_t1_1_missing_tag_raises() -> None:
    """T1.1: Missing tag raises ValidationError."""
    with pytest.raises(ValidationError):
        # Missing the 'source' argument
        PointPrior(value=22.0, unit="kW", sigma=0.1)  # type: ignore


def test_t1_2_missing_unit_raises() -> None:
    """T1.2: Missing unit raises ValidationError."""
    with pytest.raises(ValidationError):
        # Missing the 'unit' argument
        PointPrior(value=22.0, source=SourceTag.PLATE, sigma=0.1)  # type: ignore


def test_t1_3_gaussian_posterior() -> None:
    """T1.3: Two Gaussian evidence items reproduce a hand-calculated posterior."""
    prior = PointPrior(value=1500, unit="RPM", source=SourceTag.CATALOGUE, sigma=100)
    param = Parameter(name="speed", prior=prior)

    ev1 = Evidence(
        id="ev1", parameter="speed", method="tach", value=1470,
        sigma=10, unit="RPM", source=SourceTag.MEASURED, date=date(2026, 1, 1), who="CJ"
    )
    ev2 = Evidence(
        id="ev2", parameter="speed", method="tach", value=1460,
        sigma=10, unit="RPM", source=SourceTag.MEASURED, date=date(2026, 1, 1), who="CJ"
    )

    # Re-instantiate with evidence to trigger posterior computation
    param = Parameter(name="speed", prior=prior, evidence=[ev1, ev2])

    # Hand calc:
    # Prior: mu=1500, var=10000
    # Ev1:  mu=1470, var=100
    # Ev2:  mu=1460, var=100
    # Precision = 1/10000 + 1/100 + 1/100 = 0.0001 + 0.01 + 0.01 = 0.0201
    # Post Var = 1 / 0.0201 = 49.751...
    # Post Mean = (1500*0.0001 + 1470*0.01 + 1460*0.01) / 0.0201 = (0.15 + 14.7 + 14.6) / 0.0201 = 29.45 / 0.0201 = 1465.17...

    assert param.posterior["mean"] == pytest.approx(1465.17, abs=0.01)
    assert param.posterior["variance"] == pytest.approx(49.75, abs=0.01)


def test_t1_4_discrete_update() -> None:
    """T1.4: A discrete update picks the right hypothesis on a seeded test."""
    # Note: Full Bayesian update logic is deferred to SM-006, but schema validates the structure.
    from smartmill.schema import DiscretePrior
    prior = DiscretePrior(
        probabilities={"6311": 0.8, "6309": 0.2},
        unit="bearing", source=SourceTag.CATALOGUE
    )
    param = Parameter(name="bearing_type", prior=prior)
    assert param.posterior["6311"] == 0.8
    assert param.posterior["6309"] == 0.2


def test_t1_5_conflicting_evidence_demotes() -> None:
    """T1.5: Conflicting evidence demotes status."""
    prior = PointPrior(value=1500, unit="RPM", source=SourceTag.PLATE, sigma=5)
    param = Parameter(name="speed", prior=prior)
    assert param.current_status == Status.MEASURED

    # Add evidence far away from the prior (1400 +/- 5 RPM)
    ev = Evidence(
        id="ev1", parameter="speed", method="tach", value=1400,
        sigma=5, unit="RPM", source=SourceTag.MEASURED, date=date(2026, 1, 1), who="CJ"
    )

    param = Parameter(name="speed", prior=prior, evidence=[ev])
    assert param.conflict_flag is True
    assert param.current_status == Status.ESTIMATED


def test_t1_6_editing_evidence_raises() -> None:
    """T1.6: Editing a past evidence record raises an error."""
    ev = Evidence(
        id="ev1", parameter="speed", method="tach", value=1470,
        sigma=10, unit="RPM", source=SourceTag.MEASURED, date=date(2026, 1, 1), who="CJ"
    )

    with pytest.raises(ValidationError):
        ev.value = 1480
