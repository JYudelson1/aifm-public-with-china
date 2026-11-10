# Backcast: where would China be now without distillation or algorithm diffusion?

**Method:** run each of the 118 calibrated v3 worlds (its own AIFM takeoff draw and leak parameters) from 2023.0 to 2026.
- China starts ~7 months behind (Epoch's average since 2023), with a 10-month start as a sensitivity check.
- China's own-engine starting state uses the same gap-share relation as the forward runs: own lag = held lag / (1 − S0).
- China's compute share is rolled back along each world's calibrated trend.
- History is as it happened: everything publicly deployed, no hardening, no US policy.

Code: `backcast.py`. Data: `backcast_lag7.json`, `backcast_lag10.json`.

## Start 7 months behind in 2023
| history since 2023 | 2024 | 2025 | **2026** |
|---|---|---|---|
| as calibrated (all channels) | 9 [6, 10] | 8 [5, 10] | **7 [2, 10]** |
| no distillation since 2023 | 13 [8, 16] | 10 [5, 16] | **10 [2, 16]** |
| no algorithm diffusion since 2023 | 10 [8, 12] | 11 [9, 14] | **12 [10, 16]** |
| neither | 16 [11, 19] | 17 [12, 22] | **18 [14, 24]** |

## Start 10 months behind in 2023
| history since 2023 | 2024 | 2025 | **2026** |
|---|---|---|---|
| as calibrated (all channels) | 10 [7, 12] | 8 [6, 10] | **8 [2, 11]** |
| no distillation since 2023 | 15 [11, 19] | 12 [7, 17] | **10 [2, 17]** |
| no algorithm diffusion since 2023 | 12 [9, 15] | 12 [9, 15] | **13 [10, 17]** |
| neither | 18 [12, 22] | 18 [12, 23] | **19 [14, 25]** |

## Read
1. **Out-of-sample check: passed.** The calibration only targeted the 2027–28 gap. Run from 2023, the model holds China at ~7–8 months through 2026 from either starting gap. The leak channels create a stable equilibrium gap, which matches Epoch's flat ~7 months even as China's compute share fell.
2. **Without distillation since 2023, China would be ~10 months behind today** (80% range 2–16) instead of ~7. The effect starts larger (13–15 months in 2024) and *shrinks*, because algorithm diffusion lets China's own engine catch up.
   - IFP's static model says ~13 months (vs 6.5). The Anthropic executive says 12–18 (vs 6–9).
   - Our 2024 number matches theirs. That's partly by construction: the distillation-share prior and the starting state come from the same IFP logic.
   - The decay by 2026 is the model's own claim. It rests on assumption D4: distilled capability is a *level* boost that doesn't compound into China's own training, except through better AI researchers. In reality distilled data does go into Chinese training runs, so this probably *understates* distillation's cumulative effect.
3. **Without algorithm diffusion since 2023: ~12 months** (80% range 10–16). That's smaller than I guessed beforehand (2–3+ years). Two reasons:
   - distillation still hands China a share of the gap;
   - in the AIFM, falling behind in compute *level* costs a fixed lag, not a widening one, as long as China's compute *growth rate* is similar.
4. **Without both: ~18 months** (80% range 14–24), more than double today's gap.
   - Algorithm diffusion buys ~8 months without distillation, ~5 with it.
   - Distillation buys ~6 months without algorithm diffusion, ~3 with it.
   - Together they buy ~11 months. The two channels partly substitute for each other.
5. **"No algorithm diffusion" includes papers, open weights and people moving.** It's a counterfactual size, not a reachable policy.

## Implications for the forward analysis
- **Today's 7-month gap is consistent with the model.** It needs no special pleading.
- **The model may be *under*-crediting distillation relative to IFP and Anthropic.** It treats distilled capability as non-compounding. If that's wrong, counter-distillation and deployment caps matter more than the forward runs show.
