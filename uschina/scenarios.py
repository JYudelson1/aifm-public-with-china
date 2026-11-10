import os, sys, json, numpy as np, multiprocessing as mp
from race import *

WORLDS = {'central': None, 'slow': dict(ai_research_taste_slope=1.5)}
T_END = {'central': 2035.0, 'slow': 2040.0}
HARD = dict(security='SL5', deploy='restricted')

def P(trig='AC', dur=1.0, kind='training', overhang=True): return dict(trigger=trig, dur=dur, kind=kind, overhang=overhang)
def R(margin, trig='AC', dur=None): return dict(trigger=trig, margin=margin, dur=dur)

SCEN = {
  # --- no pause: security / deployment only
  'B0 baseline (SL2, public)':            dict(),
  'B1 SL3':                               dict(security='SL3'),
  'B2 SL4':                               dict(security='SL4'),
  'B3 SL5':                               dict(security='SL5'),
  'B4 restricted deploy only':            dict(deploy='restricted'),
  'B5 SL5 + restricted':                  dict(**HARD),
  'B6 SL5+restr, started 2028.5':         dict(**HARD, sec_start=2028.5),
  # --- unilateral pause at AC
  'P1 pause@AC 1y, leaky':                dict(pause=P()),
  'P2 pause@AC 1y, restricted':           dict(pause=P(), deploy='restricted'),
  'P3 pause@AC 1y, hardened':             dict(pause=P(), **HARD),
  'P4 pause@AC 1y, hardened, full stop':  dict(pause=P(kind='full'), **HARD),
  'P5 pause@AC 1y, hardened, no overhang':dict(pause=P(overhang=False), **HARD),
  'P6 pause@AC 2y, hardened':             dict(pause=P(dur=2.0), **HARD),
  'P7 pause@AC 2y, leaky':                dict(pause=P(dur=2.0)),
  'P8 pause@SAR 1y, hardened':            dict(pause=P(trig='SAR-level-experiment-selection-skill'), **HARD),
  'P9 pause@AC 1y, hardened (late, 2028.5)': dict(pause=P(), **HARD, sec_start=2028.5),
  # --- pacing the frontier from AC
  'R1 pace +1 OOM, leaky':                dict(pacing=R(1.0)),
  'R2 pace +1 OOM, hardened':             dict(pacing=R(1.0), **HARD),
  'R3 pace +2 OOM, hardened':             dict(pacing=R(2.0), **HARD),
  'R4 pace +0.5 OOM, hardened':           dict(pacing=R(0.5), **HARD),
  'R5 pace +2 OOM, leaky':                dict(pacing=R(2.0)),
  'R6 pace +1 OOM 2y then race, hardened':dict(pacing=R(1.0, dur=2.0), **HARD),
}
# channel ablations on the leaky and hardened 1y pause
for base in ['P1 pause@AC 1y, leaky', 'P3 pause@AC 1y, hardened']:
    for ch in ['weights_theft', 'transcripts', 'distill', 'algos']:
        SCEN[f'{base[:2]}-no-{ch}'] = dict(SCEN[base], **{ch: False})
    SCEN[f'{base[:2]}+weights stolen at pause start'] = dict(SCEN[base], weights_theft=False, theft_at_pause=True)
SCEN['B0-no-weights'] = dict(weights_theft=False)
# China compute sensitivity
for cc in [0.05, 0.30]:
    for k in ['B0 baseline (SL2, public)', 'P3 pause@AC 1y, hardened', 'R2 pace +1 OOM, hardened']:
        SCEN[f'{k[:2]} cn_comp={cc}'] = dict(SCEN[k], cn_comp=cc)

# generous-to-China variant: stolen/distilled capability is a free base to build on
OFFSET_KEYS = ['B0 baseline (SL2, public)', 'B3 SL5', 'B5 SL5 + restricted', 'P1 pause@AC 1y, leaky', 'P3 pause@AC 1y, hardened',
               'P4 pause@AC 1y, hardened, full stop', 'P6 pause@AC 2y, hardened', 'P7 pause@AC 2y, leaky',
               'R1 pace +1 OOM, leaky', 'R2 pace +1 OOM, hardened', 'R3 pace +2 OOM, hardened',
               'P1+weights stolen at pause start', 'P3+weights stolen at pause start', 'P3-no-distill']
for k in OFFSET_KEYS:
    SCEN['[off] ' + k] = dict(SCEN[k], jump_mode='offset')
for cc in [0.30]:
    for k in ['P3 pause@AC 1y, hardened', 'P3+weights stolen at pause start', 'P6 pause@AC 2y, hardened']:
        SCEN[f'[off] {k} cn_comp={cc}'] = dict(SCEN[k], jump_mode='offset', cn_comp=cc)
_G = {}
def _init(world):
    _G['ref'], _G['data'] = load_reference(overrides=WORLDS[world], time_range=(2017.0, 2045.0))
    _G['world'] = world

def run_one(args):
    name, seed = args
    kw = dict(SCEN[name])
    ref, data = _G['ref'], _G['data']
    if kw.get('forced_theft_times') == 'PAUSE':
        kw['forced_theft_times'] = (ref['ac_time'] + 0.02,)
    o = simulate(ref, data, seed=seed, t_end=T_END[_G['world']], dt=0.01, **kw)
    L = lead_series(o)
    rec = {'name': name, 'seed': seed, 'thefts': len(o['thefts'])}
    for k, (tu, tc) in o['milestones'].items():
        rec[SHORT[k]] = (tu, tc)
    m = (o['t'] >= 2027.0)
    rec['min_lead'] = float(L[m].min()) if m.any() else None
    rec['lead_ts'] = [(float(o['t'][i]), float(L[i])) for i in range(0, len(L), 10)]
    return rec

if __name__ == '__main__':
    world = sys.argv[1]; N = int(sys.argv[2])
    names = sys.argv[3:] or list(SCEN)
    tasks = [(n, s) for n in names for s in range(N)]
    with mp.Pool(4, initializer=_init, initargs=(world,)) as pool:
        recs = pool.map(run_one, tasks, chunksize=2)
    tag = os.environ.get('TAG', '')
    json.dump(recs, open(f'results_{world}{("_" + tag) if tag else ""}.json', 'w'))
    print('done', len(recs))
