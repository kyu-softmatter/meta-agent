---
name: active_run_length
description: The run length of an active Brownian particle, the distance it swims before its orientation is lost, and its reorientation time, from its swim speed and rotational diffusivity, in an engine's own units. Take it when a cell, a box, a channel or a wall layer is to be compared with how far an active particle swims.
---

# active_run_length

**Gives:** `reorientation_time` and `run_length`.

**Needs:** `swim_speed` and `rotational_diffusivity`, in one self-consistent system of units.

**When it applies:** active Brownian particles whose orientation diffuses.

**What it does not say:** whether a length is large or small beside the run length; the ratio that counts is a judgement, a row's.

Run it through the runner; never type its result.
