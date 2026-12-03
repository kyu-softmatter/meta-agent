"""The microscopic length of an active Brownian particle: delta = sqrt(D_T tau_R) = sqrt(D_T / D_R) (Yan and Brady 2015,
section 2), in whatever self-consistent units the inputs are in."""
import math


def estimate(inputs):
    dt, dr = inputs["translational_diffusivity"], inputs["rotational_diffusivity"]
    if not (dt > 0 and dr > 0):
        raise ValueError("both diffusivities must be positive")
    return {"microscopic_length": math.sqrt(dt / dr)}
