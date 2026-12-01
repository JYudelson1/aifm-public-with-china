"""Counterfactual history: where would China be today without distillation / without algorithm diffusion?

Each calibrated mc3 world already starts in 2024.0 and is history-matched to Epoch's observed 2024.5-2026.9 lead
(see mc3.py), so the 'as calibrated' row is IN-SAMPLE by construction; it's a consistency check, not a test.
The counterfactual rows rerun the same world from the same 2024.0 state with a channel switched off.
Switching distillation off drops China to its own-trained level immediately (held = own), so the 'no distillation'
row also removes the distillation boost China already had in 2024. Historical setting: everything public, no policy.
Leads are public-vs-public (US frontier minus deploy lag vs China's held capability), the quantity Epoch measures.
"""
import json, numpy as np, multiprocessing as mp
from china_v4 import simulate3
from mc3 import public_lead
import nk, nk_mc

D3 = json.load(open('mc3.json')); S3 = [s for s in D3['samples'] if 'err' not in s]
AT = [2025.0, 2026.0, 2026.9]
SCEN = {'as calibrated (all channels)': {},
        'no distillation since 2024': dict(S0=0.0),
        'no algorithm diffusion since 2024': dict(algo_frac=0.0),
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
    lp['theft_rate'] = 0.0
    out = dict(i=i, res={})
    for name, ov in SCEN.items():
        kw = dict(lp); kw.update(ov)
        o = simulate3(ref, data, t_end=2026.95, **kw)
        out['res'][name] = dict(held=[float(x) for x in public_lead(o, lp, AT)])
    return out

if __name__ == '__main__':
    d, c = nk_mc.load_dists()
    with mp.Pool(4, initializer=_winit, initargs=(d, c)) as pool:
        R = pool.map(run, S3, chunksize=1)
    json.dump(R, open('backcast.json', 'w'))
    q = lambda v: f'{np.nanmedian(v):.0f} [{np.nanpercentile(v,10):.0f}, {np.nanpercentile(v,90):.0f}]'
    print(f'n = {len(R)} calibrated worlds, each starting 2024.0. US public lead over China (months), median [10, 90]:\n')
    print('| history since 2024 | 2025.0 | 2026.0 | **2026.9 (now)** |'); print('|---|---|---|---|')
    for name in SCEN:
        M = np.array([r['res'][name]['held'] for r in R], float)
        print(f'| {name} | {q(M[:,0])} | {q(M[:,1])} | **{q(M[:,2])}** |')
