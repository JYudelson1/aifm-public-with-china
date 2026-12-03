"""v3 joint Monte Carlo: gap-share (IFP-style) distillation + Plan-A algorithm siphon + AIFM takeoff draws.

Sample = AIFM parameter draw (the AIFM's own sampling distribution) x leak/China parameters from priors.
Calibration (rejection ABC, history matching): each world starts in 2024.0 with China's held capability L0 months
behind the US *public* frontier (L0 drawn from a wide prior), runs the no-policy history to 2026.9, and is kept only
if its public-vs-public lead matches Epoch's observed ECI lead (observed_lead.py) within TOL months on BOTH
  window 1: mean over 2024.5-2025.75 quarterly checkpoints (observed ~5.0 mo)
  window 2: mean over 2026.0-2026.9 checkpoints            (observed ~7.4 mo)
Public-vs-public = China's held capability vs the US frontier minus the US deploy lag (China's best models assumed
public on release). The future (2027+) is NOT constrained. Then every accepted world is run under each policy,
from 2024.0, so policy runs share the calibrated history. Output: mc3.json
"""
import json, sys, os, numpy as np, multiprocessing as mp
from china_v4 import simulate3 as simulate2, lead_months   # fast simulator; reproduces simulate2 exactly
import nk, nk_mc
from observed_lead import observed_leads

def _G_prior(r):
    return np.inf if r.random() < 0.3 else float(np.exp(r.uniform(np.log(1.0), np.log(20.0))))

PRIORS = dict(
    S0=lambda r: r.uniform(0.3, 0.6),                 # IFP: ~0.5 (Anthropic estimate; DeepSeek R1-distill 0.51); lower = agentic skills transfer worse
    cap_gap_G=_G_prior,                               # capacity-gap decay scale, OOMs (inf = IFP constant share)
    access_lag=lambda r: r.uniform(1 / 12, 3 / 12),   # API access ~days (CNAS) + student training 1-3 mo
    deploy_lag=lambda r: r.uniform(0.0, 3 / 12),      # US internal -> public
    algo_frac=lambda r: r.uniform(0.0, 1.0),          # Plan-A siphon of US software progress
    algo_lag=lambda r: r.uniform(2 / 12, 6 / 12),     # o1 -> R1-lite ~2 mo
    algo_boost=lambda r: False,                       # Plan A boost OFF in the mainline (its origin is arbitrary; see REVIEW)
    cn_comp=lambda r: float(np.exp(r.normal(np.log(0.06), np.log(2.5) / 1.2816))),   # frontier runs ~15-100x smaller
    cn_comp_growth=lambda r: r.uniform(-0.12, 0.0),
    cal_L0=lambda r: r.uniform(2.0, 12.0),            # China's held lag behind US public models at 2024.0, months (weakly observed)
)
# cn_comp is China's compute share in 2026 (the prior's meaning); the simulator gets the 2024 value, rolled back along the trend.
T0 = 2024.0
CH1 = [2024.5, 2024.75, 2025.0, 2025.25, 2025.5, 2025.75]
CH2 = [2026.0, 2026.25, 2026.5, 2026.75, 2026.9]
OBS1 = float(np.mean([o['lead'] for o in observed_leads(CH1)]))
OBS2 = float(np.mean([o['lead'] for o in observed_leads(CH2)]))
TOL = 1.5     # months, on each window mean (release-timing sawtooth + ECI noise; pre-registered before the rerun)

def init_state(lp):
    """Turn prior draws into simulator inputs: start date, 2024 compute share, and China's own-engine lag such that
    its held capability starts ~cal_L0 months behind US public models (linear approximation; ABC does the rest)."""
    lp['t0'] = T0
    lp['cn_comp_2026'] = lp['cn_comp']
    lp['cn_comp'] = lp['cn_comp_2026'] * 10 ** (-lp['cn_comp_growth'] * (2026.0 - T0))
    S0, dl, al = lp['S0'], lp['deploy_lag'], lp['access_lag']
    lp['cn_lag0'] = float(min(3.0, (lp['cal_L0'] / 12 + dl - S0 * (dl + al)) / (1 - S0)))
    return lp

def public_lead(o, lp, at):
    """US public frontier's lead over China's held capability, months (valid before any US policy or deploy cap)."""
    return lead_months(o, at=at) - 12 * lp['deploy_lag']
FIXED = dict(distill_mode='gapshare', distill_oom=0.0)
# Weights theft [NEW-param], drawn AFTER calibration (none observed to date, so calibration runs without it):
# Mainline (since 2026-12-02): NO weights theft. USCHINA_THEFT=1 restores the V7 hazard below (the explorer's theft toggle).
THEFT_ON = os.environ.get('USCHINA_THEFT', '') not in ('', '0')
THEFT = dict(
    theft_rate=lambda r: float(np.exp(r.uniform(np.log(0.05), np.log(0.5)))),   # events/yr from 2027, before US AC
    theft_ac_mult=lambda r: r.uniform(2.0, 5.0),                               # x once US has AC-level models (bigger prize)
    theft_e=lambda r: r.uniform(0.6, 0.98),                                    # share of the hazard removed by full hardening
)

def P(trig, dur, overhang=True): return dict(pause=dict(trigger=trig, dur=dur, kind='training', overhang=overhang))
SEC = lambda lp: dict(algo_frac=0.0, counter_c=0.9, deploy_lag=lp['deploy_lag'] + 0.5, theft_rate=0.0)
POLICIES = {
    'no policy':                               lambda lp: {},
    'pause 6 mo in 2027':                      lambda lp: P(2027.0, 0.5),
    'pause 12 mo in 2027':                     lambda lp: P(2027.0, 1.0),
    'pause 24 mo in 2027':                     lambda lp: P(2027.0, 2.0),
    'pause 12 mo in 2027, no overhang':        lambda lp: P(2027.0, 1.0, False),
    'pause 6 mo at US AC':                     lambda lp: P('AC', 0.5),
    'pause 12 mo at US AC':                    lambda lp: P('AC', 1.0),
    'pause 24 mo at US AC':                    lambda lp: P('AC', 2.0),
    'pause 12 mo at US AC, no overhang':       lambda lp: P('AC', 1.0, False),
    # later fixed start dates (an implementable policy: no actor knows its world's AC date in advance)
    'pause 6 mo from Jul 2027':                lambda lp: P(2027.5, 0.5),
    'pause 12 mo from Jul 2027':               lambda lp: P(2027.5, 1.0),
    'pause 24 mo from Jul 2027':               lambda lp: P(2027.5, 2.0),
    'pause 6 mo from Jan 2028':                lambda lp: P(2028.0, 0.5),
    'pause 12 mo from Jan 2028':               lambda lp: P(2028.0, 1.0),
    'pause 24 mo from Jan 2028':               lambda lp: P(2028.0, 2.0),
    'R&D ≤ 25%':                               lambda lp: dict(rd_cap=dict(start=2027.0, share=0.25)),
    'R&D ≤ 10%':                               lambda lp: dict(rd_cap=dict(start=2027.0, share=0.10)),
    'counter-distillation (90% data cut)':     lambda lp: dict(counter_c=0.9),
    'restricted deployment (+6 mo)':           lambda lp: dict(deploy_lag=lp['deploy_lag'] + 0.5),
    'algo leak closed (f=0)':                  lambda lp: dict(algo_frac=0.0),
    'full security (f=0, 90% cut, +6 mo)':     SEC,
    'full security + pause 24 mo at AC':       lambda lp: dict(SEC(lp), **P('AC', 2.0)),
    'full security + R&D ≤ 10%':               lambda lp: dict(SEC(lp), rd_cap=dict(start=2027.0, share=0.10)),
}
GRID = np.round(np.arange(2026.5, 2038.01, 0.25), 2)
EG = [2025.9, 2026.9, 2027.0, 2027.5, 2028.0, 2028.5, 2029.0, 2030.0]   # capability snapshots (for ECI slopes)
T_END, MAX_TRIES = 2045.0, 60
_SH = {}
def _winit(d, c): _SH['dists'], _SH['corr'] = d, c


def run_sample(i):
    rng = np.random.default_rng(np.random.SeedSequence([11, i]))
    sm = nk_mc.pmc._sample_parameter_dict(_SH['dists'], np.random.default_rng(np.random.SeedSequence(1000 + i)), _SH['corr'])
    mp_ = {k: v for k, v in sm.items() if k in set(_SH['dists'])}
    mp_.setdefault('horizon_extrapolation_type', nk_mc.mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', nk_mc.mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    try:
        ref, data = nk.ref_from_params(mp_)
    except Exception as e:
        return dict(i=i, err='aifm:' + repr(e)[:120])
    if ref['ac_time'] is None or ref['ted_ai_e'] is None:
        return dict(i=i, err='no AC/TED-AI')
    if not (2027.2 <= ref['ac_time'] <= 2042):
        return dict(i=i, err=f"AC {ref['ac_time']:.1f} out of range")
    for tries in range(1, MAX_TRIES + 1):
        lp = {k: f(rng) for k, f in PRIORS.items()}
        lp.update(FIXED)
        init_state(lp)
        o = simulate2(ref, data, t_end=2026.95, **lp)
        L = public_lead(o, lp, CH1 + CH2)
        m1, m2 = float(np.mean(L[:len(CH1)])), float(np.mean(L[len(CH1):]))
        if np.all(np.isfinite(L)) and abs(m1 - OBS1) <= TOL and abs(m2 - OBS2) <= TOL:
            break
    else:
        return dict(i=i, err='calibration rejected')
    rt = np.random.default_rng(np.random.SeedSequence([13, i]))
    lp.update({k: f(rt) for k, f in THEFT.items()}); lp['theft_seed'] = 20000 + i
    if not THEFT_ON: lp['theft_rate'] = 0.0   # draws kept (same RNG stream), hazard switched off
    return run_policies(i, ref, data, lp, m1, m2, L, tries)


def run_policies(i, ref, data, lp, m1, m2, L, tries):
    rate = ref['anchor_progress_rate']
    # ECI points per unit of progress (log10 effective compute), as the AIFM defines capability_ecis: the ECI trend's
    # 15 points/yr at its reference date (2026.525) divided by the progress rate there.
    _tt, _pp = np.asarray(ref['times']), np.asarray(ref['progress'])
    ppp = 15.0 / float((np.interp(2026.625, _tt, _pp) - np.interp(2026.425, _tt, _pp)) / 0.2)
    res = dict(i=i, ac=ref['ac_time'], ted=ref['ted_ai_time'], leak={k: (None if (isinstance(v, float) and not np.isfinite(v)) else v) for k, v in lp.items()},
               tries=tries, cal=dict(m1=m1, m2=m2, path=[float(x) for x in L]), ppp=ppp, pol={})
    for name, fn in POLICIES.items():
        kw = dict(lp); kw.update(fn(lp))
        try:
            o = simulate2(ref, data, t_end=T_END, **kw)
        except Exception as e:
            res['pol'][name] = dict(err=repr(e)[:120]); continue
        m = o['milestones']['TED-AI']; u, c = m['us'], m['cn_held']
        gap = None
        if u is not None:
            j = np.searchsorted(o['t'], u); gap = float((o['E_us'][j] - o['E_held'][j]) / rate)
        lead = lead_months(o, at=list(GRID)); tg = o['t'][-1]
        if name == 'no policy':
            res['pub_lead'] = {str(a): float(x) for a, x in zip([2026.9, 2027.5, 2028.0, 2029.0], public_lead(o, lp, [2026.9, 2027.5, 2028.0, 2029.0]))}
        if name == 'no policy': base = o
        tp = o['pause_start']
        end = None; pace = None
        if tp is not None:
            end = float(lead_months(o, at=[tp + kw['pause']['dur'] - 0.01])[0])
            # China's pace during the pause: its held-capability growth over [tp, tp+dur] vs the no-policy run's over the same window
            a, b = tp, tp + kw['pause']['dur']
            if b <= min(o['t'][-1], base['t'][-1]):
                dp = float(np.interp(b, o['t'], o['E_held']) - np.interp(a, o['t'], o['E_held']))
                db = float(np.interp(b, base['t'], base['E_held']) - np.interp(a, base['t'], base['E_held']))
                pace = dict(t0=float(a), dE_pause=dp, dE_base=db, ratio=(dp / db if db > 1e-9 else None))
        ms = o['milestones']
        res['pol'][name] = dict(ted_us=u, ted_cn=c, ac_us=ms['AC']['us'], ac_cn=ms['AC']['cn_held'], n_thefts=len(o['thefts']),
                                gap_py=gap, lead_at_pause_end=end, cn_pace=pace,
                                E={k: [float(np.interp(g, o['t'], o[k])) if g <= tg else None for g in EG] for k in ('E_us', 'E_held', 'E_cn')},
                                lead=[float(x) if g <= tg else None for x, g in zip(lead, GRID)],
                                ever_ahead=bool((o['E_held'] > np.maximum.accumulate(o['E_us']) + 1e-6).any()))
    return res


def rerun_world(s):
    """Re-run the policies of an already-calibrated world (from an earlier mc3.json) with the current theft setting.
    Calibration doesn't involve theft, so the accepted worlds and their leak draws are unchanged."""
    if 'err' in s: return s
    i = s['i']
    sm = nk_mc.pmc._sample_parameter_dict(_SH['dists'], np.random.default_rng(np.random.SeedSequence(1000 + i)), _SH['corr'])
    mp_ = {k: v for k, v in sm.items() if k in set(_SH['dists'])}
    mp_.setdefault('horizon_extrapolation_type', nk_mc.mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', nk_mc.mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    ref, data = nk.ref_from_params(mp_)
    lp = dict(s['leak']); lp['cap_gap_G'] = np.inf if lp['cap_gap_G'] is None else lp['cap_gap_G']
    rt = np.random.default_rng(np.random.SeedSequence([13, i]))
    lp.update({k: f(rt) for k, f in THEFT.items()}); lp['theft_seed'] = 20000 + i
    if not THEFT_ON: lp['theft_rate'] = 0.0
    c = s['cal']
    return run_policies(i, ref, data, lp, c['m1'], c['m2'], np.array(c['path']), s['tries'])


if __name__ == '__main__':
    dists, corr = nk_mc.load_dists()
    if sys.argv[1] == '--from':   # python mc3.py --from old_mc3.json : same calibrated worlds, current theft setting
        old = json.load(open(sys.argv[2]))['samples']
        with mp.Pool(4, initializer=_winit, initargs=(dists, corr)) as pool:
            R = pool.map(rerun_world, old, chunksize=4)
    else:
        N = int(sys.argv[1])
        with mp.Pool(4, initializer=_winit, initargs=(dists, corr)) as pool:
            R = pool.map(run_sample, range(N), chunksize=1)
    json.dump(dict(grid=list(GRID), eg=EG, policies=list(POLICIES), samples=R), open(os.environ.get('OUT', 'mc3.json'), 'w'))
    ok = [r for r in R if 'err' not in r]
    from collections import Counter
    print('accepted', len(ok), 'of', len(R), Counter(r['err'].split(':')[0] if 'AC' not in r['err'] else 'AC out of range' for r in R if 'err' in r))
    print(f'observed window means: {OBS1:.2f}, {OBS2:.2f} mo; tolerance {TOL}')
    for k in ['S0', 'algo_frac', 'algo_lag', 'access_lag', 'deploy_lag', 'cn_comp_2026', 'cn_comp_growth', 'cal_L0']:
        v = np.array([float(r['leak'][k]) for r in ok])
        print(f'  posterior {k}: 10/50/90 = {np.percentile(v, [10, 50, 90]).round(3)}')
    G = [r['leak']['cap_gap_G'] for r in ok]
    print('  posterior G: share inf', np.mean([g is None for g in G]).round(2), ' finite median', np.median([g for g in G if g is not None]).round(2))
