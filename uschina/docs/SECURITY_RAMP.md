# Rate-based security ramp (explorer)

Used by the explorer runs (`viz_grid.py`, `viz_mc.py`). The mainline Monte Carlo security results (`mc4.py`, `mc_security.py`) use their own per-world linear ramps and are not affected.

## The model

Security level h goes from 0 (very little, i.e. current security) to 1 (the full partial or strong package; end states in `viz_grid.SEC_END`). Its speed is:

    dh/dt = (1 / base)  ×  AI boost  ×  speed-up (only while the US is paused or under an R&D cap)

| piece | setting | rationale |
|---|---|---|
| base (human-only years, none → full) | partial **2 yr**, strong **4 yr** | Judgment: at human-only rates, strong security by 2029 is unlikely |
| AI boost | **min(5, √uplift)**, where uplift = AIFM's AI software-R&D speedup (`ai_sw_progress_mult_ref_present_day`) at the US's *current* capability | Ties the speed to the AI R&D speedup the model already tracks. It's a function of capability, so it freezes during a pause. √ = half the elasticity of R&D: code audits, monitoring and formal verification automate, but SCIFs, hardware supply chain and personnel vetting barely do. The cap of 5 is for the same reason, and because uplift explodes past AC (10⁶+). |
| speed-up | **4×** while paused; **1 + 3 × (share of R&D compute removed)** under an R&D cap (2.8× at ≤25%, 3.5× at ≤10%) | Judgment: labs redirect staff and compute to security while paused. Explorer setting. |
| start | Jan 2027; or, with "only during a pause", h stays 0 until a pause or R&D cap starts | |

Uplift across 414 calibrated worlds (10th / 50th / 90th percentile): **1.06 / 1.33 / 2.52 in Jan 2027**, and **2.1 / 6.4 / 45 at US AC**.

## Calibration against three feasibility targets (414 worlds)

| (α, M) | 6-mo Jan-2027 pause → partial fully in | 6-mo Jan-2027 pause → strong fully in | 6-mo pause at AC → strong fully in |
|---|---|---|---|
| **√, 4× (chosen)** | **100%** of worlds | **2%** (median h 0.58; fast worlds 4%) | **69%** (median h 1.0) |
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

With a Jan-2027 pause, "starts at pause" and "starts Jan 2027" are the same run. Earlier explorer versions used a fixed linear ramp over Jan 2027 → Jan 2029 in every world; under this model the ramp speeds up as AI improves, so it ends earlier in fast worlds.

## Explorer controls

- **Security target:** very little (current) / partial / strong. Every level starts in Jan 2027 at the base rate × AI boost.
- **During pauses and R&D caps:** no extra effort / 4× faster (default) / only starts at a pause or cap, then 4×. Under "only", nothing happens without a pause or cap, and a Jan-2027 pause is the same as "4× faster".

**Weights theft (explorer toggle only):** h scales the theft hazard by (1 − h·e_w). Strong uses the world's drawn e_w ~ U(0.6, 0.98); partial uses 0.6 × e_w. The hazard does not depend on the US–China capability gap.

## Reproducing

`viz_grid.py`, then `VIZ_FULL_DEPLOY=public,capAC viz_mc.py` with weights theft off and on (`USCHINA_THEFT=1`), then `build_widget.py`. About 3.5 h on 4 cores; set `NPROC` to use more. `viz_mc.py` writes one file per world into a scratch folder (an interrupted run resumes) and merges them into `viz_mc.npz` / `viz_mc_theft.npz`: every world's monthly capability and lead for every setting (not in the repository; about 0.5 GB each). `security_ramp_examples.py` draws the figure above.
