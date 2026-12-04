"""Shared helpers for security_ramp_examples.py: rebuild a calibrated mc3 world by sample id."""
import sys, json, time, numpy as np
sys.path.insert(0, '.')
from china_v4 import simulate3
import nk, nk_mc, viz_grid as vg
D3 = json.load(open('mc3.json')); S3 = [s for s in D3['samples'] if 'err' not in s]
d, c = nk_mc.load_dists()
def world(s):
    i = s['i']
    sm = nk_mc.pmc._sample_parameter_dict(d, np.random.default_rng(np.random.SeedSequence(1000 + i)), c)
    mp_ = {k: v for k, v in sm.items() if k in set(d)}
    mp_.setdefault('horizon_extrapolation_type', nk_mc.mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', nk_mc.mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    ref, data = nk.ref_from_params(mp_)
    lp = dict(s['leak']); lp['cap_gap_G'] = np.inf if lp['cap_gap_G'] is None else lp['cap_gap_G']
    return ref, data, lp
