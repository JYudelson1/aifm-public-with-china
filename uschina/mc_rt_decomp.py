import json, numpy as np, multiprocessing as mp
from china_v4 import simulate3
import nk, nk_mc
from mc4 import HPRI
from mc_redteam import RT_H, P, LB, S3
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
    r0 = np.random.default_rng(np.random.SeedSequence([23, i])); hb = {k: float(f(r0)) for k, f in HPRI.items()}
    r1 = np.random.default_rng(np.random.SeedSequence([31, i]))
    rt = dict(of=r1.uniform(0, 0.5), surge=r1.uniform(0, 0.5), erosion=r1.uniform(0, 0.1))
    hr = {k: float(r1.uniform(*v)) for k, v in RT_H.items()}
    theft_e_rt = float(r1.uniform(0.3, 0.8))
    V = {   # one red-team component at a time
        'no policy | erosion only': dict(cn_erosion=rt['erosion']),
        'pause 12 mo 2027 | reduced overhang only': dict(pauses=[P(2027.0, 1.0, 'training', rt['of'])]),
        'pause 12 mo 2027 | China surge only': dict(pauses=[P(2027.0, 1.0, 'training', 1.0)], cn_surge=rt['surge']),
        'pause 12 mo 2027 | erosion only': dict(pauses=[P(2027.0, 1.0, 'training', 1.0)], cn_erosion=rt['erosion']),
        'harden + lead-burn | reduced overhang only': dict(harden=dict(start=2027.0, **hb), pauses=[LB('training', rt['of'])]),
        'harden + lead-burn | China surge only': dict(harden=dict(start=2027.0, **hb), pauses=[LB('training', 1.0)], cn_surge=rt['surge']),
        'harden + lead-burn | erosion only': dict(harden=dict(start=2027.0, **hb), pauses=[LB('training', 1.0)], cn_erosion=rt['erosion']),
        'harden + lead-burn | pessimistic security only': dict(harden=dict(start=2027.0, **hr), pauses=[LB('training', 1.0)], theft_e=theft_e_rt),
    }
    out = {}
    for k, kw0 in V.items():
        kw = dict(lp); kw.update(kw0); kw['deploy_cap'] = 'AC'
        o = simulate3(ref, data, t_end=2045.0, stop_at='TED-AI', **kw); m = o['milestones']['TED-AI']
        pb = None
        for (st, en), spec in zip(o['pauses'], kw.get('pauses', [])):
            if spec.get('until_lead') is not None and st is not None: pb = (en - st) * 12
        out[k] = (m['us'], m['cn_held'], pb)
    return out
if __name__ == '__main__':
    d, c = nk_mc.load_dists()
    with mp.Pool(4, initializer=_winit, initargs=(d, c)) as pool: R = pool.map(run, S3, chunksize=1)
    json.dump(R, open('mc_rt_decomp.json', 'w'))
    print('| one red-team component on (others at baseline) | China lag @TED-AI | P(China first) | pause bought |'); print('|---|---|---|---|')
    for k in R[0]:
        L = np.array([((r[k][1] or 2045.0) - r[k][0]) * 12 for r in R if r[k][0] is not None]); pb = [r[k][2] for r in R if r[k][2] is not None]
        print(f"| {k} | {np.median(L):.0f} [{np.percentile(L,10):.0f}, {np.percentile(L,90):.0f}] | {np.mean(L<0):.0%} | {(f'{np.median(pb):.0f} mo' if pb else '—')} |")
