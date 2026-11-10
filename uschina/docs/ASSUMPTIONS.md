# Assumptions register

Provenance tags:
- **[AIFM]**: comes from the AI Futures Model core (`progress_model/`), used unchanged.
- **[AIFM-PlanA]**: a convention borrowed from the repo's `plan_a_covert_proj/` code.
- **[NEW-struct]**: a modeling *structure* I added; the AIFM has nothing like it.
- **[NEW-param]**: a number I had to pick; the AIFM has no value for it.

**Load** = how much the conclusions move if the assumption is wrong (H/M/L).

AIFM version: `AI-Futures-Project/aifm-public` @ `1c40ecd`. Harness: `race.py`.
Experiments: `scenarios.py` (policy scenarios), `nk.py` (n-month lead × k-month pause),
`distill_sweep.py` (distillation effectiveness), `nk_mc.py` (n×k under AIFM parameter uncertainty).

---

## 1. Inherited from the AIFM (unchanged)

| # | Tag | Assumption | Load |
|---|---|---|---|
| A1 | [AIFM] | **Capability is one scalar**: `logE` = log10 *cumulative* effective compute. Automation, research taste, and milestones are functions of it. | **H**: drives the "jump crux" (N9) |
| A2 | [AIFM] | `d logE/dt = 10^(EC − logE)/ln10`, `EC = TC(t) + SW`, `SW = r_software·log10(RS/RS_0)`. | H |
| A3 | [AIFM] | Research effort = CES(experiment compute, serial coding labor) × aggregate taste; AI labor = inference compute × automation(logE). | H: why China's own engine is slow with 0.15× compute even holding a stolen model |
| A4 | [AIFM] | Resource paths are exogenous input series. | M |
| A5 | [AIFM] | US = the leading project's series in `inputs/input_data.csv`. | M |
| A6 | [AIFM] | **Mainline parameters = medians of the Plan A default model config** (`model_uncertain_thomas.yaml` → `config/sampling_config_daniel.yaml`): AC 2029.2, TED-AI 2030.0, ASI 2030.1. | H |
| A7 | [AIFM] | **Takeoff uncertainty = draws from that same config's distributions and correlation matrix**, sampled with the repo's own `_sample_parameter_dict` and Gaussian-copula calibration (`nk_mc.py`). | M |
| A8 | [AIFM] | Unit for "non-wall-clock" lead: **2026-equivalent progress-years** = OOM gap ÷ `anchor_progress_rate` (the AIFM's progress rate at its ~2026 anchor; 1.53 OOM/yr in the mainline). Plan A uses the same conversion for its alignment tax. | L (it's a unit) |
| A9 | [AIFM-PlanA] | Milestone thresholds = the reference run's `logE` at each milestone, applied identically to both countries. | M |
| A10 | [AIFM-PlanA] | Pause = a hard freeze applied to a reference trajectory (Plan A's setup period freezes training; `pause_transform.py` freezes inputs). | L |

**Not used:** Plan A's own theft mechanism (`frac_stolen`, a proportional siphon of research growth). I replaced it with lag-based floors (N3), because the empirical anchor ("China is ~7 months behind") is stated as a lag.

**Deprecated:** the hand-picked "slow world" (`ai_research_taste_slope=1.5`) from the first round. A7 replaces it.

## 2. New structure

| # | Tag | Assumption | Load |
|---|---|---|---|
| N1 | [NEW-struct] | **Two actors**, each running the AIFM ODE on its own input series. | — |
| N2 | [NEW-struct] | China never reacts to US policy: no matching pause, no compute crash program, no escalation. | **H** |
| N3 | [NEW-struct] | **Leaks are floors**: each step China takes the max of its own progress and each leak channel. So the **leakiest channel sets the gap**. Real channels may *add* rather than max; if so, leaks are worse than modeled. | **H** |
| N4 | [NEW-struct] | Leaks are **calendar-lagged**: China gets what the US had L months ago, in calendar time. Consequence: during a US pause China keeps receiving pre-pause progress for L months ("coasting on the rope"). For k months after the US resumes, the rope only delivers the frozen pause-era level. | **H** for pause results |
| N5 | [NEW-struct] | Algo leaks raise China's *research stock* (training efficiency); capability leaks (distillation, transcripts, weights) raise China's `logE` directly. | M |
| N6 | [NEW-struct] | **"n-month lead" setup** (`nk.py`): at the pause date, China's state (`logE`, RS) = the US reference state from n months earlier. | M |
| N7 | [NEW-struct] | **Lead in wall-clock months** is measured in *US active time*: how long ago, excluding paused time, the US had China's current capability. Naive calendar "years behind" inflates during a pause, because the US is frozen while the clock runs. | L (it's a definition) |
| N8 | [NEW-struct] | Pause kinds: **training** (no new US frontier capability, research continues → software overhang) or **full** (research frozen too). **Overhang on**: US chips keep being built, so inputs follow the calendar. **Overhang off**: the US input clock stops for k months. | M |
| N9 | [NEW-struct] | **Jump crux**: how a leaked capability jump propagates. **cumulative** (AIFM-consistent): China's `logE` jumps and it pays full freight afterwards, because further growth is its flow ÷ the jumped-to stock. **offset** (generous to China): post-jump growth continues at the rate China's *own-paid* stock implies. Both modes are identical whenever China sits on a floor, i.e., in all present-day calibration. | **H** |
| N10 | [NEW-struct] | Pacing = cap US `logE` at China's + margin (OOMs). | H (pacing results only) |

## 3. New parameters (none exist in the AIFM)

### China
| # | Param | Value(s) | Basis | Load |
|---|---|---|---|---|
| P1 | China leading-project compute ÷ US leader's | **0.15** (swept 0.05–0.30) | Epoch: China ~5–14% of global AI compute vs US ~72–75%; the per-leading-project ratio is my guess | L when leaky; M when hardened |
| P2 | China compute trend relative to the US | −0.07 OOM/yr | Epoch: China's share of new compute fell ~16% → ~10% (2023–26) | L–M |
| P3 | China research labor ÷ US leader's | 0.5 | guess | L |
| P4 | Initial lag (policy scenarios) | 0.58 yr | Epoch ECI: ~7 months on average (range 4–14) | M |

### Leak channels
| # | Param | Values | Load |
|---|---|---|---|
| P5 | **Deploy lag D** (US internal → public) | 0 / 3 / 6 mo (sweep); 3 mo public, 9 mo restricted (scenarios) | **H** |
| P6 | **Distillation time L** (public → Chinese distilled model) | 1 / 3 / 6 mo (sweep); 3 mo (scenarios) | **H** |
| P7 | **Distillation shortfall d**: student lands d OOMs below the teacher | 0 / 0.25 / 0.5 / 1.0 OOM (sweep); 0.6 public, 1.2 restricted (scenarios) | M: worth months pre-takeoff, ~weeks at TED-AI speed |
| P8 | Transcript theft: lag / shortfall | 4 mo / 0.5 OOM at SL2 | H at SL2–4 |
| P9 | Algo leak: lag / shortfall | 6 mo / 0 at SL2 | M |
| P10 | Weights-theft rate λ_w; start date | 1/yr at SL2, from 2027.5 | **H** |
| P11 | The four channels are **jointly** tuned so the 2026–28 lag = 7–8 months. They're not separately identified: many combinations fit. | — | **H** |

### US policy
| # | Param | Values | Load |
|---|---|---|---|
| P12 | Pause length k; lead n | k = 3/6/12/24 mo, n = 3/6/12/24 mo | swept |
| P13 | Pause timing | 2027.0 ("now") or when the US reaches AC | swept |
| P14 | Security levels SL3/SL4/SL5: input cost, ramp time, λ_w, leak lags | SL5: 20% cost, 2-yr ramp, λ_w 0.03, transcripts closed | **H** (all guesses) |
| P15 | Pacing margin | 0.5 / 1 / 2 OOM | H |
| P16 | **R&D-share mandate**: US R&D compute capped at a share of total company compute; the baseline share (62%) and the R&D mix come from the AIFM input file **[AIFM]**. The cap level, 2027.0 start, step change, which series it hits, and labor untouched are **[NEW-param]**. | 40 / 25 / 10 / 5% | H |
| P17 | The mandate doesn't change total US company compute (no revenue feedback) or the distillation surface; China faces no equivalent rule. | — | M |


## 5. v2 mechanistic leakage (`china_inputs.py`). **Supersedes N3–N5 and P5–P11**
| # | Tag | Assumption | Load |
|---|---|---|---|
| M1 | [AIFM-PlanA] | **Algorithm theft** = Plan A's covert mechanism: China's research stock gains `f`·(RE_US/RS_US)·RS_cn per unit time, i.e. `f` of each US software OOM, plus a boost `(RS_US/RS_US,2026)^f` on China's own research effort. | **H** |
| M2 | [AIFM-PlanA → NEW use] | `f` values: Plan A's elicited median 0.67 (80% CI 0.36–0.90) was elicited for a covert project stealing from a transparent legal consortium. Applying it to China today is my extrapolation. Calibrated worlds use f = 0.2–0.67. | **H** |
| M3 | [NEW-param] | **Algo implementation lag** (default 0, as in Plan A; swept 0–12 mo). **Unidentified by present data, but sets the TED-AI lag.** | **H** |
| M4 | [NEW-param] | Plan A boost term on or off (on in Plan A). | M |
| M5 | [NEW-struct] | **Data/distillation** = +δ OOMs on China's effective-compute rate while China's own trained capability < teacher; can't exceed the teacher. Teacher = US deployed model (3-mo deploy lag) or internal model (stolen transcripts). The AIFM has no data input. | **H** |
| M6 | [NEW-param] | δ = 0.25–1.0 OOM (calibrated jointly with f to the ~7-month lag). | **H** |
| M7 | [AIFM mechanics, NEW timing] | **Stolen weights**: held capability = max(own, stolen); China's research effort is computed at the stolen model's automation/taste on China's own inference compute; the stolen model can serve as a distillation teacher. Own frontier still needs own training. Theft timing is a scenario choice (at US AC, SAR, 2028, or pause start). | M (the effect is small *because of* A3) |
| M9 | [NEW-struct] | **No absorptive-capacity limit**: stolen algorithmic gains don't depend on China's own experiment compute. Plausibly the biggest untested structural choice behind the algo-leak result. | **H** |
| M10 | [NEW-param] | "Algorithm leak closed" = f exactly 0, i.e. perfect algorithmic security; real security would only reduce f and add lag. | M |
| M8 | [NEW-struct] | Race metric uses China's **held** capability; own-trained is also reported. | L |


## 6. v3 gap-share distillation (`V3.md`). **Supersedes M5/M6 (flat δ)**
D1 [External: IFP] gap-share S₀ ≈ 0.5 · D2 [External: IFP] log-data rule for counter-distillation · D3 [NEW, Busbridge-grounded] capacity-gap decay G · D4 [NEW] distilled capability sets China's research automation but doesn't compound into its own frontier · D5 [NEW] security policies switch on instantly and perfectly at 2026.0 (upper bound) · D6 [NEW] benchmark capability ≈ AIFM logE. Details in `V3.md`.


## 7. Red-team assumption set (`REDTEAM.md`, `mc_redteam.py`)
These are pre-specified to make pauses costlier: reduced overhang U(0, 0.5), China compute surge during US pauses U(0, 0.5) OOM/yr, export-control erosion U(0, 0.1) OOM/yr from 2028, and pessimistic security priors. **The pause-friendly conclusions depend jointly on overhang + a passive China; see REDTEAM.md.**

## 4. Not modeled
- Detection of theft, and retaliation.
- Sabotage.
- Other countries.
- Open-weight releases by US labs (which would be an extreme distillation channel: D = 0, d ≈ 0).
- An alignment tax on the US.
- A Chinese pause or a Chinese compute surge.
- Uncertainty over the new parameters themselves: only swept, never given distributions.
