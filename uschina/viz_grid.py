"""Precompute the grid of model runs behind the interactive widget (viz_data.json)."""
import json, os, itertools, numpy as np, multiprocessing as mp
from china_v4 import simulate3
import nk, nk_mc
from race import load_reference

T0, T1, DT = 2026.0, 2040.0, 0.25      # display window
SIM_T0, L0_VIZ = 2024.0, 4.0           # simulation start; China's held lag behind US public models then (months; ~MC posterior median)
TGRID = np.round(np.arange(T0, T1 + 1e-9, DT), 2)
WORLDS = {'vfast': 906, 'faster': 13, 'fast': 2097, 'median': None, 'slower': 123}   # TED-AI ~2027.9, 2028.5, 2029.0, AIFM median, 2036.1          # None = AIFM median params; ints = mc3 sample ids
F = [0.1, 0.3, 0.5, 0.7, 0.9]
S0 = [0.3, 0.5]
DEPLOY = ['public', 'capAC']
# ---- US security (rate-based ramp; design: docs/SECURITY_RAMP.md)
# End states (h = 1) are the old explorer partial / strong packages.
SEC_END = {'partial': dict(e=0.6, f_floor=0.2, lag_add=0.5, q=0.8, c=0.7, cost=0.03),
           'strong': dict(e=0.9, f_floor=0.1, lag_add=0.75, q=0.6, c=0.9, cost=0.05)}
SEC_BASE = {'partial': 2.0, 'strong': 4.0}   # human-only years from very little (current) to the full package [NEW-param]
AI_ALPHA, AI_CAP = 0.5, 5.0                   # rate x min(5, AIFM AI-R&D uplift^0.5) [NEW-param]
PAUSE_BOOST = 4.0                             # x4 while paused; R&D caps: 1 + 3 x share of R&D compute removed [NEW-param]
THEFT_E_SCALE = {'partial': 0.6, 'strong': 1.0}   # weights protection at full strength, x the world's drawn e_w (theft toggle only)
HARD = {'none': None}
for _lv in ('partial', 'strong'):
    for _ap in (False, True):
        for _x4 in ((True,) if _ap else (False, True)):   # 'only during a pause' always builds at the boosted rate
            _h = dict(SEC_END[_lv], start=('pause' if _ap else 2027.0), ramp=SEC_BASE[_lv], ai_alpha=AI_ALPHA, ai_cap=AI_CAP,
                      theft_e_scale=THEFT_E_SCALE[_lv])
            if _x4:
                _h['pause_boost'] = PAUSE_BOOST
            HARD[_lv + ('_pause' if _ap else '') + ('_x4' if _x4 else '')] = _h
# China cut off from the US from Jan 2027 (idealised limit, not a policy): no algorithm leak, no distillation, no weight theft,
# at no cost to the US. 'keep' = what happens to the level China holds through distillation at that moment (china_v4.simulate3).
CUT = dict(e=1.0, f_floor=0.0, lag_add=0.0, q=0.0, c=0.0, cost=0.0, start=2027.0, ramp=0.0, theft_e=1.0)
for _k, _keep in (('cutoff', 'floor'), ('cutoff_base', 'base'), ('cutoff_drop', 'drop')):
    HARD[_k] = dict(CUT, keep=_keep)
CUT_LEVELS = ['cutoff', 'cutoff_base', 'cutoff_drop']
SEC_LEVELS = ['none', 'partial', 'strong', 'cutoff']   # what the page offers; its pause toggle picks off (lv) / boost (lv_x4) / only during a pause (lv_pause_x4)


def canon(hd, spec):
    """The run that a (security level, policy) pair is identical to. spec = POL value (list of pauses, 'rd25'/'rd10', []).
    Same rules in widget_template.html canon()."""
    if hd == 'none' or hd.startswith('cutoff'):
        return hd
    lv = hd.split('_')[0]; ap = '_pause' in hd; x4 = hd.endswith('_x4')
    is_pause = isinstance(spec, list) and len(spec) > 0
    is_cap = isinstance(spec, str)
    if ap and not is_pause:
        if not is_cap:
            return 'none'          # security that starts at a pause never starts
        ap = False                 # R&D caps start Jan 2027 = "from now"
    if ap and spec[0]['trigger'] == 2027.0:
        ap = False                 # a Jan-2027 pause starts when "from now" does
    if x4 and not (is_pause or is_cap):
        x4 = False                 # the speed-up only acts during a pause or under an R&D cap
    return lv + ('_pause' if ap else '') + ('_x4' if x4 else '')
CN = [0.05, 0.12]
POL = {'none': [],
       'pause12_2027': [dict(trigger=2027.0, dur=1.0, kind='training', overhang=True)],
       'pause12_AC': [dict(trigger='AC', dur=1.0, kind='training', overhang=True)],
       'pause24_AC': [dict(trigger='AC', dur=2.0, kind='training', overhang=True)],
       'leadburn_AC': [dict(trigger='AC', until_lead=3.0, max_dur=3.0, kind='training', overhang=True)],
       'rd25': 'rd25', 'rd10': 'rd10'}
FIXED = dict(algo_lag=4 / 12, algo_boost=False, cap_gap_G=np.inf, access_lag=2 / 12, deploy_lag=1.5 / 12,
             cn_comp_growth=-0.06, cn_lab=0.5)
_G = {}

def ref_for(w):
    if WORLDS[w] is None:
        return load_reference(time_range=(2017.0, 2045.0))
    d, c = _G['dc']
    sm = nk_mc.pmc._sample_parameter_dict(d, np.random.default_rng(np.random.SeedSequence(1000 + WORLDS[w])), c)
    mp_ = {k: v for k, v in sm.items() if k in set(d)}
    mp_.setdefault('horizon_extrapolation_type', nk_mc.mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', nk_mc.mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    return nk.ref_from_params(mp_)

def _init(dc):
    _G['dc'] = dc
    _G['refs'] = {w: ref_for(w) for w in WORLDS}

def run(key):
    w, f, s, dep, hd, cn, pol = key
    ref, data = _G['refs'][w]
    # Start 2024.0 like the calibrated MC worlds: China held L0_VIZ months behind US public models; cn = 2026 share.
    lag0 = (L0_VIZ / 12 + FIXED['deploy_lag'] - s * (FIXED['deploy_lag'] + FIXED['access_lag'])) / (1 - s)
    kw = dict(FIXED, algo_frac=f, S0=s, cn_comp=cn * 10 ** (-FIXED['cn_comp_growth'] * (2026.0 - SIM_T0)), cn_lag0=float(min(3.0, lag0)),
              deploy_cap=('AC' if dep == 'capAC' else None), harden=HARD[hd])
    p = POL[pol]
    if p == 'rd25': kw['rd_cap'] = dict(start=2027.0, share=0.25)
    elif p == 'rd10': kw['rd_cap'] = dict(start=2027.0, share=0.10)
    else: kw['pauses'] = p
    o = simulate3(ref, data, t0=SIM_T0, t_end=T1, stop_after_asi=2.6, **kw)   # run until both pass the ASI+2 display cap
    t = o['t']
    us = np.interp(TGRID, t, o['E_us'])
    cn_ = np.interp(TGRID, t, o['E_held'])
    # after an early stop (both past ASI+1), hold flat
    us[TGRID > t[-1]] = o['E_us'][-1]; cn_[TGRID > t[-1]] = o['E_held'][-1]
    paus = [[round(a, 3), round(b, 3)] for a, b in o['pauses'] if a is not None]
    return '|'.join(map(str, key)), dict(us=[round(float(x), 2) for x in us], cn=[round(float(x), 2) for x in cn_], pauses=paus)

if __name__ == '__main__':
    dc = nk_mc.load_dists()
    keys = [k for k in itertools.product(WORLDS, F, S0, DEPLOY, HARD, CN, POL) if canon(k[4], POL[k[6]]) == k[4]]
    with mp.Pool(int(os.environ.get('NPROC', 4)), initializer=_init, initargs=(dc,)) as pool:
        R = dict(pool.map(run, keys, chunksize=8))
    _init(dc)
    meta = {}
    for w in WORLDS:
        ref, _ = _G['refs'][w]
        off = ref['rebase_offset']
        meta[w] = dict(ms={k: round(ref['milestones'][k]['e'] - off, 3) for k in ('AC', 'SAR-level-experiment-selection-skill', 'TED-AI', 'ASI') if k in ref['milestones']},
                       anchor=ref['anchor_progress_rate'], ac=ref['ac_time'], ted=ref['ted_ai_time'])
    json.dump(dict(t=list(TGRID), axes=dict(world=list(WORLDS), f=F, S0=S0, deploy=DEPLOY, harden=SEC_LEVELS, cn=CN, policy=list(POL)),
                   hard=dict(end=SEC_END, base=SEC_BASE, ai_alpha=AI_ALPHA, ai_cap=AI_CAP, pause_boost=PAUSE_BOOST, theft_e_scale=THEFT_E_SCALE), fixed={k: (None if isinstance(v, float) and not np.isfinite(v) else v) for k, v in FIXED.items()},
                   meta=meta, runs=R), open('viz_data.json', 'w'), separators=(',', ':'))
    print('runs', len(R))
