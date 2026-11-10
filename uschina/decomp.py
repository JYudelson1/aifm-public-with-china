"""Decompose the algo-leak effect on the 118 accepted mc2 samples (same AIFM draws, same leak params)."""
import json, numpy as np, multiprocessing as mp
from china_inputs import simulate2
import nk, nk_mc
D = json.load(open('mc2.json')); S = [s for s in D['samples'] if 'err' not in s]
VARS = {
  'as calibrated':                    lambda lp: lp,
  'boost term off (keep f)':          lambda lp: dict(lp, algo_boost=False),
  'f halved':                         lambda lp: dict(lp, algo_frac=lp['algo_frac'] / 2),
  'algo lag +6 mo':                   lambda lp: dict(lp, algo_lag=lp['algo_lag'] + 0.5),
  'algo lag +12 mo':                  lambda lp: dict(lp, algo_lag=lp['algo_lag'] + 1.0),
  'f = 0 (closed)':                   lambda lp: dict(lp, algo_frac=0.0),
  'f = 0, δ +0.5 (China substitutes)':lambda lp: dict(lp, algo_frac=0.0, distill_oom=lp['distill_oom'] + 0.5),
}
_SH = {}
def _winit(dists, corr): _SH['dists'], _SH['corr'] = dists, corr
def run(s):
    i = s['i']
    sm = nk_mc.pmc._sample_parameter_dict(_SH['dists'], np.random.default_rng(np.random.SeedSequence(1000 + i)), _SH['corr'])
    mp_ = {k: v for k, v in sm.items() if k in set(_SH['dists'])}
    mp_.setdefault('horizon_extrapolation_type', nk_mc.mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', nk_mc.mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    ref, data = nk.ref_from_params(mp_)
    assert abs(ref['ac_time'] - s['ac']) < 1e-6, 'AIFM draw mismatch'
    out = dict(i=i, leak=s['leak'])
    for name, f in VARS.items():
        o = simulate2(ref, data, t_end=2045.0, **f(dict(s['leak'])))
        m = o['milestones']['TED-AI']
        out[name] = (m['us'], m['cn_held'])
    return out
if __name__ == '__main__':
    dists, corr = nk_mc.load_dists()
    with mp.Pool(4, initializer=_winit, initargs=(dists, corr)) as pool: R = pool.map(run, S)
    json.dump(R, open('decomp.json', 'w'))
    def lag(u, c): return ((c if c is not None else 2045.0) - u) * 12
    for sub, filt in [('all', lambda r: True), ('boost ON samples', lambda r: r['leak']['algo_boost']), ('boost OFF samples', lambda r: not r['leak']['algo_boost'])]:
        rs = [r for r in R if filt(r)]
        print(f'\n**{sub} (n={len(rs)})** — China lag at TED-AI, no US policy\n')
        print('| variant | median [10%, 90%] mo | P(China first) |'); print('|---|---|---|')
        for name in VARS:
            L = np.array([lag(*r[name]) for r in rs])
            print(f'| {name} | {np.median(L):.0f} [{np.percentile(L,10):.0f}, {np.percentile(L,90):.0f}] | {np.mean(L < 0):.0%} |')
