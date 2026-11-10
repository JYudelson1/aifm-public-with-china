# Red team: are the pause-friendly results motivated?

**Why this exists.** The user worried that parameter choices were confirming their prior that US pauses or slowdowns wouldn't burn much lead. Several of my defaults did tilt that way, so I wrote down a red-team assumption set **before running it**. It is designed to make pauses costlier, and it runs on the same 118 calibrated worlds, with deployment capped at AC in every run.

| Assumption | Baseline | Red team |
|---|---|---|
| Chip buildout during a pause | continues fully (100% overhang) | continues at U(0, 50%): a mandated pause cuts capex |
| China during a US pause | passive | +U(0, 0.5) OOM/yr extra compute while the US is paused (kept afterwards) |
| China compute trend | as calibrated (declining) | + U(0, 0.1) OOM/yr from 2028: export controls erode |
| Security ramp / effectiveness / un-closable floor | 1–3 yr / 50–95% / 0.1–0.4 | 2–5 yr / 30–80% / 0.2–0.5 |
| Security extra delay / distillation quality / data cut / cost | 3–12 mo / 0.5–0.9 / 50–95% / 0–10% | 1–6 mo / 0.7–1.0 / 30–80% / 5–20% |

None of these switch on before 2028, so the calibration to today's gap is unchanged.

## Results (China lag at TED-AI, median [10, 90] months · P(China first))
| scenario | baseline assumptions | red-team assumptions |
|---|---|---|
| no policy | 5 [-19, 28] · **18%** | 5 [-26, 21] · **22%** |
| pause 12 mo in 2027 (training) | 5 [-19, 27] · **19%** | 2 [-35, 11] · **43%** |
| pause 12 mo in 2027 (full R&D) | 5 [-19, 25] · **18%** | 1 [-35, 11] · **46%** |
| pause 24 mo at AC (training) | -5 [-24, 16] · **58%** | -13 [-52, 4] · **81%** |
| pause 24 mo at AC (full R&D) | 0 [-25, 14] · **50%** | -13 [-51, 4] · **83%** |
| R&D ≤ 10% of compute | -1 [-38, 11] · **54%** | -3 [-47, 7] · **60%** |
| harden | 18 [9, 64] · **3%** | 9 [-1, 30] · **11%** |
| harden + lead-burn at AC (training) | 14 [5, 47] · **3%** · pause 15 [5, 36] mo | 6 [-8, 15] · **18%** · pause 8 [2, 18] mo |
| harden + lead-burn at AC (full R&D) | 14 [6, 45] · **3%** · pause 16 [5, 36] mo | 6 [-7, 12] · **17%** · pause 8 [2, 21] mo |

## Which red-team assumption matters? One component at a time
| one red-team component on (others at baseline) | China lag @TED-AI | P(China first) | pause bought |
|---|---|---|---|
| no policy | erosion only | 5 [-26, 21] | 22% | — |
| pause 12 mo 2027 | reduced overhang only | 5 [-20, 22] | 23% | — |
| pause 12 mo 2027 | China surge only | 4 [-25, 19] | 26% | — |
| pause 12 mo 2027 | erosion only | 4 [-26, 21] | 23% | — |
| harden + lead-burn | reduced overhang only | 13 [5, 45] | 3% | 15 mo |
| harden + lead-burn | China surge only | 10 [4, 29] | 3% | 13 mo |
| harden + lead-burn | erosion only | 12 [4, 34] | 7% | 13 mo |
| harden + lead-burn | pessimistic security only | 10 [2, 37] | 6% | 10 mo |

## Read
1. **"Early pauses are nearly free" is fragile.** It holds under baseline assumptions (19% vs 18% with no policy). Under the red team, a 12-month 2027 pause takes P(China first) to **43%**, against 22% with no policy.
2. **The fragility comes from an interaction, not one assumption.** Each red-team component alone moves the 2027 pause by only 4–7 points. Together they move it by 24. The bad case needs *both*:
   - the pause permanently sets the US back, because the buildout slowed too;
   - China speeds up while the US waits.

   That's the empirical and political crux to argue in the post.
3. **"Harden, then spend the lead at AC" survives, but weaker.** It buys 8 months of AC pause instead of 15, at 17–18% P(China first) instead of 3%. Pessimistic security alone halves its value; China's reaction and export-control erosion take more.
4. **Long pauses at AC look bad under both sets** (58% → 81–83%), as does the 10% R&D cap (54% → 60%). Those conclusions never depended on the friendly defaults.
5. **Whether research continues during a pause (training-only vs full R&D) matters little** in either set.
6. **Neither column is the truth.** The baseline is my best guess, and its convenient defaults line up with the user's prior. The red team is deliberately adversarial. The honest summary for the post shows both, names the crux in point 2, and notes the structural pro-pause tilt we can't remove: AIFM capability is dominated by the latest compute, and compute is exogenous, with no revenue feedback or path dependence.
