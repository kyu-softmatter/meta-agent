"""The wall layer of dilute active Brownian particles at a flat wall in three dimensions: lambda = sqrt(2 (1 + (ell/delta)^2/6))
/ delta and n(0)/n_inf = 1 + (ell/delta)^2/6 (Yan and Brady 2015, eq. 3.1), in whatever unit of length the inputs share."""
import math


def estimate(inputs):
    ell, delta = inputs["run_length"], inputs["microscopic_length"]
    if not (ell > 0 and delta > 0):
        raise ValueError("the run length and the microscopic length must be positive")
    r2 = (ell / delta) ** 2
    lam = math.sqrt(2.0 * (1.0 + r2 / 6.0)) / delta
    return {"inverse_screening_length": lam, "screening_length": 1.0 / lam,
            "wall_concentration_ratio": 1.0 + r2 / 6.0, "screening_length_over_run_length": (1.0 / lam) / ell}
