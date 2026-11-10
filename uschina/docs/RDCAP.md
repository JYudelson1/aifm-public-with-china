> **Superseded (see `MECHANISTIC.md`).** This file's leak channels are *floors on China's capability* ("China ≥ what the US had L months ago"), i.e. a literal rope that bypasses the AIFM's input→capability mechanics. Keep it only as "what the water-skier metaphor implies if taken literally."

# Pacing an input: "US labs must spend ≥90% of compute on customer inference, ≤10% on R&D"

## How it maps onto the AIFM
- **What the input file already says.** The AIFM input file has `total_ai_company_H100e`, documented as the leading lab's R&D compute (research inference + experiments + training) **plus commercial serving**. The core ODE never reads it.
- **The baseline R&D share is flat at 62% from 2026** (38% is customer serving). Within R&D the mix is 81% experiments / 11% training / 8% research inference. **[AIFM: input series]**
  - Note: AIFM's `inference_H100e` is inference *for AI researchers*, not customer-facing.
- **So "≤10% on R&D" = multiply all three R&D series by 10/62 ≈ 0.16** (≈ −0.8 OOM) from the start date. Labor is untouched. Total company compute is unchanged. **[NEW-param: share, start 2027.0, step change, proportional split]**
- **Not modeled:**
  - Revenue from the extra serving buying more compute. AIFM inputs are exogenous.
  - More deployment → more distillation surface.
  - China facing any similar rule.

## US alone (mandate from 2027.0, AIFM mainline)
| policy | TED-AI | delay |
|---|---|---|
| baseline (62% R&D) | 2030.00 | — |
| R&D 40% / 25% / **10%** / 5% | 2030.47 / 2031.05 / **2032.34** / 2033.48 | +6 / +13 / **+28** / +42 mo |
| ×0.16 on training only | 2030.79 | +9 mo |
| ×0.16 on experiments only | 2031.18 | +14 mo |
| ×0.16 on research inference only | 2030.13 | +2 mo |

Experiments are the binding input in the AIFM. Research inference barely matters there, which is a model-specific result (parallel-labor penalty and CES structure; A3).

## Against China (China starts 7 months behind; deterministic, no random weights theft)
**China's lag at TED-AI, months** (negative = China first):

| China regime | 62% | 25% | **10%** | 5% |
|---|---|---|---|---|
| own engine | 52 | 40 | **24** | 10 |
| rope 7 mo (towed) | 7 | 7 | **7** | 7 |
| rope 7 mo, generous jumps | 7 | 7 | **2** | −12 |
| calibrated leaky (SL2), generous | 4 | 4 | **5** | 0 |
| hardened (SL5 + restricted) | 16 | 16 | **17** | 5 |

## Read
1. **A slowed boat is not a stopped boat.**
   - **Towed China:** the US slows and China slows with it, because the rope delivers *slower* progress, and there's no pause for China to coast up during. So it's a global 28-month slowdown at **zero** lead cost in months. Only the capability gap shrinks (2.0 → 1.6 progress-years), because a slower US covers fewer OOMs per month.
   - **Contrast with a pause**, where China coasts up the rope during the stop.
2. **Own-engine China has a fixed timeline** (TED-AI 2034.35 in the mainline: it ignores US policy). The mandate is safe exactly as long as it doesn't push the US past China's independent date.
3. **The safety condition is roughly "capped US R&D compute > China's R&D compute," adjusted for head start and trend.** At 10%, US R&D compute ≈ 0.16× baseline, roughly China's 0.15×. China reaches TED-AI first under a 10% mandate when:
   - own engine and China's compute ≥0.3× with no relative decline, or ≥0.6× even while declining;
   - towed, generous jumps, and China ≥0.15× with no relative decline.

   → **Export controls are close to a precondition for this lever.** Full grid in `rdcap_sens.md`.
4. **Where this lever has the edge over a pause:** it's steady, it doesn't create the AC-threshold "coast-up" danger, and it keeps compute stock intact for later. **Its blind spot:** it's exactly the policy most exposed to China's *own* compute growth.
