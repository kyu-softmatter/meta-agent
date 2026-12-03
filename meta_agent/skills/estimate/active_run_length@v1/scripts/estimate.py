"""The run length of an active Brownian particle: tau_R = 1 / D_R and ell = U0 tau_R (Yan and Brady 2015, section 2),
in whatever self-consistent units the inputs are in."""


def estimate(inputs):
    u0, dr = inputs["swim_speed"], inputs["rotational_diffusivity"]
    if not (u0 >= 0 and dr > 0):
        raise ValueError("the swim speed must not be negative and the rotational diffusivity must be positive")
    tau = 1.0 / dr
    return {"reorientation_time": tau, "run_length": u0 * tau}
