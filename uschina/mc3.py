"""v3 joint Monte Carlo: gap-share (IFP-style) distillation + Plan-A algorithm siphon + AIFM takeoff draws.

Sample = AIFM parameter draw (the AIFM's own sampling distribution) x leak/China parameters from priors,
kept only if the no-policy held-capability US lead is 4-12 months in both 2027.0 and 2028.0 (rejection ABC).
Then every accepted sample is run under each policy. Output: mc3.json
"""
import json, sys, os, numpy as np, multiprocessing as mp
from china_inputs import simulate2, lead_months
import nk, nk_mc

def _G_prior(r):
    return np.inf if r.random() < 0.3 else float(np.exp(r.uniform(np.log(1.0), np.log(20.0))))

PRIORS = dict(
    S0=lambda r: r.uniform(0.3, 0.6),                 # IFP: ~0.5 (Anthropic estimate; DeepSeek R1-distill 0.51); lower = agentic skills transfer worse
    cap_gap_G=_G_prior,                               # capacity-gap decay scale, OOMs (inf = IFP constant share)
    access_lag=lambda r: r.uniform(1 / 12, 3 / 12),   # API access ~days (CNAS) + student training 1-3 mo
    deploy_lag=lambda r: r.uniform(0.0, 3 / 12),      # US internal -> public
    algo_frac=lambda r: r.uniform(0.0, 1.0),          # Plan-A siphon of US software progress
    algo_lag=lambda r: r.uniform(2 / 12, 6 / 12),     # o1 -> R1-lite ~2 mo
    algo_boost=lambda r: bool(r.random() < 0.5),
    cn_comp=lambda r: float(np.exp(r.normal(np.log(0.06), np.log(2.5) / 1.2816))),   # frontier runs ~15-100x smaller
    cn_comp_growth=lambda r: r.uniform(-0.12, 0.0),
)
FIXED = dict(distill_mode='gapshare', distill_oom=0.0)

def P(trig, dur, overhang=True): return dict(pause=dict(trigger=trig, dur=dur, kind='training', overhang=overhang))
SEC = lambda lp: dict(algo_frac=0.0, counter_c=0.9, deploy_lag=lp['deploy_lag'] + 0.5)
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
T_END, MAX_TRIES = 2045.0, 40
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
        lp['cn_lag0'] = float(min(2.0, 0.58 / (1 - lp['S0'])))   # own-engine lag so held capability starts ~7 mo behind
        o = simulate2(ref, data, t_end=2028.05, **lp)
        L = lead_months(o, at=[2027.0, 2028.0])
        if np.all(np.isfinite(L)) and np.all((L >= 4) & (L <= 12)):
            break
    else:
        return dict(i=i, err='calibration rejected')
    rate = ref['anchor_progress_rate']
    res = dict(i=i, ac=ref['ac_time'], ted=ref['ted_ai_time'], leak={k: (None if (isinstance(v, float) and not np.isfinite(v)) else v) for k, v in lp.items()},
               tries=tries, cal=[float(x) for x in L], pol={})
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
        tp = o['pause_start']
        end = None
        if tp is not None:
            end = float(lead_months(o, at=[tp + kw['pause']['dur'] - 0.01])[0])
        res['pol'][name] = dict(ted_us=u, ted_cn=c, gap_py=gap, lead_at_pause_end=end,
                                lead=[float(x) if g <= tg else None for x, g in zip(lead, GRID)],
                                ever_ahead=bool((o['E_held'] > np.maximum.accumulate(o['E_us']) + 1e-6).any()))
    return res


if __name__ == '__main__':
    N = int(sys.argv[1])
    dists, corr = nk_mc.load_dists()
    with mp.Pool(4, initializer=_winit, initargs=(dists, corr)) as pool:
        R = pool.map(run_sample, range(N), chunksize=1)
    json.dump(dict(grid=list(GRID), policies=list(POLICIES), samples=R), open(os.environ.get('OUT', 'mc3.json'), 'w'))
    ok = [r for r in R if 'err' not in r]
    from collections import Counter
    print('accepted', len(ok), 'of', N, Counter(r['err'].split(':')[0] if 'AC' not in r['err'] else 'AC out of range' for r in R if 'err' in r))
    for k in ['S0', 'algo_frac', 'algo_lag', 'access_lag', 'deploy_lag', 'cn_comp', 'cn_comp_growth']:
        v = np.array([float(r['leak'][k]) for r in ok])
        print(f'  posterior {k}: 10/50/90 = {np.percentile(v, [10, 50, 90]).round(3)}')
    G = [r['leak']['cap_gap_G'] for r in ok]
    print('  posterior G: share inf', np.mean([g is None for g in G]).round(2), ' finite median', np.median([g for g in G if g is not None]).round(2))
