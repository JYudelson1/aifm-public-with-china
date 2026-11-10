# Reverse-engineering f from evidence on Chinese AI progress

**Question:** can present-day evidence about where Chinese progress comes from pin down f, the fraction of US algorithmic progress China captures?

**Answer:** partly.
- **f maps almost 1:1 onto an empirically researchable quantity:** the share of China's algorithmic progress that is US-derived.
- **Today's lag constrains only a combination of f and distillation (δ).**
- **The compute evidence says China needs a lot of help** from leaks, distillation or genuine efficiency.

## 1. Evidence gathered (Nov 2026 searches; see sources)

| fingerprint | evidence | what it constrains |
|---|---|---|
| capability lag | Chinese models trail the US frontier by **~7 months** (avg; min 4, max 14) on Epoch's ECI | f + δ jointly (current calibration target) |
| training compute | Frontier Chinese pretraining ≈ **3–6e24 FLOP** (DeepSeek-V3, Kimi K2: 6ND estimates). US: GPT-4o ~4–8e25; Grok 4 ~5e26 (Epoch). → **~15–100× less** | China compute (was 0.15×; evidence suggests ~0.03–0.15×) |
| replication lag | o1 (Sep 2024) → DeepSeek R1-Lite preview **~2 months**; ~10 Chinese o1-style models within 4 months, *without* o1's hidden chain of thought. GPT-4-class replication took **12–18 months** | algo implementation lag ≈ 2–6 months now, mostly existence-proof/idea diffusion |
| technique origin | No systematic lineage study found. Genuinely Chinese: MLA, GRPO, fine-grained/shared-expert MoE, aux-loss-free balancing, FP8 training at scale. Foundations mostly US/Western: transformer, MoE, RLHF/PPO, multi-token prediction, the reasoning-RL paradigm | f < 1 but substantial |
| distillation | Anthropic (Feb 2026): DeepSeek, Moonshot, MiniMax used ~24k fraudulent accounts and **16M Claude exchanges** targeting agentic coding/tool use; Alibaba/Qwen **28.8M exchanges** in 6 weeks (Jun 2026); OpenAI memo re DeepSeek. Company allegations, unaudited | δ substantial |

## 2. Back-of-envelope: the compute residual (AIFM mainline rates)
1. Around 2026 the AIFM has training compute growing ~0.6 OOM/yr and software ~1.0 OOM/yr. A 7-month lag ≈ **0.9 OOM** of effective compute.
2. If China trains with **1.2–2.0 OOM less** compute, its algorithms + distillation must be **0.3–1.1 OOM ahead** of current US software.
3. The AIFM's research production function can't generate that from China's own research on less compute. So ~1–2 OOM of effective compute must come from leaks, distillation, or real Chinese efficiency that the AIFM doesn't capture.

Caveats:
- Cross-lab compute-at-equal-capability is confounded: overtraining for inference, multimodality, and benchmark targeting (which distillation inflates).
- US compute figures are uncertain.

## 3. Evidence-informed recalibration (`mc2.py`, `PRIOR=evidence`; 89 of 120 AIFM draws accepted)
**Priors:**
- f ~ U(0, 1)
- algo lag ~ U(2, 6) mo
- δ ~ U(0, 2) OOM
- China compute ~ lognormal, median 0.06×, 80% CI ≈ 0.03–0.15×
- China compute trend ~ U(−0.12, 0) OOM/yr
- Plan A boost on/off 50/50

**Target:** US lead of 4–12 months in 2027 and 2028.

**Posterior (10/50/90):** f 0.14 / **0.54** / 0.87, i.e. **barely updated from the prior**; δ 0.32 / 0.94 / 1.46; China compute 0.03 / 0.06 / 0.13.
- corr(f, δ) = −0.46: they substitute. Today's gap pins their combined effect, not each one.
- **Model-implied US-derived share of China's 2026–28 algorithmic progress: 0.21 / 0.56 / 0.78.** This is ≈ f, so the share is the quantity to go measure.

**China's lag at TED-AI (months) · P(China first), evidence prior:**

| policy | lag | P(China first) |
|---|---|---|
| no policy | 6 [−6, 38] | 16% |
| pause 12 mo in 2027, buildout paused too | 5 [−11, 28] | 17% |
| pause 12 mo at US AC | 5 [−14, 37] | 30% |
| pause 24 mo at US AC | 3 [−20, 29] | 43% |
| R&D ≤ 10% of compute | 3 [−28, 9] | 31% |
| algo leak closed (f = 0) | 43 [18, 99] | 0% |

Lags are worse for the US than under the original priors, mainly because realistic Chinese compute is lower, so more of China's position must come from leakage.

**Conditional on what you believe the US-derived share is** (median lag · P(China first); n ≈ 20–37 per row, noisy):

| US-derived share | no policy | pause 24 mo at AC | R&D ≤ 10% | leak closed |
|---|---|---|---|---|
| < 0.3 | 13 mo · 0% | 8 mo · 30% | 3 mo · 11% | 31 mo · 0% |
| 0.3–0.6 | 6 mo · 19% | −1 mo · 53% | 2 mo · 35% | 41 mo · 0% |
| > 0.6 | 6 mo · 22% | 4 mo · 41% | 3 mo · 37% | 52 mo · 0% |

## 4. What would actually pin down f
1. **A lineage study** of Chinese frontier tech reports (DeepSeek-V3/R1/V3.2, Qwen3, Kimi K2, GLM, MiniMax). Classify each technique by origin, and **weight by estimated efficiency contribution** (ablation results in the reports, or Epoch-style algorithmic-progress decompositions), not by count. The weighted US-origin share ≈ f.
2. **A replication-lag time series** for paradigm shifts (GPT-4 → 12–18 mo; o1 → 2–4 mo; agentic coding?). That's the implementation lag, the parameter that sets the TED-AI lag.
3. **Distillation value (δ):** ablations like DeepSeek's R1-distill result (distilling into a smaller model beat large-scale RL on it). Convert "N million teacher exchanges" into equivalent training compute.
4. **Separate *published/diffused* ideas from *stolen* ones within f.** Security can only close the stolen part. Existence-proof diffusion (o1 → R1 in ~2 months without its chain of thought) sets a floor on f that no security level removes, so "f = 0" is not a reachable policy.
