---
name: active_microscopic_length
description: The microscopic length of an active Brownian particle, over which translational diffusion and reorientation balance and the near-wall concentration and polar order vary, from its translational and rotational diffusivities, in an engine's own units. Take it when a cell or a mesh must resolve, or stand apart from, the layer an active suspension forms at a wall.
---

# active_microscopic_length

**Gives:** `microscopic_length`.

**Needs:** `translational_diffusivity` and `rotational_diffusivity`, in one self-consistent system of units.

**When it applies:** active Brownian particles with translational Brownian motion.

**What it does not say:** how thick the wall layer is; that needs the run length too (`active_wall_screening_length`).

Run it through the runner; never type its result.
