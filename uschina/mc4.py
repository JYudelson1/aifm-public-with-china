"""v4: mainline-world levers on the 118 calibrated mc3 samples.

Mainline in ALL scenarios: nothing above AC is ever publicly deployed (deploy_cap='AC').
Per sample, new hardening/counter-distillation params are drawn from priors (seeded by sample id).
"""
import json, os, sys, numpy as np, multiprocessing as mp
from china_v4 import simulate3, lead_months
import nk, nk_mc

D3 = json.load(open('mc3.json')); S3 = [s for s in D3['samples'] if 'err' not in s]
HPRI = dict(
    ramp=lambda r: r.uniform(1.0, 3.0),
    e=lambda r: r.uniform(0.5, 0.95),
    f_floor=lambda r: r.uniform(0.1, 0.4),
    lag_add=lambda r: r.uniform(3 / 12, 12 / 12),
    q=lambda r: r.uniform(0.5, 0.9),
    c=lambda r: r.uniform(0.5, 0.95),
    cost=lambda r: r.uniform(0.0, 0.10),
)
M = float(os.environ.get('MARGIN', 3.0))   # months of lead to keep when burning lead at AC
def LP(m=M): return dict(trigger='AC', until_lead=m, max_dur=3.0, kind='training', overhang=True)
def H(hp): return dict(start=2027.0, **hp)
SCEN = {
    'A mainline (deploy cap AC), no policy':        lambda hp: {},
    'B harden from 2027':                            lambda hp: dict(harden=H(hp)),
    'C harden + training pause during ramp':         lambda hp: dict(harden=H(hp), pauses=[dict(trigger=2027.0, dur=hp['ramp'], kind='training', overhang=True)]),
    'D harden + full R&D pause during ramp':         lambda hp: dict(harden=H(hp), pauses=[dict(trigger=2027.0, dur=hp['ramp'], kind='full', overhang=True)]),
    'E lead-burn pause at AC (no hardening)':        lambda hp: dict(pauses=[LP()]),
    'F harden + lead-burn pause at AC':              lambda hp: dict(harden=H(hp), pauses=[LP()]),
    'G harden + training pause + lead-burn at AC':   lambda hp: dict(harden=H(hp), pauses=[dict(trigger=2027.0, dur=hp['ramp'], kind='training', overhang=True), LP()]),
    'H harden + full pause + lead-burn at AC':       lambda hp: dict(harden=H(hp), pauses=[dict(trigger=2027.0, dur=hp['ramp'], kind='full', overhang=True), LP()]),
    'F6 harden + lead-burn at AC, keep 6 mo':        lambda hp: dict(harden=H(hp), pauses=[LP(6.0)]),
    'F0 harden + lead-burn at AC, keep 0 mo':        lambda hp: dict(harden=H(hp), pauses=[LP(0.0)]),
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
    rng = np.random.default_rng(np.random.SeedSequence([23, i]))
    hp = {k: float(f(rng)) for k, f in HPRI.items()}
    out = dict(i=i, leak=s['leak'], hp=hp, ac_ref=ref['ac_time'], scen={})
    for name, fn in SCEN.items():
        kw = dict(lp); kw.update(fn(hp)); kw['deploy_cap'] = 'AC'
        o = simulate3(ref, data, t_end=2045.0, stop_at='TED-AI', **kw)
        m = o['milestones']
        ac_pause = None
        for (st, en), spec in zip(o['pauses'], kw.get('pauses', [])):
            if spec.get('until_lead') is not None and st is not None:
                ac_pause = (en - st) * 12
        uac = m['AC']['us']
        lead_ac = float(lead_months(o, at=[uac - 0.005])[0]) if uac else None
        out['scen'][name] = dict(n_thefts=len(o['thefts']), ac_us=uac, ted_us=m['TED-AI']['us'], ac_cn=m['AC']['cn_held'], ted_cn=m['TED-AI']['cn_held'],
                                 ac_pause_mo=ac_pause, lead_at_us_ac=lead_ac,
                                 ever_ahead=bool((o['E_held'] > np.maximum.accumulate(o['E_us']) + 1e-6).any()))
    return out

if __name__ == '__main__':
    d, c = nk_mc.load_dists()
    with mp.Pool(4, initializer=_winit, initargs=(d, c)) as pool: R = pool.map(run, S3, chunksize=1)
    json.dump(dict(scen=list(SCEN), samples=R), open(os.environ.get('OUT', 'mc4.json'), 'w')); print('done', len(R))
