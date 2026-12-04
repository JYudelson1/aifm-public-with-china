# US–China lead: v5 results

2,068 history-matched worlds (of 3,000 draws), **no weights theft (mainline since 2026-12-02; the theft-on twin is in `mc3_theft.json` and the explorer's toggle)**, Plan A boost off. Every probability carries a Monte Carlo 90% interval, unweighted (Wilson) and ECI-backtest-weighted (bootstrap). Differences are paired over the same worlds. **Intervals are sampling error only: at this sample size they're narrow, and they say nothing about whether the priors are right.** Method and assumptions: `ASSUMPTIONS.md` §8. Raw tables: `results/v5_tables.md`.

"P(China first)" is the probability China reaches TED-AI before the US (horizon 2045). "Lag" is months from US TED-AI to China TED-AI; negative means China first. Two deployment settings appear: **everything public** (mc3) and the **mainline**, where nothing above AC is deployed (mc4, security decomposition, red team).

## Headlines

1. **With no US policy, China doesn't reach TED-AI first in any world** (0 of 2,068; 90% upper bound 0.1%). China's lag at TED-AI is 7 [4, 32] months with everything public, and 13 [5, 64] in the mainline. Every leak channel (distillation, algorithm diffusion) pulls China *toward* the US frontier but not past it, so overtaking needs China's own compute-driven growth to outrun the US, and with a ~10% compute share that doesn't happen in these worlds.
2. **Because the no-policy baseline is 0%, P(China first) measures a policy's *risk*, and the lag measures the US *margin*.** Read both.
3. **Early pauses are nearly free; pauses at AC are not.** With everything public, P(China first) for a pause:

   | length | Jan 2027 | Jul 2027 | Jan 2028 | at US AC |
   |---|---|---|---|---|
   | 6 mo | 0% | 0% | 0% | 0% |
   | 12 mo | 0% | 1% [1, 2] | 2% [1, 2] | 5% [4, 6] |
   | 24 mo | 3% [2, 3] | 7% [7, 8] | 8% [7, 9] | **23% [21, 24]** |

   In the mainline, a 24-month pause at AC gives 23% if it pauses training only and 15% if it pauses all R&D. Removing the chip overhang makes no difference (12 mo at AC: 5% either way). The cost is concentrated in fast timelines: in worlds with TED-AI by 2029, 12 months at AC gives 14% and 24 months gives 60% (`LW_numbers.md` in the project files).
4. **R&D caps:** ≤ 25% of compute costs nothing on P(China first) (but delays US TED-AI by ~1 yr median); ≤ 10% gives 6% [5, 7].
5. **Security buys margin.** With everything public, idealized *full security* (f = 0, 90% distillation-data cut, +6 mo deploy delay) widens the lag from 7 [4, 32] to 23 [10, 74] months. In the mainline, the *hardening ramp* from 2027 widens it from 13 [5, 64] to 25 [12, 89]. Its cost to the US is ~0.5 months on TED-AI. Full security cuts the risk of a 24-month pause at AC from 23% to 4% [3, 5].
6. **Within security, the algorithm-leak cut does most of the work.** With no weights theft, weights protection does nothing. In the mainline, the full package delays China's TED-AI by a median of 9.0 [0, 35.9] months. The algorithm-leak cut alone gives 2.0 [0, 35.0] (it carries the tail), the extra implementation delay alone gives 3.1, and the package minus the algorithm-leak cut gives 3.8.
7. **Pausing slows China too.** During a 12-month US training pause in 2027, China's ECI slope falls to 0.68 [0.53, 0.81] of its no-policy slope (paired, same worlds), because its leak channels feed off US progress.
8. **Lead-burn pauses with hardening are safe in this model.** Harden + pause at AC while the lead exceeds 3 months gives 0%, a lag of 19 [8, 80] months, and buys a 19 [7, 36]-month pause, with US TED-AI ~1 yr later (median). Harden + a training or full R&D pause *during the ramp* costs 3%.

## Calibration notes

- The history match reproduces the observed lead's level (≈5 mo in 2024–25, ≈7 mo in 2026), **in-sample by construction**, so it isn't evidence for the model. It does **not** reproduce the early-2025 dip (observed 3.5–4.3 mo at 2025.0–2025.25; model 5.9–6.1).
- The 2024 starting gap is pushed to the low end of its prior (median 3.5 mo vs prior 6.9), and China's 2026 compute share up (median 9.9% vs prior 5.9%). The leak parameters (f, S0, lags) barely move from their priors: **the data don't identify which channel does the work.**
- Going forward the no-policy public lead stays ~7 months at the median, with a widening range (2029: 6.8 [0.8, 10.4]).
- ECI-backtest weights are near-uniform (effective sample size 1,746 of 2,068), so weighted and unweighted results agree.

## Red team

The red team (`docs/REDTEAM.md`) combines four pessimistic assumptions: security erosion, a smaller chip overhang, a Chinese compute surge while the US pauses, and weaker security. It uses the same 2,068 worlds, with mainline deployment and no weights theft.

- **It more than doubles the cost of long pauses at AC** (24 mo, training: 23% → 55%; full R&D: 15% → 58%) and **makes early pauses costly** (12 mo in 2027: 0% → 6–8%, mostly in slow-timeline worlds). R&D ≤ 10%: 7% → 21%.
- **Hardening still holds P(China first) at 0%**, but its margin shrinks (lag 25 → 16 months), and a lead-burn pause buys a bit over half as long (19–21 → 11–12 months) at 1–3%.
- **No single red-team component does anything alone** (every one-at-a-time row is 0%). The damage comes from the combination.

n = 2068 worlds (deploy cap at AC in all runs). China lag at TED-AI, months: median [10, 90] · P(China first); lead-burn: months of pause bought.

| scenario | baseline assumptions | red-team assumptions |
|---|---|---|
| no policy | 13 [5, 64] · **0%** | 11 [5, 46] · **0%** |
| pause 12 mo in 2027 (training) | 12 [5, 64] · **0%** | 6 [2, 28] · **6%** |
| pause 12 mo in 2027 (full R&D) | 11 [5, 63] · **0%** | 6 [1, 28] · **8%** |
| pause 24 mo at AC (training) | 7 [-9, 60] · **23%** | -2 [-13, 17] · **55%** |
| pause 24 mo at AC (full R&D) | 7 [-4, 56] · **15%** | -2 [-14, 14] · **58%** |
| R&D ≤ 10% of compute | 6 [2, 34] · **7%** | 5 [-7, 17] · **21%** |
| harden | 25 [12, 89] · **0%** | 16 [7, 57] · **0%** |
| harden + lead-burn at AC (training) | 19 [8, 80] · **0%** · pause 19 [7, 36] mo | 10 [5, 32] · **1%** · pause 11 [5, 28] mo |
| harden + lead-burn at AC (full R&D) | 18 [9, 77] · **0%** · pause 21 [7, 36] mo | 9 [4, 28] · **3%** · pause 12 [5, 32] mo |

One component at a time:

| one red-team component on (others at baseline) | China lag @TED-AI | P(China first) | pause bought |
|---|---|---|---|
| no policy | erosion only | 11 [5, 46] | 0% | — |
| pause 12 mo 2027 | reduced overhang only | 11 [4, 56] | 0% | — |
| pause 12 mo 2027 | China surge only | 9 [4, 53] | 0% | — |
| pause 12 mo 2027 | erosion only | 11 [5, 46] | 0% | — |
| harden + lead-burn | reduced overhang only | 19 [9, 72] | 0% | 19 mo |
| harden + lead-burn | China surge only | 15 [7, 59] | 0% | 15 mo |
| harden + lead-burn | erosion only | 16 [8, 58] | 0% | 17 mo |
| harden + lead-burn | pessimistic security only | 14 [6, 72] | 0% | 14 mo |

## Counterfactual history (2024 → now)

**In-sample:** this is the calibration window, so the "as calibrated" row matches the observed lead by construction. The counterfactual rows say how much of China's position the history match attributes to each channel, **given the priors**: without distillation and algorithm diffusion since 2024, the US lead today would be about 17 months instead of 7.

n = 2068 calibrated worlds, each starting 2024.0. US public lead over China (months), median [10, 90]:

| history since 2024 | 2025.0 | 2026.0 | **2026.9 (now)** |
|---|---|---|---|
| as calibrated (all channels) | 6 [5, 6] | 7 [6, 8] | **7 [6, 8]** |
| no distillation since 2024 | 9 [7, 11] | 10 [8, 13] | **11 [9, 15]** |
| no algorithm diffusion since 2024 | 7 [6, 8] | 9 [7, 12] | **10 [8, 14]** |
| neither | 11 [8, 13] | 14 [11, 18] | **17 [13, 22]** |

## Caveats

- Intervals cover Monte Carlo sampling only, not prior or structural uncertainty.
- Leak-channel priors are judgment calls that the history match only partly constrains.
- AIFM structure: capability is cumulative effective compute dominated by recent runs, and compute is exogenous (no revenue feedback). This tilts toward pauses being cheap.
- No weights theft in the mainline; with theft on, the costly cells rise by a few points (e.g. 24 mo at AC: 23% → 26%), see `LW_numbers.md` in the project files.
- Unilateral US policy only. China never pauses, and responds only in the red team.

## Full tables

All probabilities: unweighted, with a Wilson 90% interval, then ECI-backtest-weighted, with a bootstrap 90% interval. Intervals are Monte Carlo sampling error only.

### Calibration (history matching, 2024.0 → 2026.9)

- Draws: 3000; accepted: **2068**; rejected: {'calibration rejected': 91, 'AC out of range': 632, 'aifm': 209}. Median tries per accepted world: 12.
- Observed public-vs-public lead (Epoch ECI, Nov 2026 data): window 1 (2024.5–2025.75) mean **5.0 mo**; window 2 (2026.0–2026.9) mean **7.4 mo**; tolerance ±1.5 mo each.
- Per checkpoint, observed vs accepted worlds (median [10, 90]):

| checkpoint | observed | model (public basis) |
|---|---|---|
| 2024.50 | 5.2 | 5.2 [4.3, 6.3] |
| 2024.75 | 4.9 | 5.7 [4.8, 6.3] |
| 2025.00 | 4.3 | 5.9 [5.1, 6.4] |
| 2025.25 | 3.5 | 6.1 [5.3, 6.6] |
| 2025.50 | 6.5 | 6.2 [5.6, 6.8] |
| 2025.75 | 5.6 | 6.4 [5.8, 7.2] |
| 2026.00 | 8.5 | 6.6 [5.9, 7.6] |
| 2026.25 | 7.8 | 6.7 [6.0, 7.9] |
| 2026.50 | 6.7 | 6.9 [6.1, 8.1] |
| 2026.75 | 6.9 | 6.9 [6.1, 8.4] |
| 2026.90 | 7.1 | 6.9 [6.0, 8.4] |

- No-policy public lead going forward (NOT constrained; months, median [10, 90]): 2026.9: 6.9 [6.0, 8.4]; 2027.5: 7.1 [5.9, 8.9]; 2028.0: 7.4 [5.5, 9.5]; 2029.0: 7.8 [2.8, 10.9]

**Prior → posterior** (10/50/90):

| parameter | prior | posterior |
|---|---|---|
| distillation share S0 | [0.329, 0.448, 0.568] | [0.351, 0.484, 0.58] |
| algorithm leak f | [0.096, 0.505, 0.902] | [0.131, 0.471, 0.835] |
| algorithm lag (yr) | [0.199, 0.333, 0.467] | [0.201, 0.336, 0.47] |
| distillation access lag (yr) | [0.099, 0.168, 0.233] | [0.1, 0.165, 0.232] |
| US deploy lag (yr) | [0.026, 0.127, 0.223] | [0.029, 0.14, 0.227] |
| China compute share 2026 | [0.024, 0.059, 0.146] | [0.044, 0.099, 0.192] |
| China share trend (OOM/yr) | [-0.109, -0.061, -0.012] | [-0.111, -0.069, -0.016] |
| gap in 2024.0 (mo) | [2.964, 6.915, 10.933] | [2.251, 3.523, 6.048] |
| capacity-gap scale G | 30% ∞ | 46% ∞ |

ECI-backtest weights over these worlds: effective sample size 1746 of 2068.

### Policies, everything publicly deployed (mc3)

| policy | P(China first to TED-AI) | weighted | Δ vs no policy (paired) | China lag at TED-AI, mo [10, 90] | US TED-AI |
|---|---|---|---|---|---|
| no policy | 0% [-0%, 0%] | 0% [0%, 0%] | — | 7 [4, 32] | 2030.5 [2028.2, 2038.7] |
| pause 6 mo in 2027 | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 7 [4, 31] | 2030.5 [2028.2, 2038.7] |
| pause 12 mo in 2027 | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 7 [4, 31] | 2030.6 [2028.4, 2038.7] |
| pause 24 mo in 2027 | 3% [2%, 3%] | 3% [2%, 4%] | +3% [+2%, +3%] | 6 [3, 30] | 2030.7 [2029.1, 2038.7] |
| pause 12 mo in 2027, no overhang | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6 [3, 26] | 2031.4 [2028.9, 2039.3] |
| pause 6 mo at US AC | 0% [0%, 1%] | 0% [0%, 1%] | +0% [+0%, +1%] | 7 [3, 31] | 2030.7 [2028.5, 2038.8] |
| pause 12 mo at US AC | 5% [4%, 6%] | 5% [4%, 6%] | +5% [+4%, +6%] | 6 [2, 30] | 2031.0 [2028.9, 2038.9] |
| pause 24 mo at US AC | 23% [21%, 24%] | 24% [22%, 26%] | +23% [+21%, +24%] | 5 [-9, 28] | 2031.7 [2029.8, 2039.3] |
| pause 12 mo at US AC, no overhang | 5% [4%, 6%] | 5% [4%, 6%] | +5% [+4%, +6%] | 6 [2, 27] | 2031.3 [2029.0, 2039.2] |
| pause 6 mo from Jul 2027 | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 7 [4, 31] | 2030.6 [2028.3, 2038.7] |
| pause 12 mo from Jul 2027 | 1% [1%, 2%] | 1% [1%, 2%] | +1% [+1%, +2%] | 7 [3, 31] | 2030.6 [2028.6, 2038.7] |
| pause 24 mo from Jul 2027 | 7% [7%, 8%] | 8% [7%, 9%] | +7% [+6%, +8%] | 6 [2, 30] | 2030.8 [2029.5, 2038.7] |
| pause 6 mo from Jan 2028 | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 7 [4, 31] | 2030.6 [2028.5, 2038.7] |
| pause 12 mo from Jan 2028 | 2% [1%, 2%] | 2% [1%, 2%] | +2% [+1%, +2%] | 7 [3, 31] | 2030.7 [2029.0, 2038.7] |
| pause 24 mo from Jan 2028 | 8% [7%, 9%] | 9% [8%, 10%] | +8% [+7%, +9%] | 6 [2, 30] | 2031.0 [2030.0, 2038.7] |
| R&D ≤ 25% | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6 [3, 23] | 2031.5 [2028.6, 2039.7] |
| R&D ≤ 10% | 6% [5%, 7%] | 6% [5%, 7%] | +6% [+5%, +7%] | 5 [1, 16] | 2032.6 [2029.2, 2040.8] |
| counter-distillation (90% data cut) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 8 [4, 38] | 2030.5 [2028.2, 2038.7] |
| restricted deployment (+6 mo) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 11 [5, 34] | 2030.5 [2028.2, 2038.7] |
| algo leak closed (f=0) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 16 [4, 62] | 2030.5 [2028.2, 2038.7] |
| full security (f=0, 90% cut, +6 mo) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 23 [10, 74] | 2030.5 [2028.2, 2038.7] |
| full security + pause 24 mo at AC | 4% [3%, 5%] | 4% [3%, 5%] | +4% [+3%, +5%] | 16 [6, 66] | 2031.7 [2029.8, 2039.3] |
| full security + R&D ≤ 10% | 1% [1%, 2%] | 1% [1%, 2%] | +1% [+1%, +2%] | 14 [9, 44] | 2032.6 [2029.2, 2040.8] |

### China's ECI slope: last year vs a 12-month US pause in 2027

Model ECI uses the AIFM's own mapping (15 ECI points/yr for the US at mid-2026, old Epoch method). Median [10, 90] across worlds.

| | China ECI pts/yr | US ECI pts/yr | China ÷ US (same worlds) |
|---|---|---|---|
| model, last year (2025.9→2026.9; in-sample) | 14.1 [13.1, 14.9] | 14.9 [14.8, 15.0] | 0.95 [0.88, 1.00] (vs US 2026) |
| model, 2027 with no US policy | 14.5 [13.6, 17.8] | 15.5 [14.5, 27.5] | 0.97 [0.91, 1.20] (vs US 2026) |
| model, 2027 during a 12-month US training pause | 10.1 [8.4, 12.2] | 0.2 [0.2, 0.2] | 0.68 [0.56, 0.82] (vs US 2026) |
| model, 2027 during a 12-month pause, no chip overhang | 10.0 [8.3, 12.0] | 0.2 [0.2, 0.2] | 0.67 [0.56, 0.81] (vs US 2026) |
| model, 2028 (year after that pause ends) | 18.0 [15.4, 28.9] | 30.0 [26.9, 82.5] | 1.21 [1.03, 1.95] (vs US 2026) |
| model, 2028 with no US policy | 14.2 [12.6, 27.5] | 15.8 [13.3, 56.5] | 0.95 [0.85, 1.84] (vs US 2026) |

China's 2027 slope during the pause as a share of its no-policy 2027 slope (paired): 0.68 [0.53, 0.81].

### Mainline levers, nothing above AC deployed (mc4)

| scenario | P(China first) | weighted | Δ vs A (paired) | China lag at TED-AI, mo [10, 90] | US TED-AI | China TED-AI |
|---|---|---|---|---|---|---|
| A mainline (deploy cap AC), no policy | 0% [-0%, 0%] | 0% [0%, 0%] | — | 13 [5, 64] | 2030.5 [2028.2, 2038.7] | 2031.4 [2028.7, 2039.9] |
| B harden from 2027 | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 25 [12, 89] | 2030.6 [2028.2, 2038.8] | 2032.0 [2029.2, 2040.0] |
| C harden + training pause during ramp | 3% [2%, 4%] | 3% [2%, 4%] | +3% [+2%, +4%] | 23 [9, 89] | 2030.8 [2029.1, 2038.8] | 2032.2 [2029.8, 2040.0] |
| D harden + full R&D pause during ramp | 3% [2%, 3%] | 3% [2%, 4%] | +3% [+2%, +3%] | 22 [9, 88] | 2031.2 [2029.3, 2038.9] | 2032.4 [2030.1, 2040.1] |
| E lead-burn pause at AC (current security only) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 10 [4, 58] | 2031.1 [2028.5, 2039.5] | 2031.8 [2028.9, 2040.2] |
| F harden + lead-burn pause at AC | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 19 [8, 80] | 2031.7 [2028.7, 2039.8] | 2032.7 [2029.5, 2040.5] |
| G harden + training pause + lead-burn at AC | 3% [2%, 4%] | 3% [3%, 4%] | +3% [+2%, +4%] | 19 [8, 79] | 2031.6 [2029.1, 2039.8] | 2032.6 [2029.8, 2040.5] |
| H harden + full pause + lead-burn at AC | 3% [2%, 4%] | 3% [2%, 4%] | +3% [+2%, +3%] | 18 [7, 79] | 2031.9 [2029.4, 2039.8] | 2032.8 [2030.1, 2040.5] |
| F6 harden + lead-burn at AC, keep 6 mo | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 21 [11, 81] | 2031.3 [2028.4, 2039.8] | 2032.4 [2029.3, 2040.5] |
| F0 harden + lead-burn at AC, keep 0 mo | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 17 [3, 78] | 2032.2 [2029.1, 2039.8] | 2032.9 [2029.6, 2040.5] |

### Which part of security does the work? (one component at a time, same worlds)

Each row switches on ONE part of the hardening package (others neutral), using each world's own draws. "China TED-AI delay" and "US TED-AI delay" are paired medians vs very little (current) security, in months.


**Nothing above AC deployed (mainline)**

| variant | P(China first) | weighted | Δ vs very little (current) security (paired) | China TED-AI delay, mo [10, 90] | US TED-AI delay, mo | mean thefts |
|---|---|---|---|---|---|---|
| very little (current) security | 0% [-0%, 0%] | 0% [0%, 0%] | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.00 |
| full package | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 9.0 [0.0, 35.9] | 0.5 [0.0, 1.7] | 0.00 |
| algorithm-leak cut only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 2.0 [0.0, 35.0] | 0.0 [0.0, 0.0] | 0.00 |
| extra implementation delay only | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 3.1 [-0.5, 8.6] | 0.0 [0.0, 0.0] | 0.00 |
| distillation quality only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.0] | 0.00 |
| harvested-data cut only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.0] | 0.00 |
| weights protection only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.00 |
| cost only (no benefits) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.2 [0.0, 1.1] | 0.5 [0.0, 1.7] | 0.00 |
| full package minus algorithm-leak cut | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 3.8 [0.0, 9.4] | 0.5 [0.0, 1.7] | 0.00 |
| full package without its cost | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 8.5 [0.0, 35.7] | 0.0 [0.0, 0.0] | 0.00 |

**Frontier publicly deployed**

| variant | P(China first) | weighted | Δ vs very little (current) security (paired) | China TED-AI delay, mo [10, 90] | US TED-AI delay, mo | mean thefts |
|---|---|---|---|---|---|---|
| very little (current) security | 0% [-0%, 0%] | 0% [0%, 0%] | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.00 |
| full package | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6.4 [0.4, 28.3] | 0.5 [0.0, 1.7] | 0.00 |
| algorithm-leak cut only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.5 [0.0, 12.5] | 0.0 [0.0, 0.0] | 0.00 |
| extra implementation delay only | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.4 [-0.2, 3.8] | 0.0 [0.0, 0.0] | 0.00 |
| distillation quality only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.6 [0.0, 6.7] | 0.0 [0.0, 0.0] | 0.00 |
| harvested-data cut only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.4 [0.0, 3.5] | 0.0 [0.0, 0.0] | 0.00 |
| weights protection only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.00 |
| cost only (no benefits) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.4 [0.0, 1.4] | 0.5 [0.0, 1.7] | 0.00 |
| full package minus algorithm-leak cut | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 4.1 [0.4, 11.3] | 0.5 [0.0, 1.7] | 0.00 |
| full package without its cost | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6.0 [0.1, 28.0] | 0.0 [0.0, 0.0] | 0.00 |
