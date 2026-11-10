"""Re-run the 118 accepted mc3 samples (same AIFM draw, same stored leak params) and record AC / TED-AI dates."""
import json, numpy as np, multiprocessing as mp
from china_inputs import simulate2
import nk, nk_mc
from mc3 import POLICIES, T_END
D = json.load(open('mc3.json')); S = [s for s in D['samples'] if 'err' not in s]
_SH = {}
def _winit(d, c): _SH['dists'], _SH['corr'] = d, c
def run(s):
    i = s['i']
    sm = nk_mc.pmc._sample_parameter_dict(_SH['dists'], np.random.default_rng(np.random.SeedSequence(1000 + i)), _SH['corr'])
    mp_ = {k: v for k, v in sm.items() if k in set(_SH['dists'])}
    mp_.setdefault('horizon_extrapolation_type', nk_mc.mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', nk_mc.mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    ref, data = nk.ref_from_params(mp_)
    assert abs(ref['ac_time'] - s['ac']) < 1e-6
    lp = dict(s['leak']); lp['cap_gap_G'] = np.inf if lp['cap_gap_G'] is None else lp['cap_gap_G']
    out = dict(i=i, pol={})
    for name, fn in POLICIES.items():
        kw = dict(lp); kw.update(fn(lp))
        o = simulate2(ref, data, t_end=T_END, **kw)
        m = o['milestones']
        out['pol'][name] = {f'{k}_{w}': m[k][w] for k in ('AC', 'TED-AI') for w in ('us', 'cn_held')}
        assert (m['TED-AI']['us'] == s['pol'][name]['ted_us']) or s['pol'][name]['ted_us'] is None or abs(m['TED-AI']['us'] - s['pol'][name]['ted_us']) < 1e-6
    return out
if __name__ == '__main__':
    d, c = nk_mc.load_dists()
    with mp.Pool(4, initializer=_winit, initargs=(d, c)) as pool: R = pool.map(run, S, chunksize=1)
    json.dump(dict(policies=list(POLICIES), samples=R), open('mc3_ms.json', 'w')); print('done', len(R))
