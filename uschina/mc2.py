"""Joint Monte Carlo for the mechanistic (v2) model.

Each sample = one AIFM parameter draw (the AIFM's own sampling distribution, as in nk_mc.py)
x one draw of the NEW leak/China parameters from wide priors, kept only if the no-policy run
reproduces the observed present-day gap (US lead 4-12 months at both 2027.0 and 2028.0;
Epoch ECI: ~7 months on average, range 4-14). Rejection sampling = simple ABC.

Then every accepted sample is run under each policy. Output: mc2.json
"""
import json, sys, numpy as np, multiprocessing as mp
from china_inputs import simulate2, lead_months
import nk, nk_mc

PRIORS = dict(
    algo_frac=lambda r: r.uniform(0.0, 0.9),                    # Plan-A mechanism; Plan A's elicited 80% CI 0.36-0.90
    algo_lag=lambda r: r.uniform(0.0, 1.0),                     # yrs, implementation lag for stolen algorithms
    algo_boost=lambda r: bool(r.random() < 0.5),                # Plan A's boost term on/off
    distill_oom=lambda r: r.uniform(0.0, 1.0),                  # OOMs of effective-compute multiplier from US outputs
    cn_comp=lambda r: float(np.exp(r.normal(np.log(0.15), np.log(2.0) / 1.2816))),  # 80% CI ~[0.075, 0.30]
    cn_comp_growth=lambda r: r.uniform(-0.12, 0.0),             # OOM/yr relative to US
)
POLICIES = {
    'no policy':                                dict(),
    'pause 12 mo in 2027 (chips keep coming)':  dict(pause=dict(trigger=2027.0, dur=1.0, kind='training', overhang=True)),
    'pause 12 mo in 2027, no overhang':         dict(pause=dict(trigger=2027.0, dur=1.0, kind='training', overhang=False)),
    'pause 12 mo at US AC':                     dict(pause=dict(trigger='AC', dur=1.0, kind='training', overhang=True)),
    'pause 24 mo at US AC':                     dict(pause=dict(trigger='AC', dur=2.0, kind='training', overhang=True)),
    'R&D mandate 25% (from 2027)':              dict(rd_cap=dict(start=2027.0, share=0.25)),
    'R&D mandate 10% (from 2027)':              dict(rd_cap=dict(start=2027.0, share=0.10)),
    'algo leak closed (f=0), no policy':        dict(algo_frac=0.0),
    'algo leak closed + pause 24 mo at AC':     dict(algo_frac=0.0, pause=dict(trigger='AC', dur=2.0, kind='training', overhang=True)),
    'algo leak closed + R&D mandate 10%':       dict(algo_frac=0.0, rd_cap=dict(start=2027.0, share=0.10)),
}
import os
if os.environ.get('PRIOR') == 'wide_delta':
    PRIORS['distill_oom'] = lambda r: r.uniform(0.0, 2.0)
elif os.environ.get('PRIOR') == 'evidence':
    PRIORS.update(
        algo_frac=lambda r: r.uniform(0.0, 1.0),
        algo_lag=lambda r: r.uniform(2 / 12, 6 / 12),            # o1 -> R1-lite ~2 mo; ~10 Chinese o1-style models within 4 mo
        distill_oom=lambda r: r.uniform(0.0, 2.0),               # large-scale campaigns (Anthropic/OpenAI allegations)
        cn_comp=lambda r: float(np.exp(r.normal(np.log(0.06), np.log(2.5) / 1.2816))),  # frontier runs ~15-100x smaller
    )
    _MAX_TRIES = 40
elif os.environ.get('PRIOR') == 'low_f':
    PRIORS['algo_frac'] = lambda r: r.uniform(0.0, 0.3)
    PRIORS['distill_oom'] = lambda r: r.uniform(0.0, 2.0)
if os.environ.get('POLS'):
    POLICIES = {k: v for k, v in POLICIES.items() if k in os.environ['POLS'].split('|')}
GRID = np.round(np.arange(2026.5, 2038.01, 0.25), 2)
T_END = 2045.0
MAX_TRIES = 12
try:
    MAX_TRIES = _MAX_TRIES
except NameError:
    pass


def run_sample(i):
    nk_mc._D.update(_SH)
    rng = np.random.default_rng(np.random.SeedSequence([7, i]))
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
    # ABC: draw leak params until the no-policy present-day gap matches
    for tries in range(1, MAX_TRIES + 1):
        lp = {k: f(rng) for k, f in PRIORS.items()}
        o = simulate2(ref, data, t_end=2028.05, **lp)
        L = lead_months(o, at=[2027.0, 2028.0])
        if np.all(np.isfinite(L)) and np.all((L >= 4) & (L <= 12)):
            break
    else:
        return dict(i=i, err='calibration rejected', tries=MAX_TRIES)
    rate = ref['anchor_progress_rate']
    r_sw = ref['r_software']; tt = o['t']
    sw_us = lambda y: r_sw * np.log10(np.exp(np.interp(y, ref['times'], np.log(ref['RS']))))
    lag_ = lp['algo_lag']
    d_us = sw_us(2028.0 - lag_) - sw_us(2026.0 - lag_)            # US software OOMs China could siphon over 2026-28
    d_cn = r_sw * (np.log10(np.interp(2028.0, tt, o['RS_cn'])) - np.log10(o['RS_cn'][0]))
    share_us = float(lp['algo_frac'] * d_us / d_cn) if d_cn > 0 else float('nan')
    res = dict(i=i, share_us=share_us, d_sw_us=float(d_us), d_sw_cn=float(d_cn), ac=ref['ac_time'], ted=ref['ted_ai_time'], leak=lp, tries=tries, cal=[float(x) for x in L], pol={})
    for name, pk in POLICIES.items():
        kw = dict(lp); kw.update(pk)
        try:
            o = simulate2(ref, data, t_end=T_END, **kw)
        except Exception as e:
            res['pol'][name] = dict(err=repr(e)[:120]); continue
        m = o['milestones']['TED-AI']
        u, c = m['us'], m['cn_held']
        gap = None
        if u is not None:
            j = np.searchsorted(o['t'], u); gap = float((o['E_us'][j] - o['E_held'][j]) / rate)
        lead = lead_months(o, at=list(GRID))
        tg = o['t'][-1]
        lead = [float(x) if g <= tg else None for x, g in zip(lead, GRID)]
        res['pol'][name] = dict(ted_us=u, ted_cn=c, gap_py=gap, lead=lead,
                                ever_ahead=bool((o['E_held'] > np.maximum.accumulate(o['E_us']) + 1e-6).any()))
    return res


_SH = {}
def _winit(dists, corr):
    _SH['dists'], _SH['corr'] = dists, corr


if __name__ == '__main__':
    N = int(sys.argv[1])
    dists, corr = nk_mc.load_dists()
    with mp.Pool(4, initializer=_winit, initargs=(dists, corr)) as pool:
        R = pool.map(run_sample, range(N), chunksize=1)
    json.dump(dict(grid=list(GRID), policies=list(POLICIES), samples=R), open(os.environ.get('OUT', 'mc2.json'), 'w'))
    ok = [r for r in R if 'err' not in r]
    from collections import Counter
    print('accepted', len(ok), 'of', N, Counter(r['err'].split(':')[0] if 'AC' not in r['err'] else 'AC out of range' for r in R if 'err' in r))
    if ok:
        print('mean ABC tries', np.mean([r['tries'] for r in ok]).round(1))
        for k in PRIORS:
            v = np.array([float(r['leak'][k]) for r in ok]); print(f'  posterior {k}: 10/50/90 = {np.percentile(v, [10, 50, 90]).round(3)}')
