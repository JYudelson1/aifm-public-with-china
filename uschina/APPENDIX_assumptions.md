# Appendix: every modeling assumption and change relative to the base AIFM

**Scope.** This lists everything the US–China extension adds to, removes from, or changes about the AI Futures Model (AIFM). For each item: what the AIFM does, what we do, whether the number or structure is anchored to evidence or is a guess, and the code that implements it.

- **Base AIFM:** `AI-Futures-Project/aifm-public` @ `1c40ecd` (this repo's `main`).
- **Our model:** branch `uschina-gap-analysis` @ `02e096b` plus the explorer's rate-based security ramp (`2971658`), folder `uschina/`. Line numbers refer to that code. Current simulator `china_v4.py:simulate3`; calibrated worlds `mc3.py`; mainline levers `mc4.py`; red team `mc_redteam.py`; security decomposition `mc_security.py`; explorer `viz_grid.py` / `viz_mc.py`.
- **The AIFM's own code is unmodified.** `git diff main uschina-gap-analysis -- . ':!uschina'` touches only `.gitignore` and two lines of the top-level README.
- This was written from the code. Nothing was rerun. Where it disagrees with an older doc (`docs/ASSUMPTIONS.md`, `docs/V3.md`, etc.), the code wins; see §13 for the discrepancies found.

**Anchor key**

| tag | meaning |
|---|---|
| **AIFM** | taken unchanged from the AIFM core (`progress_model/`) or its sampling config |
| **AIFM-PlanA** | borrowed from the repo's Plan A covert-project module (`plan_a_covert_proj/`), then applied to a new situation |
| **Evidence** | set from an external measurement or paper (cited) |
| **Fit** | a nuisance parameter or prior narrowed by the 2024–26 history match (§4). The fit constrains *combinations*, not individual channels |
| **Guess** | a judgment call with no empirical anchor |

**Tilt** says which way the assumption pushes the post's main claim ("pausing now is much cheaper than pausing at AC / later"): **pro-pause** makes pauses look cheaper, **anti-pause** makes them look costlier, **?** means ambiguous or not checked. These are my readings of the mechanism, not measured sensitivities, unless a result is cited.

---

## 1. What we inherit from the AIFM unchanged

| # | Item | AIFM | Ours | Anchor | Code |
|---|---|---|---|---|---|
| 1.1 | Progress equations | One leading project. State = log cumulative effective compute `logE` and research stock `RS`. `d logE/dt = 10^(EC − logE)/ln10`, EC = training compute + software. Research effort = CES(experiment compute, coding labor) × taste; AI labor = inference compute × automation(logE) | **Same equations, run twice**: once for the US, once for China on its own inputs. We call the AIFM's own rate function (or a scalar re-implementation checked against it) | AIFM | `china_v4.py:38-52`, `fast_rate.py`, `fast_rate_check.py`; AIFM `progress_model/progress_rate.py:296` |
| 1.2 | Parameter uncertainty | Monte Carlo over `sampling_config_daniel.yaml` with its correlation matrix | **Same distribution and sampler**, one AIFM draw per world (seeded by world id) | AIFM | `nk_mc.py:13-24`, `mc3.py:99-104` |
| 1.3 | US inputs | The leading project's compute and labor series, `inputs/input_data.csv` | **US = that series**, unchanged with no policy. Policies modify it (§7) | AIFM | `nk.py:42-44` |
| 1.4 | Milestones | AC = progress threshold (`progress_at_aa`). TED-AI = AI research taste ≥ baseline + `ted_ai_m2b` × top-researcher SD. ASI = 2 more M2Bs | **Same definitions**, read off each world's US reference run as `logE` thresholds and applied identically to China (§11) | AIFM | AIFM `progress_model/_impl.py:240-243`, `:2040-2104`; `china_v4.py:75`; `progress_model/README.md:302-308` |
| 1.5 | Compute is exogenous | No revenue feedback; inputs are a fixed time series | Kept for both countries | AIFM | — |

**Tilt of 1.1 and 1.5: pro-pause.** Capability is *cumulative* effective compute, so after a pause the frozen stock meets a much larger current flow and catches up fast. With exogenous compute a pause never costs the US future revenue or investment. The red team's reduced-overhang term (§9) is the only partial correction.

---

## 2. Two-country structure

| # | Item | AIFM | Ours | Anchor | Tilt | Code |
|---|---|---|---|---|---|---|
| 2.1 | Number of actors | One | **Two**: US (leading lab) and China (leading lab), each integrating the AIFM ODE | Guess (structure) | — | `china_v4.py:56-311` |
| 2.2 | China's AIFM parameters | — | **Identical to the US's** in each world: same research taste curve, automation schedule, software returns, milestone thresholds. China differs only in inputs and in what leaks to it | Guess | ? (assumes equal research efficiency per unit input; real Chinese efficiency gains are absorbed into the leak channels by the fit) | `china_v4.py:73`, `:278-279` |
| 2.3 | China's starting state | — | At 2024.0 China = the US reference state `cn_lag0` years earlier (both `logE` and `RS`), with `cn_lag0` chosen so China's *held* capability starts `cal_L0` months behind US public models; capped at 3 yr | Fit (via `cal_L0`) | ? | `china_v4.py:134`, `mc3.py:41-49` |
| 2.4 | China's own frontier vs held capability | — | Two levels. **Own** (`E_cn`) grows only from China's own effective compute. **Held** (`E_held`) = own + distillation share of the gap, or stolen weights if higher. All race metrics use held | Guess (structure) | pro-pause (distillation never compounds into China's own frontier, so China can't build on it) | `china_v4.py:157-160`, `:279-280` |
| 2.5 | Who does China's AI research | — | China's research automation and taste run at its **held** level (distilled models are its AI researchers), on China's own inference and experiment compute | Guess (structure) | anti-pause (makes distillation matter more during takeoff) | `china_v4.py:277-278` (`helper=True`) |
| 2.6 | Simulation window | AIFM ref runs 2017–2045 | Worlds start 2024.0, run to 2045 (mc3 / mc4 / red team) or 2040 (explorer). Runs stop once both sides pass TED-AI (`stop_at`) or ASI + 1 OOM | Guess | — | `mc3.py:94`, `china_v4.py:294-297`, `viz_grid.py` `T1` |

---

## 3. China's inputs

| # | Item | Ours | Anchor | Tilt | Code |
|---|---|---|---|---|---|
| 3.1 | Compute share | China's leading-lab compute = US leader's series × share. Prior on the **2026** share: lognormal, median 6%, 80% CI ≈ 2.4–15%. The simulator gets the 2024 value, rolled back along the world's trend. Posterior median **9.9%** (the history match pushes it up) | Evidence (Epoch: Chinese frontier pretraining ~3–6e24 FLOP vs US ~4e25–5e26, i.e. ~15–100× less; `docs/EVIDENCE.md` §1), then Fit | ? | `mc3.py:29`, `:33`, `:46`; `race.py:79-85` |
| 3.2 | Compute trend | China's share changes by U(−0.12, 0) OOM/yr from 2024 | Evidence (Epoch: China's share of new compute fell ~16% → ~10% over 2023–26), loosely | pro-pause (China can't scale up; see red-team erosion §9) | `mc3.py:30`; `china_v4.py:95` |
| 3.3 | Compute *shape* | China's series has the **same shape** as the US's (same training / experiment / inference mix, same growth path apart from the trend) | Guess | ? | `race.py:79-85` |
| 3.4 | Research labor | **0.5 × the US leader's** human labor, fixed (not drawn) | Guess | low load | `china_v4.py:57` default `cn_lab=0.5`, not overridden in `mc3.py` |
| 3.5 | Response to US policy | **None in the mainline.** China never pauses, never surges compute, never escalates. Only the red team adds a compute surge during US pauses (§9) | Guess (scope choice: unilateral US policy only) | **pro-pause** (the biggest one; see §9 results) | `china_v4.py:63-64` defaults 0 |

---

## 4. Calibration: history match to the observed lead

The AIFM is calibrated to US-only trends (time horizons, ECI, uplift). It has nothing about China. We add a rejection-ABC history match.

| # | Item | Ours | Anchor | Code |
|---|---|---|---|---|
| 4.1 | Target | US *public* frontier's lead over the best Chinese public model, in months, from Epoch ECI scores (downloaded 2026-12-01). Lead at date c = c − the date the US public frontier first reached the best Chinese model released by c; linear interpolation between US frontier models | Evidence (Epoch AI ECI, CC-BY) | `observed_lead.py:21-33`, `data/epoch_eci_scores_2026-11.csv` |
| 4.2 | Windows and tolerance | Two window means: 2024.5–2025.75 (observed **5.0** mo) and 2026.0–2026.9 (observed **7.4** mo), each ±1.5 mo. 2027+ is unconstrained | Evidence for the targets; tolerance is a Guess (release-timing sawtooth ±1–2 mo, ECI noise ~±3 mo) | `mc3.py:34-39`, `:118-121` |
| 4.3 | Like-for-like comparison | Model side = China's held capability vs the US internal frontier **minus the US deploy lag**. Assumes China's best models are public on release (true of the open-weight leaders) | Guess (well-motivated) | `mc3.py:51-53` |
| 4.4 | Nuisance parameter | Gap at 2024.0 `cal_L0` ~ U(2, 12) mo. Posterior median 3.5 mo | Fit | `mc3.py:31` |
| 4.5 | Retries | Each AIFM draw gets up to 60 leak-parameter draws to fit; median 12 tries | — | `mc3.py:94`, `:113-123` |
| 4.6 | Which AIFM draws are kept | Draws must reach US AC **and** TED-AI by 2045 with AC in [2027.2, 2042]. Of 3,000 draws: 2,068 accepted; **574 never reach AC/TED-AI by 2045**; 58 have AC out of range (34 before 2027.2, 24 after 2042); 209 hit AIFM internal errors (mostly the `uplift-solved` AC anchor failing); 91 failed the history match. See §4b | Guess (selection) | `mc3.py:109-112`; counts from `mc3.json` |
| 4.7 | What the fit identifies | The level of China's position, not its source. Leak parameters (f, S0, lags) barely move from their priors; compute share moves up and the 2024 gap moves down | — | `docs/RESULTS.md` prior → posterior table |
| 4.8 | ECI-backtest weights | Each AIFM draw is weighted by fit of its ECI path to Epoch's 2024.5–2026.5 US frontier (Gaussian, σ = 2 ECI points). Near-uniform (ESS 1,746 / 2,068), so weighted and unweighted results agree | Evidence (Epoch ECI); σ is a Guess | `eci_backtest.py:5-6`, `:14`, `:49` |
| 4.9 | ECI ↔ capability units | ECI points per OOM of `logE` = 15 ECI/yr ÷ the world's progress rate at 2026.525 (the AIFM's own ECI mapping) | AIFM | `mc3.py:132-135` |

**Consequence to state in the post:** the 2024–26 match is in-sample, so it isn't evidence for the model. Every headline probability is also **conditional on the US reaching TED-AI by 2045** (4.6). The excluded 19% of draws are the slow tail.

### 4b. The excluded slow worlds

**What's inherited and what isn't.** The AIFM's own parameter distribution puts real weight on worlds where AC or TED-AI come after 2045. That mass is the AIFM's. The AIFM itself simulates to 2200 (`config/sampling_config.yaml:15`, `plan_a_covert_proj/config/model_uncertain_thomas.yaml:11`). **Cutting at 2045 is ours**: our reference runs stop at 2045 (`nk.py:44`), and `mc3.py:109-110` drops any draw without both milestones by then. The AIFM's own Plan A pipeline also drops draws whose run raises an error (`plan_a_covert_proj/pipeline/mc.py:487`), so the 209 error draws are closer to inherited.

| group (of 3,000 draws) | n | share |
|---|---|---|
| accepted | 2,068 | 69% |
| no AC or no TED-AI by 2045 | 574 | 19% |
| AIFM run error | 209 | 7% |
| failed the history match | 91 | 3% |
| AC before 2027.2 (very fast) | 34 | 1% |
| AC after 2042 | 24 | 1% |

**What the slow worlds look like.** From the AIFM parameter draws themselves (no simulation), as the mean percentile rank within all 3,000 draws (0.50 = typical):

| AIFM parameter | accepted | slow (no AC/TED-AI by 2045) |
|---|---|---|
| `excess_uplift_doubling_time` | 0.47 | **0.73** (slower AI R&D uplift) |
| `ai_research_taste_slope` | 0.55 | **0.32** (taste improves slowly with capability) |
| `ai_research_taste_at_coding_automation_anchor_sd` | 0.53 | 0.38 |
| `automation_logistic_asymptote` | 0.53 | 0.40 |
| `ted_ai_m2b` | 0.48 | 0.59 (TED-AI sits further above SAR) |

Every other parameter is within ±0.06 of 0.50. So the excluded worlds are the ones where AI research taste and uplift grow slowly: slow takeoffs, not just late starts.

**Where they actually land.** Running the 574 draws through the plain AIFM to 2200 (AIFM reference runs only, no China simulation; 3 hit AIFM assertion errors, so n = 571):

| | reached by 2200 | 10th pct | 25th | median | 75th |
|---|---|---|---|---|---|
| US AC | 518 (91%) | 2028.3 | 2030.6 | 2043.4 | 2060.8 |
| US TED-AI | 424 (74%) | 2048.0 | 2053.8 | 2071.9 | never |

Share reaching TED-AI by 2050 / 2060 / 2075 / 2100: 16% / 37% / 53% / 65%. 147 (26%) never reach it by 2200.

They split into two kinds:
- **Early AC, then a long stall (300 worlds).** AC arrives before 2045, often soon (121 have AC before 2030), but TED-AI takes decades. Median TED-AI is ~2076 for those with AC before 2030, and 39 of those 121 never reach it. Research taste climbs so slowly with capability that the step from AC to TED-AI stretches out.
- **Everything late (271 worlds).** AC after 2045 (218) or never (53).

So "slow worlds" mostly means slow AC → TED-AI, not slow AC. (Script `slow_worlds.py`; per-world dates in `slow_worlds_2200.json`.)

**Which way this tilts.** Not obvious. In the slowest *accepted* worlds (US TED-AI 2031+), P(China first) is at or near 0% for calendar-date pauses and at most 16% for 24 months at AC (the LW post's timeline-bucket tables). But the early-AC-then-stall worlds are a different regime from anything in the accepted set. The US would hold AC-level models for decades. Under the mainline deploy cap, China's distillation teacher would sit at AC for that whole time, while China's own compute keeps growing. Whether China gets to TED-AI first there depends on how our leak channels behave over decades, which nothing in the calibration tests. We haven't run our model on them, so they're excluded rather than guessed at. Every headline P(China first) is conditional on the US reaching TED-AI by 2045 (about 69% of the AIFM's draws). The post's fast-timeline claims don't depend on this.

---

## 5. Leak channels (how China is coupled to the US)

The AIFM has no notion of one project learning from another, except the Plan A covert project's espionage term. Every channel below acts on an AIFM input or state, not on China's capability directly. (The v1 "rope", where China's capability was a lagged floor on the US's, is superseded and not used.)

### 5a. Algorithm leakage (diffusion + espionage), share *f*

| # | Item | AIFM / Plan A | Ours | Anchor | Code |
|---|---|---|---|---|---|
| 5a.1 | Mechanism | Plan A: a covert project's research stock gains `frac_stolen × (RE_legal/RS_legal) × RS_covert` per unit time, i.e. a share of each OOM of the legal project's software progress. The hook (`stolen_rs_growth_rate`, `boost`) is in the AIFM core | **Same mechanism**, US → China | AIFM-PlanA | `china_v4.py:271-278`; AIFM `progress_rate.py:419-422`; `plan_a_covert_proj/sim.py:950-987` |
| 5a.2 | Value of f | Plan A elicited Beta, median 0.67, 80% CI 0.36–0.90, **for a covert project stealing from a transparent legal consortium** | Prior **U(0, 1)**; posterior median 0.47 (10–90%: 0.13–0.84). Applying any Plan A value to China today is an extrapolation | Guess (wide prior), barely moved by Fit | `mc3.py:26`; `plan_a_covert_proj/config/covert_scenario_branch_uncertain_leakage.yaml:12-16` |
| 5a.3 | Implementation lag | Plan A: none | China uses US software gains from **U(2, 6) months** ago | Evidence, thin (o1 → DeepSeek R1-Lite ≈ 2 months; GPT-4-class replication took 12–18 months; `docs/EVIDENCE.md`) | `mc3.py:27`; `china_v4.py:272-274` |
| 5a.4 | Plan A "boost" term | Plan A multiplies the covert project's own research by `(RS_legal/RS_at_pause)^f` | **Off in the mainline** (its value depends on an arbitrary origin date) | removal | `mc3.py:28` |
| 5a.5 | Absorptive capacity | — | **None**: China absorbs f of US software gains regardless of its own experiment compute | Guess | anti-pause in level terms (China stronger); ? for pause cost |
| 5a.6 | Leak during a pause | — | The leak feeds off the US research stock's growth. **A training pause keeps US research going, so the algorithm leak continues; a full R&D pause stops it** | follows from 5a.1 + §7 | `china_v4.py:240-253`, `:273-275` |

### 5b. Distillation (gap share *S*)

| # | Item | Ours | Anchor | Code |
|---|---|---|---|---|
| 5b.1 | Mechanism | China's held capability = own + **S × (teacher − own)**, in `logE` units. Not in the AIFM (it has no data input) | Evidence: IFP, *How to Increase America's AI Lead Over China* (2026) | `china_v4.py:149-160` |
| 5b.2 | S0 | Prior U(0.3, 0.6); posterior median 0.48 | Evidence, weak (IFP's ~0.5, from an Anthropic estimate and DeepSeek's R1-distill result 0.51); lower end allows agentic skills to transfer worse than benchmarks | `mc3.py:22` |
| 5b.3 | Capacity-gap decay G | S ∝ 1/(1 + gap/G). Prior: 30% G = ∞ (IFP's constant share), else log-uniform 1–20 OOM; posterior 46% ∞ | Evidence for the shape (Busbridge et al., *Distillation Scaling Laws*, 2025, but that's logit distillation of pretraining loss, not API text distillation); G itself is a Guess | `mc3.py:18-19`, `china_v4.py:155` |
| 5b.4 | Teacher | The US **deployed** model, seen after deploy lag + access/training lag. A stolen model can also be the teacher (theft is off in the mainline) | Guess (structure) | `china_v4.py:165-166`, `:288-290` |
| 5b.5 | Deploy lag (US internal → public) | U(0, 3) months | Guess | `mc3.py:25` |
| 5b.6 | Access + student-training lag | U(1, 3) months | Evidence, thin (CNAS: MiniMax retargeted a new Claude model within 24 h; student training 1–3 mo is a guess) | `mc3.py:24` |
| 5b.7 | Counter-distillation | Cutting a fraction c of harvested data multiplies S by 1 − 0.25·log10(1/(1 − c)). **A 90% cut only removes 25% of S** | Evidence (IFP's log-data rule) | `china_v4.py:154` |
| 5b.8 | No compounding | Distilled capability raises China's held level and its research automation (2.5) but **never becomes China's own training base** | Guess. Rationale: re-distilling the same teacher saturates at S; real know-how leaks are already in f | pro-pause (under-credits distillation, per `README.md` open questions) |
| 5b.9 | During a pause | The teacher freezes with the US frontier. China's held level converges toward the frozen teacher, so **China's pace falls during a US pause**. This is the mechanism behind the "pausing slows China" number (0.68× in 2027) | follows from 5b.1 | `china_v4.py:241-242`, `:288-291` |
| 5b.10 | Benchmarks vs R&D capability | ECI-style capability ≈ AIFM `logE`. Evidence suggests distillation narrows benchmarks more than agentic horizons, so S for R&D-relevant capability may be at the low end | Guess | — |

### 5c. Weights theft (our own addition, **off in the mainline**)

| # | Item | Ours | Anchor | Code |
|---|---|---|---|---|
| 5c.1 | Status | **Mainline: no weights theft.** Available only as the explorer's spread-view toggle (`USCHINA_THEFT=1`, data in `mc3_theft.json`). The AIFM has nothing like it. Plan A's `frac_stolen` is an algorithm siphon, not weights theft | Guess (unanchored) | `mc3.py:55-62`, `:126`; `viz_mc.py:25`, `:43-46` |
| 5c.2 | When on: hazard | Poisson events from 2027 at λ ~ log-U(0.05, 0.5)/yr, × U(2, 5) once the US has AC, × (1 − h·e_w) as hardening ramps (e_w ~ U(0.6, 0.98); red team U(0.3, 0.8); explorer partial security 0.6 × e_w, 8.14). Common random numbers so policies in a world share their luck | Guess | `mc3.py:58-62`; `china_v4.py:262-267` |
| 5c.3 | When on: effect | China holds the stolen model, runs its research at that model's automation level, and continues training from it (`E_cn = max(E_cn, E_stolen)`) | Guess (structure) | `china_v4.py:269-270` |
| 5c.4 | Size | With theft on, costly cells rise a few points (24 mo at AC: 23% → 26%; 12 mo at AC in fast worlds: 14% → 20%) | — | `docs/RESULTS.md` caveats; the LW post's timeline-bucket tables |
| 5c.5 | **Not implemented yet** | A better design: if theft is modeled, its hazard should depend on the US–China capability gap. Today it depends on the calendar, US AC, and hardening only | open | — |

### 5d. Leak priors and joint identification

The fit can't tell f from S0 from the lags (in v2, corr(f, δ) = −0.46). Today's ~7-month gap pins their *combined* effect. The backcast (in-sample) attributes ~10 of the ~17 months the US would otherwise lead by to distillation + algorithm diffusion, **given the priors** (`backcast.py`, `docs/RESULTS.md`).

---

## 6. Deployment settings

The AIFM has no internal-vs-public distinction. Here deployment matters only as the distillation teacher.

| # | Setting | What it means | Used in | Anchor | Code |
|---|---|---|---|---|---|
| 6.1 | **Everything public** | Teacher = the US internal frontier, `deploy_lag` + `access_lag` late | mc3 pause grid, R&D caps, idealized full security, **the LW post's main pause table**, backcast, calibration history | Guess | `mc3.py` (no `deploy_cap`) |
| 6.2 | **Mainline: nothing above AC is deployed** | Teacher capped at the AC level forever (`deploy_cap='AC'`) | mc4 (hardening, lead-burn), red team, security decomposition, explorer `capAC` | Guess (chosen as the mainline) | `china_v4.py:77`, `:165-166`; `mc4.py:50`; `mc_redteam.py` (all runs); `mc_security.py:45` |

Without hardening, the two settings give the same P(China first) to within a point in the explorer's runs. They differ in China's lag at TED-AI (no policy: 7 mo public vs 13 mo mainline).

---

## 7. US policy mechanics

All policies are **unilateral** and start no earlier than 2027.0 (except idealized full security, 7.5).

| # | Lever | AIFM | Ours | Anchor | Code |
|---|---|---|---|---|---|
| 7.1 | **Training pause** | AIFM's `pause_transform.py` freezes (or cuts) the *input series* | Freezes the US **state**: `logE` stops; research stock keeps growing (so software overhang builds and the algorithm leak continues, 5a.6) | Guess (structure) | `china_v4.py:241-242` |
| 7.2 | **Full R&D pause** | — | `logE` and research stock both frozen | Guess (structure) | `china_v4.py:243-244` |
| 7.3 | **Chip overhang** | — | Overhang on (default): the US input clock keeps running, so the US resumes on current-date compute. Off: the input clock stops for the pause. `overhang_frac` = partial (red team) | Guess | `china_v4.py:245-249` |
| 7.4 | Pause triggers | — | Fixed dates (Jan 2027, Jul 2027, Jan 2028) or the world's own US AC date; lengths 6 / 12 / 24 mo. "Halfway to AC" was dropped: no actor knows its AC date | Guess (policy menu) | `mc3.py:64-91` |
| 7.5 | **Idealized full security** | — | f = 0 exactly, counter-distillation c = 0.9 (a 25% cut to S), +6 mo deploy lag, no theft, no cost. **A step on from the 2024 start**, so it also rewrites the calibration history. An upper bound, different in kind from the hardening ramp | Guess | `mc3.py:65` |
| 7.6 | **R&D compute cap** | Baseline R&D share 62% of company compute comes from the AIFM input file | From 2027.0 (step), all US compute series × share/0.62 (25% or 10%). Labor untouched; no effect on total company compute, revenue, or the distillation surface; China faces no equivalent rule. In the explorer, a cap also speeds US security work (8.12) | AIFM (baseline share); cap levels and timing Guess | `race.py:88-103`; `mc3.py:83-84` |
| 7.7 | **Lead-burn pause** | — | At US AC, a training pause that lasts while the US lead (US active months, held capability) exceeds M = 3 months, capped at 36 months; checked every 0.05 yr. Variants keep 0 or 6 months | Guess (M, cap) | `china_v4.py:180-187`; `mc4.py:20-21`; `mc_redteam.py:21` |
| 7.8 | Pace during a pause | — | China's held-capability growth over the pause window ÷ its growth over the same window with no policy, per world. Censored: runs stop after both pass ASI, so late windows are measured only in slower worlds | — | `mc3.py:156-161` |

---

## 8. Security hardening ramp

Security is a level h from 0 (today's security) to 1 (a full package). Every lever below scales with h, so h = 0.5 gets half of each end-state effect. There are **two ramps**. The Monte Carlo security results (mc4, the security decomposition, the red team) use a **linear calendar ramp** with per-world priors (8.1, 8.7). The explorer uses a **rate-based ramp** that speeds up with AI R&D and during pauses (8.8–8.15). Both drive the same effects (8.2–8.6).

### 8a. Effects of h, and the Monte Carlo ramp

| # | Item | Ours | Anchor | Code |
|---|---|---|---|---|
| 8.1 | Ramp (Monte Carlo) | h(t) = clip((t − 2027.0)/ramp, 0, 1): **linear in calendar time from Jan 2027**, regardless of pauses, milestones or the gap | Guess | `china_v4.py:106-112`; `mc4.py:22` |
| 8.2 | Algorithm-leak cut | f falls linearly to max(f_floor, f0·(1 − e)); never below the un-closable floor (existence-proof diffusion: o1 → R1 without o1's chain of thought) | Guess (floor motivated by evidence) | `china_v4.py:130-131`, `:271` |
| 8.3 | Extra implementation delay | algo lag + h·lag_add | Guess | `china_v4.py:272` |
| 8.4 | Counter-distillation | S × (1 − h(1 − q)) × IFP log-data factor at cut h·c | Evidence for the log rule (IFP); q and c Guess | `china_v4.py:149-155` |
| 8.5 | Cost | US compute and labor × (1 − h·cost) | Guess | `china_v4.py:239` |
| 8.6 | Not in the ramp | Deploy delay. Hardening never makes the US teacher staler | — | — |
| 8.7 | Priors, baseline (mc4, per world) | ramp U(1, 3) yr; e U(0.5, 0.95); floor U(0.1, 0.4); +lag U(3, 12) mo; q U(0.5, 0.9); c U(0.5, 0.95); cost U(0, 10%) | Guess (all) | `mc4.py:11-19` |

### 8b. Explorer: rate-based ramp

    dh/dt = (1 / human-only years) × min(5, √uplift) × speed-up,   h capped at 1

| # | Item | Ours | Anchor | Tilt | Code |
|---|---|---|---|---|---|
| 8.8 | Levels and end states | **Very little (current)**: h = 0 forever. **Partial** (h = 1): e 0.6, floor 0.2, +6 mo, q 0.8, c 0.7, cost 3%. **Strong** (h = 1): e 0.9, floor 0.1, +9 mo, q 0.6, c 0.9, cost 5%. Same in every world. Strong is meant as roughly the most security that's plausible | Guess | — | `viz_grid.py:16-17` |
| 8.9 | Human-only time, none → full | **Partial 2 yr, strong 4 yr.** The time each package would take with no AI help and no pause. Chosen so that strong security by 2029 is unlikely at human-only rates | Guess | — | `viz_grid.py:18` |
| 8.10 | AI boost | Rate × **min(5, √uplift)**. uplift = the AIFM's AI software-R&D speedup (`ai_sw_progress_mult_ref_present_day`, floored at 1), read at the US's *current* capability. √ = half the elasticity of R&D: code audits, monitoring and formal verification automate, but SCIFs, hardware supply chains and personnel vetting barely do. The 5× cap is for the same reason, and because uplift explodes past AC (10⁶+). In a 414-world sample, uplift is 1.06 / 1.33 / 2.52 (10th / 50th / 90th pct) in Jan 2027 and 2.1 / 6.4 / 45 at US AC | AIFM (uplift curve); α = 0.5 and cap 5 Guess | — | `viz_grid.py:19`; `china_v4.py:120-124`, `:215-218`; `plan_a_covert_proj/sim.py:415` |
| 8.11 | Boost freezes during a pause | uplift is a function of US capability, and US `logE` is frozen during any pause (7.1, 7.2), so the AI boost stops growing while paused | follows from 8.10 + §7 | anti-pause (slightly) | `china_v4.py:216`, `:241-242` |
| 8.12 | Pause and R&D-cap speed-up | **4× while the US is paused** (any pause, training or full R&D): labs redirect staff and compute to security. **Under an R&D cap**, from its start for as long as it lasts: 1 + 3 × (share of R&D compute removed) = 1 + 3 × (1 − share/0.62), i.e. 2.8× at a 25% cap and 3.5× at 10%. If both apply, the larger one | Guess | **pro-pause** (a pause buys security 4× faster) | `viz_grid.py:20`; `china_v4.py:116-119`, `:219-226`; `race.py:88` |
| 8.13 | Start, three-way explorer setting | **No extra effort**: from Jan 2027, no speed-up. **4× faster** (default): from Jan 2027, with 8.12. **Only during a pause**: h stays 0 until the (first) pause starts, then 4× while paused and the plain rate (human-only × AI boost) after it ends. Under an R&D cap (which starts Jan 2027) "only" is the same as "4× faster"; with no pause or cap it is the same as very little. With a Jan-2027 pause, "only" and "4× faster" are the same run | Guess (policy menu) | — | `viz_grid.py:22-30`, `:34-50`; `china_v4.py:201-207`; `widget_template.html:129`, `:155-165` |
| 8.14 | Weights theft (theft toggle only; off in the mainline) | Hazard × (1 − h·e). Full strong: e = the world's drawn e_w ~ U(0.6, 0.98) (5c.2). Full partial: 0.6 × e_w. The hazard does **not** depend on the US–China capability gap (5c.5) | Guess | — | `viz_grid.py:21`; `china_v4.py:126-129`, `:265`; `mc3.py:61` |
| 8.15 | Calibration targets | α and the 4× speed-up were picked to hit three judgment targets (414-world sample): a 6-mo Jan-2027 pause gets partial fully in (100% of worlds) but not strong (2%; median h 0.58); a 6-mo pause at AC gets strong fully in (69%; median h 1.0). √ with 4× was the only tried combination (√ or linear, 3× or 4×) that hits all three. The 31% where strong isn't finished 6 months after AC have low uplift at AC (≈2–4×) | Guess (targets are judgment) | **pro-pause** (the targets were set so a pause at AC buys strong security) | `docs/SECURITY_RAMP.md` |

Example paths (`docs/SECURITY_RAMP.md`, figure `figures/security_ramp_examples.png`): with no pause, partial is fully in by end 2027 (fast world) to mid 2028 (median world), and strong by mid 2028 to mid 2029. A pause at AC with strong security gets it fully in after ~2.3 months (fast world) to ~5 months (median).

The Monte Carlo results in `docs/RESULTS.md` (mc4, security decomposition, red team) **do not use this ramp**. They keep the linear per-world ramp (8.1, 8.7). `china_v4.py` also supports a speed limit on the ramp (`t_min`, `cap_rate`); the explorer doesn't use it.

---

## 9. China's response and the red team

Pre-specified (written down before it was run) to make pauses costlier. Same worlds, mainline deployment, no theft.

| # | Assumption | Baseline | Red team | Anchor | Code |
|---|---|---|---|---|---|
| 9.1 | Chip buildout during a US pause | continues fully | continues at U(0, 50%) | Guess | `mc_redteam.py:49`, `:20` |
| 9.2 | China during a US pause | passive | +U(0, 0.5) OOM/yr extra compute **accrued while the US is paused and kept afterwards** | Guess | `mc_redteam.py:49`; `china_v4.py:245-250` |
| 9.3 | Export controls | China's share trend as calibrated | + U(0, 0.1) OOM/yr from 2028 | Guess | `mc_redteam.py:49`; `china_v4.py:96-100` |
| 9.4 | Hardening | §8.7 priors | ramp U(2, 5), e U(0.3, 0.8), floor U(0.2, 0.5), +lag U(1, 6) mo, q U(0.7, 1.0), c U(0.3, 0.8), cost U(5, 20%); weights protection U(0.3, 0.8) | Guess | `mc_redteam.py:18`, `:50-51` |

Nothing in the red team switches on before 2027, so the calibration is unchanged. Result (`docs/RESULTS.md`): no single component moves P(China first) off 0%; together they take a 12-month 2027 pause from 0% to 6–8% and a 24-month pause at AC from 23% to 55%. **The pro-pause tilt of a passive China + full overhang is the main thing the red team exists to bound.**

---

## 10. Metrics

| # | Metric | Definition | Anchor | Code |
|---|---|---|---|---|
| 10.1 | **P(China first)** | China's held capability crosses the TED-AI threshold before the US does, horizon 2045 (explorer: 2040). Monte Carlo 90% intervals (Wilson; paired bootstrap for differences) cover sampling error only | — | `analysis_v5.py:13`; `mc3.py:144` |
| 10.2 | Lag at TED-AI | Months from US TED-AI to China TED-AI (negative = China first) | — | `mc3.py:144-147` |
| 10.3 | Lead in months | How long ago, in **US active time** (paused time excluded), the US had China's current held capability. Calendar "years behind" would inflate during a pause | Guess (definition) | `china_inputs.py:166-183` |
| 10.4 | Timeline buckets (LW post) | US no-policy TED-AI < 2028 / 2028–29 / 2029–31 / 2031+ | — | LW post analysis (from `mc3.json`) |

---

## 11. AC and TED-AI definitions

Both are the AIFM's, unchanged (`README.md:67-74`):
- **AC (Automated Coder):** fully automates an AGI project's coding work. In code, progress crosses `progress_at_aa` (`progress_model/_impl.py:240-243`).
- **TED-AI (Top-Expert-Dominating AI):** at least as good as top human experts at virtually all cognitive tasks. In code, AI research taste reaches baseline + `ted_ai_m2b` × top-researcher SD, where the baseline is the SD at AC if SAR would otherwise precede AC, else the top-researcher SD (`_impl.py:2096-2099`, `progress_model/README.md:302-308`).

**What we change:** we take each world's *US* reference run, read off the `logE` at which each milestone is reached, and use that `logE` as the threshold **for both countries** (`china_v4.py:75`, `:306-310`). So "China reaches TED-AI" means "China's held capability reaches the effective-compute level at which the US run hit TED-AI". Since China runs the same AIFM parameters (2.2), that's consistent with its own taste curve, but held capability gained by distillation counts fully toward the milestone (2.4).

---

## 12. Things not modeled

- Bilateral or verified pauses; a Chinese pause (scope: unilateral US policy only).
- Detection of theft, retaliation, sabotage, escalation.
- Other countries.
- US open-weight releases (an extreme distillation channel).
- An alignment tax on the US.
- Revenue feedback or path dependence in compute (AIFM structure).
- Absorptive-capacity limits on algorithm leakage (5a.5).
- A gap-dependent theft hazard (5c.5, 8.14).
- A principled source for the *shape* of the new priors.

---

## 13. Discrepancies between older docs and the current code

Fix these before quoting the older docs:

1. `docs/ASSUMPTIONS.md` §3 (P1–P11) and §5–6 describe v1/v2 parameters (China compute 0.15×, trend −0.07, deploy lag 3 mo, λ_w = 1/yr at SL2). **They're superseded** by the v5 priors above. §8 V1–V11 is current.
2. `README.md` "Read these first" says `docs/RESULTS.md` has "weights theft on". RESULTS.md itself says no theft. The table row is stale.
3. `mc4.py` and `mc_redteam.py` docstrings say "118 calibrated samples". They run on whatever `mc3.json` holds (2,068 worlds today).
4. `docs/REDTEAM.md`'s result tables are from the 118-world v4 run. The current red-team numbers are in `docs/RESULTS.md`.
5. `china_v4.py:70` defaults `theft_base=True`, but with `theft_rate = 0` (mainline) it never fires.
