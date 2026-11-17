"""Monte Carlo propagation of parameter uncertainty."""

import numpy as np

from smartmill.schema import IntervalPrior, MachineModel, Parameter, PointPrior


def sample_parameter(param: Parameter, n_draws: int, rng: np.random.Generator) -> np.ndarray:
    """Draw random samples from a parameter's prior distribution."""
    if isinstance(param.prior, PointPrior):
        if param.prior.sigma == 0.0:
            return np.full(n_draws, param.prior.value)
        return rng.normal(loc=param.prior.value, scale=param.prior.sigma, size=n_draws)
    elif isinstance(param.prior, IntervalPrior):
        return rng.uniform(low=param.prior.low, high=param.prior.high, size=n_draws)
    else:
        raise NotImplementedError("Discrete priors are not supported for continuous Monte Carlo.")

def run_monte_carlo(
    model: MachineModel,
    drive_ratio_mean: float = 2.0,
    drive_ratio_sigma: float = 0.2,
    n_draws: int = 10000,
    seed: int | None = None
) -> dict[str, dict[str, float]]:
    """Run Monte Carlo simulation to propagate uncertainty through the physics model."""
    rng = np.random.default_rng(seed)

    # 1. Sample basic parameters
    speed_draws = sample_parameter(model.parameters["rated_speed"], n_draws, rng)
    rotor_dia_draws = sample_parameter(model.parameters["rotor_diameter"], n_draws, rng)

    # 2. Drive ratio is currently an assumption (mean 2.0, sigma 0.2)
    ratio_draws = rng.normal(loc=drive_ratio_mean, scale=drive_ratio_sigma, size=n_draws)

    # 3. Propagate through physics formulas (vectorized for speed)
    # Motor 1x frequency (Hz)
    f_motor_hz = speed_draws / 60.0

    # Driven 1x frequency (Hz) - assuming 1% creep
    creep = 0.01
    f_driven_hz = f_motor_hz * ratio_draws * (1.0 - creep)

    # Driven RPM
    driven_rpm = f_driven_hz * 60.0

    # Hammer tip speed (m/s)
    tip_speed_ms = (np.pi * rotor_dia_draws * driven_rpm) / 60.0

    # 4. Summarize results into 5th, 50th (median), and 95th percentiles
    def summarize(data: np.ndarray) -> dict[str, float]:
        return {
            "p05": float(np.percentile(data, 5)),
            "p50": float(np.percentile(data, 50)),
            "p95": float(np.percentile(data, 95)),
        }

    return {
        "motor_1x_hz": summarize(f_motor_hz),
        "driven_1x_hz": summarize(f_driven_hz),
        "tip_speed_ms": summarize(tip_speed_ms),
    }
