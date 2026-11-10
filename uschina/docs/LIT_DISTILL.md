# Existing attempts to model distillation in the US–China race

Read in full unless noted, Nov 2026.

**Couldn't read** (sites return 403 to this container):
- RAND, *Countering Model Distillation* (Vermeer & Jackson);
- the NSA/FBI/CISA advisory AA26-251a (Sep 2026).

**Not yet read:** Anthropic's *2028: Two scenarios for global AI leadership* (May 2026).

## The one real quantitative model: IFP, *How to Increase America's AI Lead Over China* (Fist, Adamson, Pilz; Oct 19 2026)
- **Model** (their Appendix 2): **Lead = (1 − S) · K · log10(CR_train)**.
  - CR_train = US/China frontier training-compute ratio, ≈16× (Pilz 2026, forthcoming).
  - K ≈ 10.8 months of lead per 10× compute, absent distillation.
  - S = the share of the lead recaptured by distillation.
- **S ≈ 0.5, from two independent anchors:**
  - A senior Anthropic executive's estimate: a 6–9 month lead that would be 12–18 months without distillation.
  - DeepSeek-R1's same-base experiment: Qwen2.5-32B fine-tuned on 800k R1 reasoning samples (API-like text + chain of thought) vs own large-scale RL closed 3.35 of 6.55 ECI points to the teacher → S ≈ 0.51.
  - They say this "should not be taken as a robust validation."
- **Without distillation, 16× compute ≈ 13 months of lead; with it, 6.5.** Distillation ≈ China having 4× more chips; at 100× compute it's ≈ 10×.
- **Data scaling:** capability from distillation scales with log(harvested data). Cutting a fraction c of harvested data reduces S by 0.25 · log10(1/(1−c)) · S.
- **Structural claims:**
  - Distillation recovers a *share of the gap*, so it grows with the US lead.
  - It can never create a Chinese lead.
  - Compute controls and counter-distillation are complements.
- **Assumes equal US/China algorithmic efficiency** (≈ our f → 1): "techniques… spread quickly through publications, open-weight releases, corporate espionage, and researcher mobility."
- **Static:** no takeoff or AI-R&D feedback, which they flag as a key limitation.

## ML grounding: Busbridge et al., *Distillation Scaling Laws* (Apple, ICML 2025)
- L_S = L_T + (teacher-dependent factor) · (A/N_S^α′ + B/D_S^β′)^γ′, as a broken power law in L_T. **As student capacity grows, the student approaches the teacher**; students rarely exceed it.
- **Capacity gap:** a teacher that is too strong relative to the student *hurts*.
- **Distillation only beats supervised training below a student-compute threshold:** "Supervised learning always outperforms distillation given enough student compute or tokens."
- **Limits:**
  - Logit distillation on C4 pretraining loss only, at 143M–12.6B parameters.
  - Sequence-level / API (text-only) distillation is not verified: "we cannot be absolutely sure."
  - Reasoning and agentic skills are not measured.

## Policy reports (mechanisms + numbers, not models)
**CNAS, *Adversarial Distillation*** (Scanlon & Hayum, Jun 2 2026):
- **Volume:** 16M Claude exchanges ≈ **150–400B tokens** (Lambert's estimate), "orders of magnitude" more than R1's ~6.4B-token SFT set (Epoch).
- **Speed:** MiniMax **redirected ~half its traffic to a new Claude model within 24 h**.
- **Compute:** distillation "spares Chinese developers' own limited compute"; export controls "constrain the computing power available to absorb distilled outputs."
- **Measurement:** uplift **can't be measured from outside**. It would need a with/without replication costing hundreds of millions of dollars. The pattern of strong SWE-Bench but weak ARC-AGI scores fits both distillation and STEM prioritization.

**Just Security** (Khawam, Mar 30 2026):
- **Distillation isn't only SFT data:** DeepSeek reportedly used Claude **as a reward model for RL**; MiniMax ran >13M exchanges targeting agentic coding.
- **Uplift varies with** "the distilling lab's ability to integrate the resulting data into its own pipeline."

**AI Futures Project, *Why America Wins*** (Apr 24 2025): "Algorithmic secrets are leaky"; "algorithmic advances are partly bottlenecked by compute." It doesn't model distillation.

**LessWrong, *Reevaluating AI-2027*:**
- Distillation narrows *benchmark* gaps (GLM-5.2 ≈ Opus 4.7 on some benchmarks) more than *agentic time-horizon* gaps (METR: Kimi K2 Thinking ≈ Claude 3.7 Sonnet, ~9 months).
- Distillation is "bottlenecked on the rate at which *Chinese* models learn, if not outright at their capacities."

**GovAI, Pilz, Heim & Brown, *Increased Compute Efficiency and the Diffusion of AI Capabilities* (2023):**
- Conceptual framework: an "access effect" (falling costs let more actors reach a capability) vs a "performance effect" (large compute investors keep the frontier).
- A pause "is likely only effective when few actors have access."
- No distillation model.

## Proposed respec of our distillation channel (replace the flat +δ OOM)
1. **Gap-share (IFP):** China's *held* capability = E_own + S · max(0, E_teacher(t − L) − E_own), in AIFM log-effective-compute units. China's research runs at the held level, so distilled helpers count. Calibrate S₀ ≈ 0.5, range 0.3–0.6; the lower end reflects agentic and R&D-relevant skills transferring worse than benchmarks.
2. **Capacity-gap decay (Busbridge, LessWrong):** S = S₀ / (1 + gap/G), where gap = teacher − student in OOMs. G is unknown, so sweep it (e.g. 2, 4 OOM, ∞ = IFP). This matters most in takeoff, when the US teacher races far ahead.
3. **Lag:**
   - API access lag is days (CNAS);
   - plus the student's fine-tune/RL time, ~1–3 months;
   - plus the US internal→public deploy lag (restricted deployment lengthens it).
4. **Counter-distillation lever (IFP):** a cut c in harvested data → S × (1 − 0.25 · log10(1/(1−c))).
5. **Implication for f:** IFP's calibration assumes equal algorithmic efficiency (f ≈ 1). With gap-share distillation in place, the ABC recalibration will likely push f up or δ-equivalent down. That needs rerunning.
