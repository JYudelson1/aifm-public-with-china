# Rate-based security ramp: design proposal (not wired in, nothing swept)

Status: wired into the explorer runs (viz_grid / viz_mc / build_widget / widget_template); sweeps not yet rerun.

## The model

Security level h goes from 0 (very little, current) to 1 (the package's full end state, same end states as today's partial / strong). Its speed is:

    dh/dt = (1 / base)  ×  AI boost  ×  pause speed-up (only while the US is paused)

| piece | proposal | why |
|---|---|---|
| base (human-only years, none → full) | partial **2 yr**, strong **4 yr** | Joey: at human-only rates, strong by 2029 is unlikely |
| AI boost | **min(5, √uplift)**, where uplift = AIFM's AI software-R&D speedup (`ai_sw_progress_mult_ref_present_day`) at the US's *current* capability | Ties the speed to the AI R&D speedup the model already tracks. It's a function of capability, so it freezes during a pause. √ = half the elasticity of R&D: code audits, monitoring and formal verification automate, but SCIFs, hardware supply chain and personnel vetting barely do. The cap of 5 is for the same reason, and because uplift explodes past AC (10⁶+). |
| pause speed-up | **4×** (explorer toggle, on/off) | Joey's number. Labs redirect staff and compute to security while paused. |
| start | "from now" = Jan 2027; "at pause" = h stays 0 until the pause starts | |

Uplift across 414 calibrated worlds (10th / 50th / 90th percentile): **1.06 / 1.33 / 2.52 in Jan 2027**, and **2.1 / 6.4 / 45 at US AC**.

## Calibration against Joey's three targets (414 worlds)

| (α, M) | 6-mo Jan-2027 pause → partial fully in | 6-mo Jan-2027 pause → strong fully in | 6-mo pause at AC → strong fully in |
|---|---|---|---|
| **√, 4× (proposed)** | **100%** of worlds | **2%** (median h 0.58; fast worlds 4%) | **69%** (median h 1.0) |
| √, 3× | 24% (median h 0.86) ✗ | 1% | 46% |
| linear, 4× | 100% | 17% (fast worlds 36%) ✗ | 91% |
| linear, 3× | 49% ✗ | 8% | 82% |

Targets: partial in 6 mo in 2027 is fine (yes), strong in 6 mo in 2027 is unlikely (no), and 6 mo after AC is enough for strong (mostly yes). Only √ with 4× hits all three. In the 31% of worlds where strong isn't finished 6 months after AC, uplift at AC is low (≈2–4×).

## Example trajectories

![](../figures/security_ramp_examples.png)

From the figure:

| | fast world (TED-AI early 2029) | median world (TED-AI ~2030) |
|---|---|---|
| no pause, partial from now, full by | end 2027 | mid 2028 |
| no pause, strong from now, full by | mid 2028 | mid 2029 |
| 6-mo Jan-27 pause, strong: h at pause end | 0.78 (full ~end 2027) | 0.58 (full ~Sep 2028) |
| 12-mo Jan-27 pause, strong | full ~Aug 2027 | full ~Nov 2027 |
| pause at AC, strong at pause | full in ~2.3 mo | full in ~5 mo |

With a Jan-2027 pause, "starts at pause" and "starts now" are the same run.

**Changes vs today if "from now" switches to this model:** today both levels ramp linearly over Jan 2027 → Jan 2029 in every world. Under this model they speed up as AI improves. Partial finishes sooner (end 2027 to mid 2028), and strong lands mid 2028 to mid 2029, depending on the world. Mainline RESULTS row B (mc4, per-world draws) isn't affected either way.

## Explorer levels

very little (current) · partial from now · strong from now · partial at pause · strong at pause, plus a toggle "pause speeds up security 4×". The at-pause levels only exist with a pause policy; with no pause they equal "very little".

**Theft (toggle only):** h already scales the theft hazard by (1 − h·e_w). Proposal: strong keeps the world's drawn e_w ~ U(0.6, 0.98), and partial gets 0.6 × e_w. Still open from earlier: making the theft hazard depend on the US–China capability gap (not built).

## Run scope (needs Joey's OK; long runs go on his computer)

Measured cost: about 9.5 s per world for today's 148 spread-view combos, i.e. about 82 min per twin on 4 cores.

| option | combos per twin | 4-core time, no-theft + theft twins |
|---|---|---|
| full: 5 levels × toggle on every pause policy, both deployments | ~252 | ~3.5 h + ~3.5 h |
| trimmed: frontier-public deployment keeps only the 4 original pauses; theft twin only with the toggle on | ~170 / ~120 | ~2.5 h + ~1.5 h |

Plus the one-world grid (viz_grid, minutes) and build_widget. The spread-view data files have to split further to stay under 16 MB each (a build_widget + page change, already scoped).
