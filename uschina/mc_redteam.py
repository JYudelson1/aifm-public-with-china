"""Red team: re-run key scenarios on the same 118 calibrated worlds under assumptions pre-specified to make
US pauses/slowdowns COSTLIER, next to the baseline assumptions. Deploy cap at AC in all runs (user's mainline).

Red-team prior set (written down before seeing results):
  overhang_frac  ~ U(0, 0.5)   chip buildout continues at only this fraction during a pause (mandated pause cuts capex)
  cn_surge       ~ U(0, 0.5)   OOM/yr extra China compute while the US is paused (China pushes when it sees an opening)
  cn_erosion     ~ U(0, 0.1)   OOM/yr extra China compute-share growth from 2028 (export controls erode)
  hardening: ramp U(2,5) yr, e U(0.3,0.8), floor U(0.2,0.5), +lag U(1,6) mo, quality q U(0.7,1.0),
             data cut c U(0.3,0.8), cost U(0.05,0.20)
Baseline set: overhang 1, no surge, no erosion, mc4 hardening priors (same per-sample draws as mc4).
"""
import json, numpy as np, multiprocessing as mp
from china_v4 import simulate3
import nk, nk_mc
from mc4 import HPRI

D3 = json.load(open('mc3.json')); S3 = [s for s in D3['samples'] if 'err' not in s]
RT_H = dict(ramp=(2, 5), e=(0.3, 0.8), f_floor=(0.2, 0.5), lag_add=(1 / 12, 6 / 12), q=(0.7, 1.0), c=(0.3, 0.8), cost=(0.05, 0.20))

def P(trig, dur, kind, of): return dict(trigger=trig, dur=dur, kind=kind, overhang=True, overhang_frac=of)
def LB(kind, of): return dict(trigger='AC', until_lead=3.0, max_dur=3.0, kind=kind, overhang=True, overhang_frac=of)
def scen(hp, of):
    H = dict(start=2027.0, **hp)
    return {
        'no policy': {},
        'pause 12 mo in 2027 (training)': dict(pauses=[P(2027.0, 1.0, 'training', of)]),
        'pause 12 mo in 2027 (full R&D)': dict(pauses=[P(2027.0, 1.0, 'full', of)]),
        'pause 24 mo at AC (training)': dict(pauses=[P('AC', 2.0, 'training', of)]),
        'pause 24 mo at AC (full R&D)': dict(pauses=[P('AC', 2.0, 'full', of)]),
        'R&D ≤ 10% of compute': dict(rd_cap=dict(start=2027.0, share=0.10)),
        'harden': dict(harden=H),
        'harden + lead-burn at AC (training)': dict(harden=H, pauses=[LB('training', of)]),
        'harden + lead-burn at AC (full R&D)': dict(harden=H, pauses=[LB('full', of)]),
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
    r0 = np.random.default_rng(np.random.SeedSequence([23, i]))
    hp_base = {k: float(f(r0)) for k, f in HPRI.items()}            # identical to mc4's draws
    r1 = np.random.default_rng(np.random.SeedSequence([31, i]))
    rt = dict(of=r1.uniform(0, 0.5), surge=r1.uniform(0, 0.5), erosion=r1.uniform(0, 0.1))
    hp_rt = {k: float(r1.uniform(*v)) for k, v in RT_H.items()}
    theft_e_rt = float(r1.uniform(0.3, 0.8))          # red team: weights protection removes only 30-80% of the hazard
    out = dict(i=i, rt=rt, hp_rt=hp_rt, res={})
    for setname, hp, of, extra in [('baseline', hp_base, 1.0, {}),
                                   ('red team', hp_rt, rt['of'], dict(cn_surge=rt['surge'], cn_erosion=rt['erosion'], theft_e=theft_e_rt))]:
        for name, kw0 in scen(hp, of).items():
            kw = dict(lp); kw.update(kw0); kw.update(extra); kw['deploy_cap'] = 'AC'
            o = simulate3(ref, data, t_end=2045.0, stop_at='TED-AI', **kw)
            m = o['milestones']['TED-AI']
            pb = None
            for (st, en), spec in zip(o['pauses'], kw.get('pauses', [])):
                if spec.get('until_lead') is not None and st is not None:
                    pb = (en - st) * 12
            out['res'][f'{setname}|{name}'] = dict(ted_us=m['us'], ted_cn=m['cn_held'], pause_mo=pb)
    return out

if __name__ == '__main__':
    d, c = nk_mc.load_dists()
    with mp.Pool(4, initializer=_winit, initargs=(d, c)) as pool:
        R = pool.map(run, S3, chunksize=1)
    json.dump(R, open('mc_redteam.json', 'w'))
    names = list(scen({k: 0.5 for k in RT_H}, 1.0))
    def lagv(setn, n):
        return np.array([((r['res'][f'{setn}|{n}']['ted_cn'] or 2045.0) - r['res'][f'{setn}|{n}']['ted_us']) * 12
                         for r in R if r['res'][f'{setn}|{n}']['ted_us'] is not None])
    print(f'n = {len(R)} worlds (deploy cap at AC in all runs). China lag at TED-AI, months: median [10, 90] · P(China first); lead-burn: months of pause bought.\n')
    print('| scenario | baseline assumptions | red-team assumptions |'); print('|---|---|---|')
    for n in names:
        cells = []
        for setn in ('baseline', 'red team'):
            L = lagv(setn, n)
            c = f'{np.median(L):.0f} [{np.percentile(L,10):.0f}, {np.percentile(L,90):.0f}] · **{np.mean(L<0):.0%}**'
            pbs = [r['res'][f'{setn}|{n}']['pause_mo'] for r in R if r['res'][f'{setn}|{n}']['pause_mo'] is not None]
            if pbs: c += f' · pause {np.median(pbs):.0f} [{np.percentile(pbs,10):.0f}, {np.percentile(pbs,90):.0f}] mo'
            cells.append(c)
        print(f'| {n} | ' + ' | '.join(cells) + ' |')
