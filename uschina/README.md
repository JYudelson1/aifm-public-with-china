# US–China AI lead under US pauses, slowdowns and security

An extension of the [AI Futures Model](../README.md) (AIFM). It asks:

- What happens to the US–China AI gap if the US pauses, slows down, or hardens security?
- How much of China's position comes from leaked algorithms, distillation and stolen weights?

**Everything in this folder is new. The AIFM code outside it is unmodified.** The AI Futures Project has not reviewed or endorsed this work.

Interactive explorer: `widget/uschina_lead_explorer.html` (open it in a browser). `widget/uschina_lead_explorer_LW.html` is the same page as a standalone document for LessWrong's custom-widget embed.

## What the model does

Both countries run the AIFM's own progress equations (`progress_model.progress_rate.progress_rate_at_time`) on their own input series. China is coupled to the US only through explicit channels, each acting on an AIFM input or state:

| Channel | Where it enters | Source |
|---|---|---|
| Algorithm diffusion/theft | China's research stock gains a share *f* of each US software gain, with an implementation lag | the AIFM's own Plan A theft mechanism (`plan_a_covert_proj/sim.py`) |
| Distillation | China's usable capability = own level + share *S* of the gap to the **deployed** US model, with capacity-gap decay | IFP, *How to Increase America's AI Lead Over China* (2026); Busbridge et al., *Distillation Scaling Laws* (2025) |
| Stolen weights | China holds the model and runs its research at that model's automation level, on its own inference compute | AIFM mechanics |
| Compute | China's input series (share of the US leader's compute, with a trend) | Epoch AI estimates |

US levers:
- **Pauses:** training-only or full R&D; with or without the chip buildout continuing; fixed length, or "pause at AC while the lead exceeds M months".
- **R&D compute caps.**
- **Security hardening** as a ramp that cuts the algorithm leak toward an un-closable floor, adds implementation delay, degrades distillation and costs US inputs.
- **A deployment cap** (nothing above AC is public).

Leak parameters aren't identified by data individually. They're drawn from priors and kept only if the no-policy US lead in 2027–28 is 4–12 months (Epoch ECI: ~7 months). That's rejection ABC over the AIFM's own parameter distribution.

## Read these first

| Doc | What |
|---|---|
| `docs/ASSUMPTIONS.md` | **Every assumption, tagged AIFM / AIFM-PlanA / external / NEW**, with how much each matters |
| `docs/V4.md` | Mainline-world levers: deployment cap, fractional hardening, lead-burn pause |
| `docs/REDTEAM.md` | Pre-specified pause-unfriendly assumptions, plus a decomposition. **Read alongside V4** |
| `docs/BACKCAST.md` | 2023→2026 backcast: where China would be without distillation or algorithm diffusion (also an out-of-sample check) |
| `docs/V3.md` | Gap-share distillation, with milestone dates and 90% intervals per policy |
| `docs/LIT_DISTILL.md`, `docs/EVIDENCE.md` | Literature on distillation; evidence used to constrain *f* and China's compute |
| `docs/MECHANISTIC.md`, `docs/MC2.md` | v2 (flat distillation multiplier) results and robustness |
| `docs/REPORT.md`, `docs/WATER_SKIER.md`, `docs/RDCAP.md` | **Superseded** v1 "rope" model, where China's capability was a lagged floor on US capability. Kept for transparency |
| `docs/results/` | Raw result tables behind the docs |

## Headline results (with the caveats that matter)

- **Today's ~7-month gap emerges from the model.** Run 2023→2026, it settles at 7–8 months from either a 7- or 10-month start (`docs/BACKCAST.md`).
- **Security that closes most of the algorithm leak is the biggest lever.** With nothing above AC deployed, hardening takes P(China first to TED-AI) from 18% to 3% (baseline assumptions) or 22% to 11% (red team).
- **Long pauses at AC and deep R&D caps are costly under every assumption set** (P(China first) 50–83%).
- **Whether *early* pauses are cheap depends jointly on two things:** (a) the chip buildout continuing during the pause, and (b) China not accelerating while the US waits. Under baseline assumptions a 12-month pause in 2027 barely matters (19% vs 18%). Under the red team it's 43%. No single assumption flips it; the combination does.
- **Structural caveat inherited from the AIFM:** capability is cumulative effective compute dominated by the latest runs, and compute is exogenous (no revenue feedback or path dependence). This tilts toward pauses being cheap.

## Code map

| File | Role |
|---|---|
| `china_v4.py` | **Current simulator** (`simulate3`): all channels and levers above |
| `china_inputs.py` | v2/v3 simulator (`simulate2`) and the `lead_months` metric. `simulate3` reproduces it exactly when new features are off (`v4_check.py`) |
| `race.py` | v1 simulator (superseded), plus shared helpers: `load_reference`, `scaled`, `apply_rd_cap` |
| `nk.py`, `nk_mc.py` | AIFM reference runs; sampling from the AIFM's own distribution (`model_uncertain_thomas.yaml`) |
| `mc3.py` | **Calibrated worlds** (ABC; writes `mc3.json`, which most later analyses reuse) |
| `mc4.py`, `mc_redteam.py`, `mc_rt_decomp.py`, `backcast.py` | v4 levers, red team, decomposition, backcast |
| `mc2.py`, `decomp.py`, `e1_*.py`, `e2_pause.py`, `e3_rdcap.py`, `calib2.py` | v2 experiments |
| `viz_grid.py`, `viz_mc.py`, `build_widget.py`, `widget_template.html` | Precomputed run grid + calibrated-world cloud → the interactive explorer |
| `analyze_*.py`, `fig*.py`, `ms_table.py` | Tables and figures |
| `*.json` | Saved results. Rebuilding figures, tables and the widget from them takes seconds |

## Reproduce

Set up the AIFM environment as in the [top-level README](../README.md) (Python 3.13 also works), plus `matplotlib`. Then, from this folder:

```bash
python mc3.py 160          # calibrated worlds, ~30 min on 4 cores → mc3.json
python mc4.py              # v4 levers, ~12 min → mc4.json; analyze_mc4.py for tables
python mc_redteam.py       # red team, ~20 min
python backcast.py         # ~3 min (LAG0=10 for the sensitivity run)
python viz_grid.py && python viz_mc.py && python build_widget.py   # explorer, ~50 min
python fig_mc3.py mc3.json # figures → figures/
```

Seeds are fixed, so reruns reproduce the saved JSON. The superseded v1 data (`results_*.json`, `nk_*.json`) isn't included; regenerate it with `scenarios.py` and `nk.py` if needed.

## Biggest open questions

- **The algorithm-implementation lag and the share *f*:** today's gap can't distinguish them from distillation strength. A weighted lineage study of Chinese frontier models would pin *f* down.
- **Whether distilled capability compounds into China's own training.** Here it doesn't, which probably under-credits distillation.
- **China's response to US policy.** It's passive except in the red team.
- **The security parameters:** all of them are guesses.

## License

The AIFM is MIT-licensed (`../LICENSE`, copyright its authors). The additions in this folder are released under the same MIT terms.
