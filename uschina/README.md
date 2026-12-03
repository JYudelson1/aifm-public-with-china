# US–China AI lead under US pauses, slowdowns and security

> ### 📝 Companion to the LessWrong post: [*Under fast timelines, it is much better to unilaterally pause now than in 12mo (for China Reasons)*](https://www.lesswrong.com/posts/TODO-ADD-LINK) <!-- TODO: replace with the real post URL once published -->
>
> - **▶ Interactive explorer:** [open the explorer](https://claude.ai/artifact/FEu4p4sQKFoDHd36mBAcyQ) (or open `widget/uschina_lead_explorer.html` locally). Pick a pause, its timing and a security level, and see the US–China race play out across all calibrated worlds or one world at a time. <!-- TODO: make the artifact link public before the post goes up -->
> - **📋 Every assumption, and how it differs from the base AIFM:** [`APPENDIX_assumptions.md`](APPENDIX_assumptions.md), each item tagged as taken from the AIFM, anchored to evidence, fit to data, or a guess, with which way it tilts the conclusion.
> - **📊 Full results with intervals:** [`docs/RESULTS.md`](docs/RESULTS.md).

## The argument in brief

**The question.** If the US pauses frontier AI development on its own, how likely is China to reach TED-AI (the AIFM's top capability milestone) first? We compare a pause that starts *now* (modelled as Jan 2027) with the same pause starting when the US reaches AC, the AIFM's "automated coder" milestone. The headline metric is **P(China reaches TED-AI first)**, not the size of the gap.

**The model.** A two-country extension of the [AI Futures Model](../README.md): the US and China each run the AIFM's own progress equations on their own compute, and China is linked to the US only through explicit leak channels (algorithm diffusion and distillation from deployed US models). Of 3,000 draws from the AIFM's parameter distribution plus priors on the leak channels, we keep the 2,068 worlds whose 2024–26 history matches the US–China lead Epoch AI measures (about 5–7 months), then run US policies forward.

**What comes out.**
- **With no US policy, China never gets to TED-AI first.** The leak channels pull China toward the US frontier, not past it.
- **A pause now is cheap, because China is slowed too.** Its leak channels feed off US progress, so during a 12-month US pause in 2027 China moves at roughly two-thirds of its normal pace, and it's still far from its own takeoff.
- **A long pause after AC is costly, and the cost sits in fast timelines.** A US model frozen at AC is a strong distillation teacher, and China is close to its own takeoff, so each month of pause is worth more to China. In worlds with TED-AI by 2029, a 12-month pause gives China a 0% chance of getting there first if it starts now, versus about 14% if it starts at AC; for 24 months it's about 9% versus 60%. In medium and slow timelines both are small.
- **Security hardening makes pauses safer.** Starting to harden now mostly cuts the algorithm leak, widens the US margin for little US cost, and lowers the risk of a pause at AC.

**Choices that matter.**
- **Mainline settings:** no weight theft (theft is our own addition, not from the AIFM, so it's an explorer toggle, off by default), and nothing above AC is publicly deployed.
- **Unilateral US policy only.** China never pauses, and it reacts to US policy only in the red team, which makes early pauses cost a few percent and roughly doubles the cost of long pauses at AC.
- **The fit doesn't pin down the channels.** The 2024–26 gap constrains combinations of leak strengths, not which channel does the work. The AIFM's structure (exogenous compute, capability as cumulative effective compute) also tilts toward cheap pauses. See the appendix for the full list.

*Numbers above are from the no-theft v5 run (`docs/RESULTS.md`). The security settings are being redesigned and rerun, so hardening results in particular may shift; the explorer and `docs/RESULTS.md` hold the current figures.*

## About this folder

An extension of the [AI Futures Model](../README.md) (AIFM). It asks:

- What happens to the US–China AI gap if the US pauses, slows down, or hardens security?
- How much of China's position comes from leaked algorithms and distillation (and, as an optional toggle, stolen weights)?

**Everything in this folder is new. The AIFM code outside it is unmodified.** The AI Futures Project has not reviewed or endorsed this work.

Interactive explorer: [hosted version](https://claude.ai/artifact/FEu4p4sQKFoDHd36mBAcyQ), or `widget/uschina_lead_explorer.html` (open it in a browser). `widget/uschina_lead_explorer_LW.html` is the same page as a standalone document for LessWrong's custom-widget embed.

## What the model does

Both countries run the AIFM's own progress equations (`progress_model.progress_rate.progress_rate_at_time`) on their own input series. China is coupled to the US only through explicit channels, each acting on an AIFM input or state:

| Channel | Where it enters | Source |
|---|---|---|
| Algorithm diffusion/theft | China's research stock gains a share *f* of each US software gain, with an implementation lag | the AIFM's own Plan A theft mechanism (`plan_a_covert_proj/sim.py`) |
| Distillation | China's usable capability = own level + share *S* of the gap to the **deployed** US model, with capacity-gap decay | IFP, *How to Increase America's AI Lead Over China* (2026); Busbridge et al., *Distillation Scaling Laws* (2025) |
| Stolen weights (**off in the mainline**; explorer toggle) | China holds the model and runs its research at that model's automation level, on its own inference compute | AIFM mechanics; the theft itself is our addition |
| Compute | China's input series (share of the US leader's compute, with a trend) | Epoch AI estimates |

US levers:
- **Pauses:** training-only or full R&D; with or without the chip buildout continuing; fixed length, or "pause at AC while the lead exceeds M months".
- **R&D compute caps.**
- **Security hardening** as a ramp that cuts the algorithm leak toward an un-closable floor, adds implementation delay, degrades distillation and costs US inputs.
- **A deployment cap** (nothing above AC is public).

Leak parameters aren't identified by data individually. They're drawn from priors, paired with a draw from the AIFM's own parameter distribution, and run from 2024. A world is kept only if its 2024–26 history matches the lead Epoch measures between public US and public Chinese models (≈5 months over mid-2024–2025, ≈7.4 months over 2026; ±1.5 months). That's rejection ABC by history matching, and it leaves the future unconstrained. "Consistent with the observed gap" is the right description, not "calibrated": many parameter combinations fit, and the fit says little about which channel does the work.

**Scope: unilateral US policy only.** China never pauses, and it reacts to US policy only in the red team.

## Read these first

| Doc | What |
|---|---|
| `docs/RESULTS.md` | **Current (v5) results**: history-matched worlds, no weights theft (theft-on twin kept separately), Plan A boost off, sampling intervals, security decomposition |
| `APPENDIX_assumptions.md` | **Every assumption and change vs the base AIFM**, tagged AIFM / AIFM-PlanA / Evidence / Fit / Guess, with which way each tilts the result. Written from the current code |
| `docs/ASSUMPTIONS.md` | Older assumptions list (pre-no-theft; parts are stale, and the appendix wins where they disagree) |
| `docs/REDTEAM.md` | Pre-specified pause-unfriendly assumptions, plus a decomposition. **Read alongside V4** |
| `docs/BACKCAST.md` | Counterfactual 2024→2026: where China would be today without distillation or algorithm diffusion (in-sample: the same window is used for calibration) |
| `docs/V3.md`, `docs/V4.md` | v3/v4 mechanics and their (pre-v5) results |
| `docs/LIT_DISTILL.md`, `docs/EVIDENCE.md` | Literature on distillation; evidence used to constrain *f* and China's compute |
| `docs/MECHANISTIC.md`, `docs/MC2.md` | v2 (flat distillation multiplier) results and robustness |
| `docs/REPORT.md`, `docs/WATER_SKIER.md`, `docs/RDCAP.md` | **Superseded** v1 "rope" model, where China's capability was a lagged floor on US capability. Kept for transparency |
| `docs/results/` | Raw result tables behind the docs |

## Headline results (with the caveats that matter)

v5: 2,068 history-matched worlds, no weights theft (a theft-on twin is in `mc3_theft.json` and the explorer). "Mainline" means nothing above AC is deployed. Details and intervals: `docs/RESULTS.md`.

- **With no US policy, China doesn't reach TED-AI first in any world** (0 of 2,068). Its lag at TED-AI is 13 [5, 64] months in the mainline (median [10, 90]). The leak channels pull China toward the US frontier but not past it.
- **Early pauses are nearly free; pauses at AC are not.** P(China first) for a 12-month pause from Jan 2027 is 0%, versus 5% at AC. For 24 months it's 3% versus 23% (mainline full-R&D pause at AC: 15%). The cost sits in fast timelines: with TED-AI by 2029, 12 / 24 months at AC give 14% / 60%. Deep R&D caps (≤ 10% of compute) give 6%.
- **The red team makes early pauses costly too** (12 months in 2027: 6–8%, mostly in slow-timeline worlds) and roughly doubles the cost of long pauses at AC (55–58%). No single red-team assumption does it; the combination does.
- **Pausing slows China:** during a 12-month US pause in 2027, China advances at 0.68× its no-pause pace, because its leak channels feed off US progress.
- **Security buys margin and makes pauses safer.** *(Old security ramp; the redesigned security levels are being rerun and these numbers will change.)* In the mainline, the hardening ramp from 2027 widens China's lag at TED-AI from 13 to 25 months for ~0.5 months of US delay, mostly by cutting the algorithm leak. With hardening, a lead-burn pause at AC buys ~19 months at 0% P(China first) (11–12 months at 1–3% under the red team).
- **The 2024–26 gap is a calibration target, not a prediction.** Worlds are kept only if they match Epoch's observed lead, so the match is in-sample. Given the priors, distillation plus algorithm diffusion account for ~10 of the ~17 months the US would otherwise lead by today.
- **Structural caveat inherited from the AIFM:** capability is cumulative effective compute dominated by the latest runs, and compute is exogenous (no revenue feedback or path dependence). This tilts toward pauses being cheap.

## Code map

| File | Role |
|---|---|
| `china_v4.py` | **Current simulator** (`simulate3`): all channels and levers above |
| `china_inputs.py` | v2/v3 simulator (`simulate2`) and the `lead_months` metric. `simulate3` reproduces it exactly when new features are off (`v4_check.py`) |
| `race.py` | v1 simulator (superseded), plus shared helpers: `load_reference`, `scaled`, `apply_rd_cap` |
| `fast_rate.py`, `fast_rate_check.py` | Scalar fast path for the AIFM rate function used by `simulate3` (~15x faster per world); the check script compares it to the original pointwise and end-to-end. `USCHINA_SLOW_RHS=1` switches back to the original |
| `nk.py`, `nk_mc.py` | AIFM reference runs; sampling from the AIFM's own distribution (`model_uncertain_thomas.yaml`) |
| `mc3.py` | **History-matched worlds** (ABC from 2024; writes `mc3.json`, which every later analysis reuses) |
| `observed_lead.py`, `data/` | Observed US–China lead from Epoch ECI scores (the calibration target) |
| `eci_backtest.py` | Weights for AIFM takeoff draws by fit to Epoch's ECI frontier |
| `mc_security.py` | Security decomposition: one hardening component at a time |
| `analysis_v5.py`, `run_v5.sh` | v5 tables with sampling intervals; full pipeline |
| `mc4.py`, `mc_redteam.py`, `mc_rt_decomp.py`, `backcast.py` | v4 levers, red team, decomposition, backcast |
| `mc2.py`, `decomp.py`, `e1_*.py`, `e2_pause.py`, `e3_rdcap.py`, `calib2.py` | v2 experiments |
| `viz_grid.py`, `viz_mc.py`, `build_widget.py`, `widget_template.html` | Precomputed run grid + calibrated-world cloud → the interactive explorer |
| `analyze_*.py`, `fig*.py`, `ms_table.py` | Tables and figures |
| `*.json` | Saved results. Rebuilding figures, tables and the widget from them takes seconds |

## Reproduce

Set up the AIFM environment as in the [top-level README](../README.md) (Python 3.13 also works), plus `matplotlib`. Then, from this folder:

`./run_v5.sh` runs everything below in order (~2.5 h on 4 cores), then `python analysis_v5.py > docs/results/v5_tables.md`.

```bash
python mc3.py 200          # history-matched worlds, ~35 min on 4 cores → mc3.json
python eci_backtest.py     # ECI backtest weights → eci_weights.json
python mc4.py              # v4 levers, ~12 min → mc4.json; analyze_mc4.py for tables
python mc_redteam.py       # red team, ~20 min
python backcast.py         # ~3 min (LAG0=10 for the sensitivity run)
python viz_grid.py && python viz_mc.py && python build_widget.py   # explorer, ~50 min
python fig_mc3.py mc3.json # figures → figures/
```

Seeds are fixed, so reruns reproduce the saved JSON.

**Why it's slow:** ~94% of the time goes to the AIFM's own `progress_rate_at_time`, called on scalars 2–3 times per 0.01-yr step, at ~0.9 ms per call. One world-policy run from 2024 to TED-AI is ~1 s, and a full Monte Carlo is a few thousand runs. v5 already replaced China's capability step with a closed-form equivalent (−33%) and stops runs once both sides pass TED-AI (−20–40%). The next big win would be batching many runs through a vectorized rate function: a rewrite of AIFM internals, not done here. The superseded v1 data (`results_*.json`, `nk_*.json`) isn't included; regenerate it with `scenarios.py` and `nk.py` if needed.

## Biggest open questions

- **The algorithm-implementation lag and the share *f*:** today's gap can't distinguish them from distillation strength. A weighted lineage study of Chinese frontier models would pin *f* down.
- **Whether distilled capability compounds into China's own training.** Here it doesn't, which probably under-credits distillation.
- **China's response to US policy.** It's passive except in the red team.
- **The security parameters:** all of them are guesses.

## License

The AIFM is MIT-licensed (`../LICENSE`, copyright its authors). The additions in this folder are released under the same MIT terms.
