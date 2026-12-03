---
name: active_wall_screening_length
description: The thickness of the layer a dilute suspension of active Brownian particles forms at a flat wall in three dimensions, the concentration at the wall beside the bulk's, and the layer's thickness beside the run length, from the run length and the microscopic length. Take it when a cell or a mesh near a wall must resolve the accumulation layer, or a cell must be compared with both the layer and the run length.
---

# active_wall_screening_length

**Gives:** `inverse_screening_length`, `screening_length`, `wall_concentration_ratio` and `screening_length_over_run_length`.

**Needs:** `run_length` (from `active_run_length`) and `microscopic_length` (from `active_microscopic_length`), in one unit of length.

**When it applies:** dilute active Brownian particles at one flat wall, in three dimensions, without flow.

**What it does not say:** whether a cell is small enough or large enough; the ratio that counts as separated is a judgement, a row's.

Run it through the runner; never type its result.
