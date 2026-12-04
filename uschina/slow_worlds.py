"""AIFM-only reference runs to 2200 for the draws mc3.py excluded because they lack US AC/TED-AI by 2045.
No China simulation. Writes slow_worlds_2200.json (per-draw US AC, SAR, TED-AI, ASI dates; None = not reached by 2200)."""
import os, sys, json, numpy as np, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nk_mc
from race import *
_D = {}
def init(d, c): _D['d'], _D['c'] = d, c
def run(i):
    d, c = _D['d'], _D['c']
    sm = nk_mc.pmc._sample_parameter_dict(d, np.random.default_rng(np.random.SeedSequence(1000 + i)), c)
    mp_ = {k: v for k, v in sm.items() if k in set(d)}
    mp_.setdefault('horizon_extrapolation_type', mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    try:
        data = load_time_series_data(f'{REPO}/inputs/input_data.csv')
        ref = run_default(Parameters(**mp_), data, [2017.0, 2200.0])
    except Exception as e:
        return dict(i=i, err=repr(e)[:150])
    ms = ref.get('milestones', {}) or {}
    return dict(i=i, ac=ref['ac_time'], ted=ref.get('ted_ai_time'), sar=(ms.get('SAR-level-experiment-selection-skill') or {}).get('time'),
                asi=(ms.get('ASI') or {}).get('time'))
if __name__ == '__main__':
    S = json.load(open('mc3.json'))['samples']
    ids = [s['i'] for s in S if s.get('err') == 'no AC/TED-AI']
    d, c = nk_mc.load_dists()
    with mp.Pool(4, initializer=init, initargs=(d, c)) as p:
        R = p.map(run, ids, chunksize=4)
    json.dump(R, open('slow_worlds_2200.json', 'w'))
    print(len(R))
