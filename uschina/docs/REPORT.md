> **Superseded (see `MECHANISTIC.md`).** This file's leak channels are *floors on China's capability* ("China ≥ what the US had L months ago"), i.e. a literal rope that bypasses the AIFM's input→capability mechanics. Keep it only as "what the water-skier metaphor implies if taken literally."

# US–China gap under US pauses / pacing, using the AI Futures Model

**What this is:** a two-actor harness on top of the AIFM's core ODE (`progress_rate_at_time`).
The AIFM has no US–China structure. Its closest component, `plan_a_covert_proj`, models a
*bilateral* deal plus a covert blacksite, with a single algo-theft knob. So the policies, China's
inputs, and the four leak channels here are my additions. See **ASSUMPTIONS.md**: part A covers
what's inherited from the AIFM, part B covers what's new, and every row has a load rating.

Full tables: `tables.md`. Figures: `fig_gap_ooms.png`, `fig_lag_at_tedai.png`.
Reproduce: `python scenarios.py {central|slow} 40` (+ `TAG=off ... [off]-scenarios`), then `python analyze.py '' central slow`.

## Calibration check
- The US path with no policy reproduces the AIFM reference run to ≤0.03 OOM.
- With all leak channels on, the 2026–28 China lag holds at **7.1–7.9 months**, matching Epoch's ~7-month ECI average.
- With **no leaks at all**, China falls behind fast: the lag reaches 1.7 years by 2029. In this setup, today's small gap exists *because of* leakage, not because of China's own compute.


## Exactly what each condition means

All conditions run from **2026.0** to 2035 (central) or 2040 (slow) with dt = 0.01 yr. Unless a
row says otherwise, every condition uses the **default** for each item below.

### The two "worlds" (AIFM takeoff parameters)
- **central**: medians of the Plan A default model config (`model_uncertain_thomas.yaml` → `sampling_config_daniel.yaml`). For an unhardened, unpaused US: AC 2029.2, SAR 2029.7, TED-AI 2030.0, ASI 2030.1.
- **slow**: identical except `ai_research_taste_slope = 1.5` (vs median ~3). AC 2029.2, SAR 2030.3, TED-AI 2031.8, ASI 2034.6. Same pre-AC path, slower takeoff after it. I picked it as a "noticeably slower but not absurd" variant; it is not a forecaster's view.

### China (identical in every condition; never reacts to US policy)
- Inputs: the US leader's input series × **0.15** for compute (all three compute series), declining 0.07 OOM/yr relative to the US from 2026. Labor × **0.5**.
- Starting state: the US reference state from 0.58 yr earlier (≈7 months behind).
- Growth: China integrates the same AIFM ODE on its own inputs. Each step, every active leak channel then acts as a **floor**: China's state is raised to the leak level if the leak is higher.

### Leak channels (what "leaky" means)
"**Leaky**" = today-ish security (**SL2**) with a **public** frontier API. All four channels are on, at these defaults:

| channel | what China gets | default (SL2, public) |
|---|---|---|
| **algos** | US *internal* software level (research stock) from `L_algo` ago, minus `d_algo` OOM. It feeds China's training efficiency, not its capability directly. | 0.5 yr ago, −0 OOM |
| **distill** | US *deployed* capability from `L_dist` ago, minus `d_dist` OOM. "Deployed" = US internal capability from `deploy lag` ago. | deploy lag 0.25 yr; then 0.25 yr; −0.6 OOM |
| **transcripts** | US *internal* capability from `L_tx` ago, minus `d_tx` OOM (stolen internal agent traces → distillation of models that were never deployed) | 0.33 yr ago, −0.5 OOM |
| **weights** | random theft events at rate λ_w/yr, starting **2027.5**. On each event China's capability is set to the US's *current internal* capability. China's software (research stock) is unchanged. | λ_w = 1/yr |

`-no-<channel>` rows switch that one channel off entirely.

### Security levels (`SL3`, `SL4`, `SL5`; "**hardened**" = SL5 + restricted deployment)
Hardening starts at `sec_start` (default **2026.0**; "late" = **2028.5**) and phases in linearly over the ramp time. During the ramp, every channel parameter slides from its SL2 value to its target (λ_w slides in log space), and the cost slides from 0 to its full value.

| | input cost (all four US input series cut by) | ramp | λ_w (thefts/yr) | algos: lag / −OOM | transcripts: lag / −OOM |
|---|---|---|---|---|---|
| SL2 (today) | 0% | — | 1.0 | 0.5 yr / 0 | 0.33 yr / 0.5 |
| SL3 | 2% | 0.5 yr | 0.6 | 0.6 yr / 0 | 0.5 yr / 0.6 |
| SL4 | 8% | 1 yr | 0.2 | 1.0 yr / 0.3 | 1.0 yr / 0.8 |
| SL5 | 20% | 2 yr | 0.03 | 2.0 yr / 0.8 | degrades during the ramp, **closed** once fully ramped |

Security level does **not** affect distillation; deployment policy does.

### Deployment
- **public** (default): the frontier is served 0.25 yr after it's built internally; distillation lag 0.25 yr, −0.6 OOM.
- **restricted** (KYC, no frontier API, anti-distillation): served 0.75 yr after internal; distillation lag 0.5 yr, −1.2 OOM.

### Pause (P-rows)
- **Trigger**: the moment the US's *own* (policy-run) capability crosses the milestone, AC unless the row says SAR. A hardened US gets to AC a bit later (2029.43 vs 2029.23) because hardening costs 20% of its inputs.
- **`training` pause** (default): for `dur` years (1y or 2y), US capability is frozen: no frontier training, nothing new deployed. US *research continues*, so it builds a software overhang it can use when it resumes.
- **`full stop`**: capability *and* research both frozen.
- **overhang** (default on): US chips keep being built during the pause, so on resumption the US has calendar-date compute. **`no overhang`**: the US input clock stops during the pause, so its compute schedule is pushed back by `dur` permanently.
- Afterwards the US races unconstrained.
- China keeps going the whole time, and the leaks keep applying. With the US frozen, they're leaking a frozen target.

### Pacing (R-rows)
- From the trigger (US reaches AC), each step US capability is capped at **China's capability + margin** (0.5, 1, or 2 OOMs of effective compute). The US never goes *down*. If it's already more than `margin` ahead, it just stops until China closes in.
- US research continues throughout (software overhang).
- Indefinite by default. **R6** paces for 2 yr, then races.
- For scale: 1 OOM ≈ 4–8 months of US progress just before AC, but only weeks during takeoff.

### Weights theft at pause start (`+weights stolen at pause start`)
- Random thefts off. Exactly one theft, 0.01 yr after the pause begins, so China gets the US's AC-level model. *(Bug fixed: the first run timed this off the unhardened reference AC date, so in the hardened rows the theft hit ~0.2 yr before the pause.)*

### Jump modes (how a stolen or distilled capability jump propagates)
- **cumulative** (AIFM-native, default): China's `logE` jumps. Afterwards its growth is `flow / cumulative`, with the jumped-to stock in the denominator, so it must out-spend the stolen model's effective compute to improve on it.
- **offset / [off]** (generous to China): same jump, but China keeps growing at the relative rate its *own-paid* stock would give. The jump is a free base that compounds.

### Metrics
- **lag @ milestone** = China's crossing date − US crossing date. Negative = China first. If one side never crosses before the horizon, its date is set to horizon + 5 yr and the cell is starred (`*`). "neither by horizon" = neither side crossed.
- **P(CN first to TED-AI)** = share of the 40 weights-theft draws where China crosses first.
- **P(CN ever ahead)** = share of draws where China's best-ever capability exceeds the US's best-ever at any moment after 2027 (even briefly, e.g., right after a theft or mid-pause).
- **thefts/run** = mean number of weights thefts that actually raised China's capability.
- `[lo, hi]` = 10th–90th percentile across the 40 draws. With no brackets, the 10–90 spread is under 0.03 yr.

## Headline results (median lag of China behind the US at TED-AI, in years; central / slow world)

| scenario | AIFM-native (cumulative) | generous to China (offset) |
|---|---|---|
| Baseline: leaky, no pause | 0.37 / 0.51 | 0.37 / **−0.03** (China first 68%) |
| SL5 only (frontier API still open) | 0.55 / 0.72 | same |
| SL5 + restricted deployment | **1.34 / 1.70** | same (bigger spread) |
| Restricted deployment only | 0.37 / 0.51 (no effect) | — |
| Pause 1y at AC, leaky | 0.37 / 0.50 (China *passes* the frozen US mid-pause in 100% of draws) | 0.08 / −0.03 |
| Pause 2y at AC, leaky | 0.35 / 0.47 | **−0.74** / −0.01 (China first 100% / 55%) |
| Pause 1y at AC, hardened | 1.33 / 1.68 | 1.33 / 1.68 (China first 5%) |
| Pause 2y at AC, hardened | 1.31 / 1.63 | 1.31 / 1.63 (China first 12% / 5%) |
| Pause 1y hardened, **weights stolen at pause start** | 1.33 / 1.68 | **−0.43** / 0.09 (China first 100% / 0%; slow world with 0.30× China compute: −0.11, China first 100%) |
| Pace +1 OOM, hardened | 0.24 / 0.66; US TED-AI delayed **3.6 / 5.6 yr** | 0.20 / 0.66 |
| Pace +2 OOM, hardened | 0.68 / 1.24 | 0.54 / 1.14 |

## What I think the model is actually telling you

1. **Weakest link.** China's lag ≈ the lag of the *leakiest* channel. At today's security,
   stolen internal transcripts and algo diffusion set the gap. That's why restricting the API alone
   does **nothing** (identical to baseline). SL5 alone gets you from 0.37 to 0.55 years, because
   distillation becomes binding. SL5 *plus* restricted deployment gets you to 1.3–1.7 years. You
   have to close channels together; closing any one in isolation buys little.
   *(Partly structural: B11 floors take the max. If channels actually combine, leaks are worse than modeled.)*

2. **Hardening is cheap relative to what it buys.** SL5 at a 20% input cost delays US TED-AI by
   only 0.24 yr (central) / 0.35 yr (slow), while the lead grows by ~1 yr. Burning lead on
   security is strongly net-positive *under my guessed costs* (B14). Starting late (2028.5) still
   captures most of the benefit by TED-AI, but leaves a 2028.5–2030 window where weights get
   stolen ~1.6 times on average.

3. **A leaky pause hands China the lead temporarily; a hardened pause mostly doesn't.**
   - **Leaky:** China rides the leaks right up to the frozen US and passes it (gap −0.2 OOM) before the US resumes. The US then retakes the lead with its compute and software overhang.
   - **Hardened:** the lead at AC is ~3 OOMs (vs ~1.2 leaky), so a 1–2 year pause eats some of it but the US still leads after resuming.
   - **The rule of thumb:** pause duration has to be shorter than the lead you've *secured*, and "lead" only counts if it's not leaking.

4. **The whole question hinges on one crux: can China cheaply build on stolen weights?**
   - Without weights theft, the generous and AIFM-native modes agree (checked: `off_ablate.py`).
   - *Every* leadership flip in the generous mode comes from weights theft, especially a theft at the start of a pause.
   - **AIFM-native view** (capability = cumulative effective compute): a stolen model is a ceiling China can't push past without frontier-scale compute. With ~0.15× compute, a stolen AC model never lets China win.
   - **Generous view:** stolen weights are a free base, and a single theft during a hardened 1y pause gives China a 100% chance of reaching TED-AI first in the central world.
   - **Implication:** if you pause, weights security during the pause is the single most important thing. Distillation and transcripts determine *how close* China follows; weights theft determines *whether it can pass*.

5. **Pacing the frontier is a weird lever.**
   - **The lead it locks in is small.** It pins the gap at the margin (by design), which gives up the ~3 OOM natural lead hardening would have produced. A fixed OOM margin also shrinks in *time* as China accelerates: +1 OOM ≈ 0.24 yr at TED-AI in the central world.
   - **When hardened, it's effectively a global slowdown.** China, cut off from leaks, is slow, and the US frontier now moves at China's speed: US TED-AI is delayed 3.6 yr (central) / 5.6 yr (slow).
   - **When leaky, it ratchets.** China distills up toward the US, the US is allowed up to China + margin, repeat. The frontier advances anyway (US TED-AI delayed only 0.8 yr) and the lead shrinks.
   - **Net:** pacing only makes sense with hardening. What it buys is *calendar time*, not a lead.

6. **China's own compute barely matters while leaky** (0.05× vs 0.30× gives the same baseline lag). It matters when hardened, and it's decisive for pacing, because China's own speed *is* the frontier speed.

## Biggest caveats (ranked)
1. **B13, the jump crux.** I gave bounds, not an answer. The AIFM's single-scalar capability (A1) can't distinguish "has a strong model" from "has the compute and pipeline to make the next one," which is exactly the distinction that matters here.
2. **B7–B10, leak channel parameters.** These are jointly calibrated to one number (7 months), so they're not individually identified. Reasonable people could swap which channel binds.
3. **B5: China is passive.** No matched pause, no crash compute build-out, no escalation. Fine for "what does a unilateral move do," but not for strategic equilibrium.
4. **A6: fast takeoff.** In the central world AC→ASI is ~10 months, so "years of lead" are compressed. The slow world (AC→ASI ~5.4 yr) gives qualitatively the same story, with bigger numbers.
5. **Not done:** a cross-check against the repo's native `frac_stolen` algo-theft mechanism; a full Monte Carlo over AIFM parameters (only 2 worlds here); uncertainty over the leak parameters themselves.
