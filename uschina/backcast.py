"""Backcast: run the calibrated worlds from 2023 to 2026 and ask where China would be without distillation /
without algorithm diffusion. Uses each mc3 world's own AIFM draw and leak parameters.

Start: 2023.0, China's held capability ~LAG0 months behind (own-engine state set via the gap-share relation
own_lag = LAG0 / (1 - S0), the same convention as the forward calibration). China's compute share at 2023 is
rolled back along the world's calibrated trend: cn_comp_2023 = cn_comp_2026 * 10**(-trend * 3).
Historical setting: everything publicly deployed, no hardening, no US policy.
"""
import json, os, sys, numpy as np, multiprocessing as mp
from china_v4 import simulate3, lead_months
import nk, nk_mc

LAG0 = float(os.environ.get('LAG0', 7)) / 12
D3 = json.load(open('mc3.json')); S3 = [s for s in D3['samples'] if 'err' not in s]
AT = [2024.0, 2025.0, 2026.0]
SCEN = {'as calibrated (all channels)': {},
        'no distillation since 2023': dict(S0=0.0),
        'no algorithm diffusion since 2023': dict(algo_frac=0.0),
        'neither': dict(S0=0.0, algo_frac=0.0)}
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
    lp['cn_comp'] = lp['cn_comp'] * 10 ** (-lp['cn_comp_growth'] * 3.0)
    lp['cn_lag0'] = float(min(2.5, LAG0 / (1 - lp['S0'])))
    out = dict(i=i, leak=s['leak'], res={})
    for name, ov in SCEN.items():
        kw = dict(lp); kw.update(ov)
        o = simulate3(ref, data, t0=2023.0, t_end=2026.05, **kw)
        L = lead_months(o, at=AT)
        own = lead_months(o, which='E_cn', at=AT)      # China's own-trained frontier (no distillation boost)
        out['res'][name] = dict(held=[float(x) for x in L], own=[float(x) for x in own])
    return out

if __name__ == '__main__':
    d, c = nk_mc.load_dists()
    with mp.Pool(4, initializer=_winit, initargs=(d, c)) as pool:
        R = pool.map(run, S3, chunksize=1)
    json.dump(R, open(f'backcast_lag{int(round(LAG0*12))}.json', 'w'))
    q = lambda v: f'{np.nanmedian(v):.0f} [{np.nanpercentile(v,10):.0f}, {np.nanpercentile(v,90):.0f}]'
    print(f'Start 2023.0 with China ~{LAG0*12:.0f} months behind; n = {len(R)} calibrated worlds. US lead over China (months), median [10, 90]:\n')
    print('| history since 2023 | 2024 | 2025 | **2026** |'); print('|---|---|---|---|')
    for name in SCEN:
        M = np.array([r['res'][name]['held'] for r in R], float)
        print(f'| {name} | {q(M[:,0])} | {q(M[:,1])} | **{q(M[:,2])}** |')
