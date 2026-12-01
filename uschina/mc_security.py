"""Which part of 'security' does the work? One component at a time, on the same worlds.

Hardening package = the mc4 per-world draws (ramp 1-3 yr from 2027, algorithm-leak cut e with floor, extra
implementation delay, distillation quality q, harvested-data cut c, US input cost) + weights protection theft_e
(from the world's mc3 draw). Each variant switches on ONE component (others neutral), plus the full package,
the full package minus the algorithm-leak cut, and the full package without its cost. Run with deployment
capped at AC and with the frontier public.
"""
import json, numpy as np, multiprocessing as mp
from china_v4 import simulate3
import nk, nk_mc
from mc4 import HPRI

D3 = json.load(open('mc3.json')); S3 = [s for s in D3['samples'] if 'err' not in s]
NEUTRAL = dict(e=0.0, f_floor=0.0, lag_add=0.0, q=1.0, c=0.0, cost=0.0)
def variants(hp, te):
    one = lambda **kw: (dict(NEUTRAL, ramp=hp['ramp'], **kw), 0.0)
    return {
        'no security':                       (None, 0.0),
        'full package':                      (dict(hp), te),
        'algorithm-leak cut only':           one(e=hp['e'], f_floor=hp['f_floor']),
        'extra implementation delay only':   one(lag_add=hp['lag_add']),
        'distillation quality only':         one(q=hp['q']),
        'harvested-data cut only':           one(c=hp['c']),
        'weights protection only':           (dict(NEUTRAL, ramp=hp['ramp']), te),
        'cost only (no benefits)':           one(cost=hp['cost']),
        'full package minus algorithm-leak cut': (dict(hp, e=0.0, f_floor=0.0), te),
        'full package without its cost':     (dict(hp, cost=0.0), te),
    }
_SH = {}
def _winit(d, c): _SH['dists'], _SH['corr'] = d, c

def run(s):
    i = s['i']
    sm = nk_mc.pmc._sample_parameter_dict(_SH['dists'], np.random.default_rng(np.random.SeedSequence(1000 + i)), _SH['corr'])
    mp_ = {k: v for k, v in sm.items() if k in set(_SH['dists'])}
    mp_.setdefault('horizon_extrapolation_type', nk_mc.mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', nk_mc.mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    ref, data = nk.ref_from_params(mp_)
    lp = dict(s['leak']); lp['cap_gap_G'] = np.inf if lp['cap_gap_G'] is None else lp['cap_gap_G']
    r0 = np.random.default_rng(np.random.SeedSequence([23, i])); hp = {k: float(f(r0)) for k, f in HPRI.items()}
    out = dict(i=i, res={})
    for dep in ('capAC', 'public'):
        for name, (hz, te) in variants(hp, lp['theft_e']).items():
            kw = dict(lp); kw['theft_e'] = te; kw['deploy_cap'] = 'AC' if dep == 'capAC' else None
            if hz is not None: kw['harden'] = dict(start=2027.0, **hz)
            o = simulate3(ref, data, t_end=2045.0, stop_at='TED-AI', **kw)
            m = o['milestones']['TED-AI']
            out['res'][f'{dep}|{name}'] = (m['us'], m['cn_held'], len(o['thefts']))
    return out

if __name__ == '__main__':
    d, c = nk_mc.load_dists()
    with mp.Pool(4, initializer=_winit, initargs=(d, c)) as pool:
        R = pool.map(run, S3, chunksize=1)
    json.dump(R, open('mc_security.json', 'w')); print('done', len(R))
