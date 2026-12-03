"""Uncertainty cloud for the widget: lead-over-time spread across the 118 calibrated mc3 worlds
(AIFM takeoff draw x leak params fit to today's ~7-month gap), per deployment x security x policy."""
import json, itertools, numpy as np, multiprocessing as mp
from china_v4 import simulate3, lead_months
import nk, nk_mc
import viz_grid as vg

D3 = json.load(open('mc3.json')); S3 = [s for s in D3['samples'] if 'err' not in s]
TG = vg.TGRID
import os
# Spread-view policies: the one-world set plus the full pause grid (start Jan 2027 / Jul 2027 / Jan 2028 / at US AC x 6/12/24 mo).
_PZ = lambda trig, dur: [dict(trigger=trig, dur=dur, kind='training', overhang=True)]
POL = dict(vg.POL)
for _tn, _tr in (('2027', 2027.0), ('Jul2027', 2027.5), ('Jan2028', 2028.0), ('AC', 'AC')):
    for _d in (6, 12, 24):
        POL.setdefault(f'pause{_d}_{_tn}', _PZ(_tr, _d / 12))
FULL_DEPLOY = os.environ.get('VIZ_FULL_DEPLOY', 'capAC').split(',')   # deployments that get the full pause grid
# only canonical runs (vg.canon: e.g. 'starts at a pause' with no pause = very little security, so it is not rerun)
COMBOS = [c for c in itertools.product(vg.DEPLOY, vg.HARD, POL) if (c[2] in vg.POL or c[0] in FULL_DEPLOY)
          and vg.canon(c[1], POL[c[2]]) == c[1]]
# VIZ_TRIM=1: the theft-on twin and the frontier-public deployment get only today's levels plus the x4 versions
if os.environ.get('VIZ_TRIM', '') not in ('', '0'):
    _theft = os.environ.get('USCHINA_THEFT', '') not in ('', '0')
    COMBOS = [c for c in COMBOS if not ((_theft or c[0] == 'public') and '_pause' in c[1])]
THEFT = os.environ.get('USCHINA_THEFT', '') not in ('', '0')   # theft-on twin for the explorer toggle
_SH = {}
def _winit(d, c): _SH['dists'], _SH['corr'] = d, c

def run(s):
    i = s['i']
    sm = nk_mc.pmc._sample_parameter_dict(_SH['dists'], np.random.default_rng(np.random.SeedSequence(1000 + i)), _SH['corr'])
    mp_ = {k: v for k, v in sm.items() if k in set(_SH['dists'])}
    mp_.setdefault('horizon_extrapolation_type', nk_mc.mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', nk_mc.mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    ref, data = nk.ref_from_params(mp_)
    ms = {k: v['e'] - ref['rebase_offset'] for k, v in ref['milestones'].items()}
    cap = ms.get('ASI', ms['TED-AI'] + 3) + 2
    lp = dict(s['leak']); lp['cap_gap_G'] = np.inf if lp['cap_gap_G'] is None else lp['cap_gap_G']
    tl = ms['TED-AI']
    out = {'_lv': dict(ac=ms['AC'] - tl, asi=(ms['ASI'] - tl) if 'ASI' in ms else None)}
    for dep, hd, pol in COMBOS:
        kw = dict(lp, deploy_cap=('AC' if dep == 'capAC' else None), harden=vg.HARD[hd])
        if THEFT:   # mc3.json stores theft_rate = 0 (mainline); redraw the world's V7 theft parameters
            import mc3
            rt = np.random.default_rng(np.random.SeedSequence([13, i]))
            kw.update({k: f(rt) for k, f in mc3.THEFT.items()}); kw['theft_seed'] = 20000 + i
        p = POL[pol]
        if p == 'rd25': kw['rd_cap'] = dict(start=2027.0, share=0.25)
        elif p == 'rd10': kw['rd_cap'] = dict(start=2027.0, share=0.10)
        else: kw['pauses'] = p
        o = simulate3(ref, data, t_end=vg.T1, stop_after_asi=2.6, **kw)   # starts at the world's calibrated t0 (2024)
        t = o['t']
        L = lead_months(o, at=list(TG))
        eu = np.interp(TG, t, o['E_us']); ec = np.interp(TG, t, o['E_held'])
        ok = (TG <= t[-1] + 1e-9) & (eu < cap) & (ec < cap)
        mo = [float(x) if (k and np.isfinite(x)) else None for x, k in zip(L, ok)]
        py = [float((a - b) / ref['anchor_progress_rate']) if k else None for a, b, k in zip(eu, ec, ok)]
        m = o['milestones']['TED-AI']
        # capability, OOM relative to this world's TED-AI level (0 = TED-AI), drawn up to the same ASI + 2 cap
        cu = [float(a - tl) if k else None for a, k in zip(eu, ok)]
        cc = [float(b - tl) if k else None for b, k in zip(ec, ok)]
        out['|'.join((dep, hd, pol))] = dict(mo=mo, py=py, cu=cu, cc=cc, ted_us=m['us'], ted_cn=m['cn_held'])
    return out

if __name__ == '__main__':
    d, c = nk_mc.load_dists()
    with mp.Pool(int(os.environ.get('NPROC', 4)), initializer=_winit, initargs=(d, c)) as pool:
        R = pool.map(run, S3, chunksize=1)
    import gzip   # gzipped: ~130 MB raw at 2k worlds, over GitHub's 100 MB file limit
    json.dump(dict(t=list(TG), combos=['|'.join(x) for x in COMBOS], samples=R), gzip.open(os.environ.get('OUT', 'viz_mc_theft.json.gz' if THEFT else 'viz_mc.json.gz'), 'wt'), separators=(',', ':'))
    print('samples', len(R))
