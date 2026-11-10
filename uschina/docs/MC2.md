# Lags with 80% intervals (mechanistic model, joint Monte Carlo)

Figures: `fig_mc2_lag.png` (lag at TED-AI, by policy), `fig_mc2_lead.png` (lead over time). Code: `mc2.py`, `fig_mc2.py`. Data: `mc2.json`.

## Where the intervals come from
1. **AIFM takeoff uncertainty [AIFM]:** parameter draws from the Plan A default model config (`model_uncertain_thomas.yaml` → `sampling_config_daniel.yaml`), using the repo's own sampler and correlation calibration.
2. **Leak and China uncertainty [NEW]:** wide priors on
   - algo-theft fraction f ~ U(0, 0.9), via Plan A's mechanism;
   - algo implementation lag ~ U(0, 12 mo);
   - Plan A boost term on/off, 50/50;
   - distillation δ ~ U(0, 1) OOM;
   - China compute ~ lognormal, 80% CI 0.075–0.30× the US leader;
   - China compute trend ~ U(−0.12, 0) OOM/yr.
3. **Calibration (rejection ABC):** a draw is kept only if its no-policy US lead is 4–12 months in *both* 2027 and 2028 (Epoch ECI: ~7 months on average, range 4–14).

**Sample:** 160 draws → 118 accepted.
- 29 excluded: no AC/TED-AI before 2045. This biases the sample against slow timelines.
- 9 excluded: AIFM calibration errors.
- 3 excluded: AC outside 2027.2–2042.

**What today's gap pins down** (accepted-sample 10/50/90%): f 0.10 / 0.42 / 0.76; algo lag 1 / 7 / 11 mo; δ 0.07 / 0.41 / 0.86. The present-day gap barely constrains the leak parameters, which is why the intervals are wide.

## China's lag at TED-AI (months; median [10%, 90%])
| policy | lag | P(China first) | US lead at US TED-AI, progress-yrs |
|---|---|---|---|
| no US policy | 10 [1, 46] | 8% | 1.9 [0.1, 4.4] |
| pause 12 mo in 2027, chips keep coming | 9 [1, 46] | 8% | 1.8 [0.1, 4.3] |
| pause 12 mo in 2027, buildout paused too | 6 [−5, 37] | 18% | 1.0 [−2.3, 3.5] |
| pause 12 mo at US AC | 6 [−5, 45] | 22% | 1.3 [−9.8, 3.8] |
| pause 24 mo at US AC | 0 [−17, 41] | 50% | 0.1 [−34.9, 3.2] |
| R&D ≤ 25% of compute | 5 [−12, 26] | 17% | 0.9 [−2.4, 3.3] |
| R&D ≤ 10% of compute | 1 [−26, 13] | 43% | 0.2 [−10.8, 2.3] |
| algo leak closed, no policy | 33 [15, 86] | 0% | 3.2 [1.6, 5.9] |
| algo leak closed + pause 24 mo at AC | 19 [−2, 81] | 13% | 2.5 [−1.3, 5.4] |
| algo leak closed + R&D ≤ 10% | 10 [3, 44] | 7% | 1.2 [0.2, 3.9] |

**Censoring:** China never reaching TED-AI by 2045 is counted at the 2045 bound, so those lags are lower bounds. That applies to 2–6 samples per row, and 15–21 in the leak-closed rows.

## Read
- **Every policy's 80% interval is wide and most straddle zero.** The leak parameters matter as much as the policy.
- **The ordering is robust:**
  - a training pause with continued buildout ≈ no policy;
  - long pauses at AC and deep R&D caps are the risky ones (P(China first) 43–50%);
  - **closing the algorithm leak dominates**: it alone takes the median lag from 10 → 33 months and P(China first) from 8% → 0%.
- **With the leak closed**, a 24-month pause at AC still leaves a 19-month median lag, though P(China first) rises to 13%. A 10% R&D cap goes back to roughly today's no-policy picture (10-month median lag, 7% P(China first)).
- **Even with no US policy, China gets to TED-AI first in 8% of calibrated samples:** high f with the Plan A boost and a fast takeoff.

## Is the algorithm leak really that big? (robustness, `decomp.md`, `prior_sens.md`)
**Mostly yes, for AIFM-structural reasons. But the scary tails come from hyperparameters I or Plan A chose.**

**Why it's structurally big:**
- **The AIFM's takeoff is a software explosion.** Software is 73% of effective-compute-rate growth from 2026 to AC, and **95% from AC to TED-AI** (mainline). **[AIFM]**
- **Algorithm theft is the only channel that scales with that explosion:**
  - distillation is capped at the teacher, the deployed US model;
  - stolen weights give one snapshot, plus helper agents bounded by China's inference compute;
  - China's own research is starved for experiment compute. **[AIFM research production function]**

**What's driving the tails (same 118 samples, no US policy):**

| variant | lag @TED-AI | P(China first) |
|---|---|---|
| as calibrated | 10 [1, 46] | 8% |
| Plan A boost term off | 13 [7, 52] | 1% |
| f halved | 15 [7, 68] | 0% |
| algo lag +12 mo | 15 [3, 47] | 4% |
| f = 0 | 33 [15, 86] | 0% |
| f = 0, China shifts to distillation (δ + 0.5) | 24 [9, 71] | 0% |

The boost term (China's own research × (US research-stock growth)^f) produces essentially all of the China-first cases.

**Prior sensitivity (rerun calibration + policies):**

| prior | no policy | pause 24 mo at AC | R&D ≤ 10% | f = 0 |
|---|---|---|---|---|
| original f~U(0, .9), δ~U(0, 1) | 10 · 8% | 0 · 50% | 1 · 43% | 33 · 0% |
| wide δ~U(0, 2) | 9 · 7% | 1 · 43% | 3 · 38% | 35 · 0% |
| skeptical f~U(0, .3), δ~U(0, 2) | 13 · 1% | 6 · 34% | 3 · 22% | 31 · 0% |

(median lag in months · P(China first))

The skeptical prior is accepted by the calibration just as often (89/120 each). **Today's gap cannot distinguish "China copies our algorithms" from "China distills our models."**

**Untested structural choice that could shrink the effect:** absorptive capacity. Stolen algorithmic gains currently don't depend on China's own experiment compute, i.e. its ability to replicate, tune and scale them.
