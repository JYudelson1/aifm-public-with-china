> **Superseded (see `MECHANISTIC.md`).** This file's leak channels are *floors on China's capability* ("China ≥ what the US had L months ago"), i.e. a literal rope that bypasses the AIFM's input→capability mechanics. Keep it only as "what the water-skier metaphor implies if taken literally."

# The water-skier question: n-month lead, k-month pause

> "China is a water skier behind our boat. Slow down and they catch up."

Question: the US has an **n-month lead** and pauses for **k months**. How big is the lead afterwards?

**Answer in one line:** it depends almost entirely on *how* China keeps up.
- **If China is towed** (it gets what the US had n months ago, e.g. by distillation), a pause shrinks the lead month-for-month *temporarily*, and the lead returns to n afterwards. The lead at TED-AI is unchanged.
- **If China runs on its own engine**, a pause transfers lead to China more durably, but less than month-for-month, because China's engine is slower.
- **Exception:** pausing right *at the edge of takeoff* (AC) for longer than your lead lets China ride the rope up to the frozen US's AC-level model and start its *own* takeoff. That's where China reaching TED-AI first stops being negligible (16–59% of parameter draws, depending on assumptions).

Mainline = AIFM median parameters. Uncertainty = 74 draws from the AIFM's own sampling distribution.
Every assumption is tagged by provenance in `ASSUMPTIONS.md`.

## Setup
- At the pause date (**2027.0** or **when the US reaches AC**), China's state is set to the US reference state from exactly **n** months earlier. **[NEW-struct N6]**
- The US then stops frontier training for **k** months. Research continues and chips keep being built (overhang), unless stated otherwise. **[NEW-struct N8]**
- Counterfactual: the same start, with no pause.
- How China moves, in four regimes **[NEW-struct N3–N5, NEW-param P5–P9]**:
  - **own engine**: no leaks; China runs the AIFM ODE on 0.15× US compute and 0.5× labor;
  - **rope**: own engine + perfect distillation; China gets exactly the US's capability from n months ago;
  - **lossy rope**: own engine + distillation lag n/2, student 0.5 OOM below teacher;
  - **rope + algos**: rope + algorithmic secrets leaked with the same lag.

  Each regime is run in both jump modes (N9).

## Three units of "lead" (they disagree, and the disagreement is the point)
1. **Months (US active time):** how long ago the US, not counting paused time, had China's current capability. **[NEW-struct N7]**
2. **OOMs** of effective compute: the AIFM's native capability scale. **[AIFM A1]**
3. **2026-equivalent progress-years** = OOM gap ÷ the AIFM's 2026 progress rate (1.53 OOM/yr). **[AIFM A8]** This is the "0.25 years near TED-AI = many years today" unit. Pausing at AC with a 6-month rope: a year after resuming, the lead is still "6 months", but that's **~9–13 progress-years**.

## Mainline results (AIFM median parameters)

**Lead at the end of the pause (months).** "CN" = China is ahead of the paused US.

| | k = 3 | k = 6 | k = 12 | k = 24 |
|---|---|---|---|---|
| **rope**, n = 6 | 3 | 0 | CN | CN |
| **rope**, n = 12 | 9 | 6 | 0 | CN |
| **own engine**, n = 6 (2027) | 5 | 3 | 0 | CN |
| **own engine**, n = 12 (2027) | 10 | 8 | 3 | CN |
| **own engine**, n = 12 (at AC) | 11 | 9 | 6 | 1 |

Rope: lead at pause end ≈ n − k (to within ~0.5 mo of discretization), at both timings. Own engine: China closes ~0.45–0.75 months of lead per pause month.

**China's lag when it reaches TED-AI (months after the US).**

| | no pause | k = 6 | k = 12 | k = 24 |
|---|---|---|---|---|
| rope, n = 12 (pause in 2027) | 12 | 12 | 12 | 12 |
| rope, n = 12 (pause at AC) | 12 | 12 | 12 | 12 |
| rope + algos, generous jump, n = 12 (at AC) | 12 | 12 | 12 | **2** |
| own engine, n = 3 (at AC) | 26 | 24 | 20 | 10 |
| own engine, n = 12 (at AC) | beyond horizon (>2.5 yr) | beyond horizon | 30 | 20 |

**Lead one year after resuming (2026-progress-years), n = 12, pause in 2027.** This is where **overhang** dominates:

| | k = 6 | k = 12 | k = 24 | no pause |
|---|---|---|---|---|
| rope, overhang | 1.42 | 1.72 | 2.37 | 1.1–2.7* |
| rope, **no overhang** | 1.07 | 0.94 | 0.54 | 1.1–2.7* |
| own engine, overhang | 1.55 | 1.77 | 2.39 | 1.6–3.9* |
| own engine, **no overhang** | 1.21 | 0.99 | 0.56 | 1.6–3.9* |

\*The no-pause value is taken at the same calendar date, so it rises with k.

With overhang, the resuming US sprints on stockpiled compute and algorithms, and the capability gap mostly recovers, or even *grows*. Without overhang, the pause costs real capability lead. *A pause that actually slows the world is the one that costs lead; a pause that just delays a training run barely does.*

## Under AIFM parameter uncertainty (74 draws from `model_uncertain_thomas.yaml`)
Draws used: AC 10/50/90% = 2027.6 / 2028.7 / 2036.0; AC → TED-AI = 0.07 / 0.58 / 4.8 yr.

Excluded draws (26):
- 9 had no TED-AI milestone;
- 8 never reach AC;
- 5 hit model calibration errors;
- 2 reach AC before 2027.2;
- 2 reach AC after 2042.

**P(China reaches TED-AI first):**

| | n=6, k=6 | n=6, k=12 | n=12, k=12 | n=12, k=24 |
|---|---|---|---|---|
| pause 2027, any regime | 0% | 0% | 0% | 0–4% |
| pause at AC, rope | 0% | 16% | 0% | 35% |
| pause at AC, rope + algos (generous) | 0% | 30% | 0% | 59% |
| pause at AC, own engine | 0% | 0% | 0% | 16% |

## Distillation effectiveness (`distill_sweep.md`)
New parameters, none from the AIFM: deploy lag **D**, distillation time **L**, shortfall **d** (OOMs below the teacher).
- Steady-state lead before takeoff ≈ D + L + d ÷ (US speed). In 2027, 1 OOM of shortfall ≈ 5–8 months of lead.
- At TED-AI, the US moves so fast that the shortfall is worth ~1 month, so China's TED-AI lag ≈ D + L.
- **Implication:** making distillation lossier buys lead now; making it *slower* (deploy later, harder to copy fast) buys lead at takeoff.
- A pause doesn't change the TED-AI lag in any distillation setting.

## What this says about the metaphor
- **The water-skier metaphor, taken literally, argues against "we must go faster."** A towed skier stays one rope-length behind *whatever the boat's speed*. Going faster doesn't lengthen the rope in months; it only means each month covers more OOMs, and the rope delivers those OOMs to China too. Stopping briefly lets the skier coast up, then they fall back to rope length once the boat restarts.
- **What lengthens the rope:** security, deployment lag, and anti-distillation.
- **The real danger isn't the general slowdown, it's the specific moment.** Pausing at the threshold where a towed China receives a model good enough to drive its *own* takeoff (≈AC), for longer than your rope length.

## Assumptions that would most change this
1. **N4, calendar-lagged rope.** If China's copy lag were measured in "US releases" rather than calendar time, a pause would cut off the tow entirely. That would make pausing *more* attractive than shown here.
2. **N3, max-of-channels.** If channels add, the rope is shorter than any single channel suggests.
3. **N9, jump mode.** Generous jumps let a towed China take off on its own sooner.
4. **N2, passive China.** No matched pause, no crash compute build-out.
5. **A6/A7.** AIFM takeoff speed: fast takeoffs make the AC-threshold danger sharper.
