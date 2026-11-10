# Mechanistic leakage: China gets US *inputs*, not US *capability*

**This supersedes the rope/floor results** (`WATER_SKIER.md`, `RDCAP.md`, the `race.py` channels). Those set China's *capability* to "what the US had L months ago." That's the water-skier metaphor implemented literally, and it bypasses the AIFM. Keep them only as "what the metaphor implies if taken literally."

Code: `china_inputs.py` (`simulate2`). Mainline = AIFM median parameters.

## What China can get, and where it enters the AIFM

| Channel | AIFM entry point | Provenance |
|---|---|---|
| **US algorithms** | Research stock: China gains `f` × every OOM of US software progress, plus Plan A's boost on its own research, `(RS_US/RS_US,2026)^f`. Optional implementation lag. | **[AIFM-PlanA]** mechanism (`sim.py:integrate_covert`, via `progress_rate_at_time(boost, stolen_rs_growth_rate)`). Plan A's elicited `frac_stolen` median = 0.67 (80% CI 0.36–0.90), **elicited for a covert project inside a deal, not China today**. |
| **US data** (distillation from the API, stolen internal transcripts) | The AIFM has **no data input**. Mapped to a multiplier on China's effective-compute *rate*: +δ OOMs while China's trained capability is below the teacher; China can't learn past the teacher. | **[NEW-struct; NEW-param δ, teacher, deploy lag]** |
| **Stolen weights** | (a) *held* capability = max(own, stolen); (b) **helper agents**: China's research runs at the stolen model's automation and taste, on China's own inference compute; (c) the stolen model as a distillation teacher. China's own frontier still has to be trained. | **[AIFM mechanics; NEW event timing]** |
| **Compute** | China's input series: 0.15× the US leader, −0.07 OOM/yr relative | **[NEW-param]** (Epoch-informed) |

## Calibration: which channel mixes reproduce today's ~7-month lag? (`calib2.md`)
- **Own engine alone:** the lag widens 13 → 19 months by 2029.
- **Distillation alone:** can't hold the gap either (9 → 15 months at δ = 0.5), because China's compute share is falling.
- **Plan A's 0.67 with its boost:** China closes the gap (9 → 3 months) and overtakes by takeoff. **Without the boost**, 0.67 + δ = 0.5 holds ~6 months steadily.

Calibrated worlds used below (all ~5–8 months in 2026–28):

| world | algos f | algo lag | Plan-A boost | δ (OOMs) | China lag at TED-AI, no US policy |
|---|---|---|---|---|---|
| A | 0.4 | 0 | on | 0.5 | 2 mo |
| B | 0.4 | 6 mo | on | 0.5 | 6 mo |
| C | 0.67 | 0 | off | 0.5 | 2 mo |
| D | 0.2 | 0 | on | 1.0 | 4 mo |

**The implementation lag for stolen algorithms is unidentified by today's data, but nearly sets the TED-AI lag** (f = 0.4: lag 0 → 2 months at TED-AI, 6 → 8, 12 → 13; `e1_lag.md`). That's the single most load-bearing new parameter.

## Which channel matters (no US policy; `e1_channels.md`)

| China gets… | China TED-AI | lag @TED-AI |
|---|---|---|
| own engine only | 2034.35 | 52 mo |
| + US algorithms (f = 0.4) | 2030.19 | **2 mo** |
| + distillation only (δ = 0.5) | 2033.38 | 41 mo |
| + stolen transcripts only (same δ) | 2033.38 | 41 mo |
| own engine + **stolen AC-level weights** (helpers) | 2033.54 | 42 mo |
| world B + stolen AC weights | 2030.13 | 2 mo (unchanged) |

- **In the AIFM, algorithms are the leak that matters.** Data is a modest multiplier. Distilling from deployed vs internal models makes no difference until China approaches the teacher.
- **Stolen helper agents are bounded by China's inference compute**, which the AIFM treats as a minor research input. For the US, cutting research inference ×0.16 costs only 2 months; the parallel-labor penalty and CES structure come from A3. So weights theft gives China the model *now*, but only modest research acceleration. That's model-specific and worth flagging.

## Pauses (`e2_pause.md`; n ≈ 5–8 months emerges from calibration)
1. **During a pause China keeps moving at near-normal speed.** Pre-takeoff, the AIFM's progress rate depends on input *growth rates*, not levels, so a 0.15×-compute China is "behind" but not much "slower." Lead at pause end ≈ n − k, and China passes a US paused longer than its lead. Unlike the rope, China doesn't stall at the US's frozen level.
2. **A training-only pause while compute keeps getting built ≈ a no-op** for both timelines. A 12-month 2027 pause delays US TED-AI by ~3 weeks, because capability is dominated by the latest, largest runs. **Only pauses that slow input growth slow anything** (no overhang: 12 months → +10 months).
3. **2027 pauses of ≤12 months move China's TED-AI lag by ≤3 months** in every world (most by ≤1).
4. **Pausing at AC for 24 months hands China the TED-AI race** in worlds A and B (China first by 3–9 months, depending on pause type), where China can take off on stolen algorithms plus its own compute. In worlds C and D the US still gets there 1–2 months first.
5. **Weights stolen at pause start** mostly add transient *held* capability (China ahead during the pause). Lasting effects at TED-AI are ≤1–2 months in every world.

## R&D-share mandate (≤10% of compute on R&D from 2027; `e3_rdcap.md`)

| world | China compute | China lag at TED-AI: 62% / 25% / 10% |
|---|---|---|
| A | 0.15×, falling | 2 / −1 / **−8** |
| B | 0.15×, falling | 6 / 3 / **−6** |
| C | 0.15×, falling | 2 / 2 / **0** |
| D | 0.15×, falling | 4 / 3 / **1** |
| own engine only | 0.15×, falling | 52 / 40 / **24** |
| A | 0.30×, flat | −2 / −11 / **−24** |

**The mandate hands China the race in leaky worlds**, the opposite of the rope result. With US algorithms leaking, China's main handicap is compute, and capping US compute (not China's) erases the advantage. It's **safer against a non-leaky China**, where the US's algorithmic lead still counts.

## The unifying picture
- **With algorithms and data leaking, the race reduces mostly to compute at takeoff.**
- US policies that cut US compute-at-takeoff relative to China's hand over the lead: long no-overhang pauses, R&D mandates, long pauses right at AC. Policies that only shift *when* the US trains mostly don't.
- **Closing the algorithm leak** (security; the implementation lag) is what makes the US's lead robust to slowing down. It turns "we must race" into "we can afford to slow."
- The metaphor gets the mechanism wrong: China isn't towed by our boat. It borrows our charts and engine designs, and brings its own fuel.

## Biggest caveats
- **`f`, the algo lag, and the boost term:** calibrated jointly to one number, not separately identified.
- **Data mapped onto effective compute:** the AIFM has no data input.
- **Passive China.**
- **Helper agents bounded by inference compute:** that's AIFM-structural.
- **Mainline parameters only so far:** the v2 Monte Carlo over AIFM draws hasn't been run yet.
