import json, numpy as np
from china_inputs import simulate2
from china_v4 import simulate3, lead_months
import nk, nk_mc
D = json.load(open('mc3.json')); S = [s for s in D['samples'] if 'err' not in s][:3]
dists, corr = nk_mc.load_dists()
def ref_for(i):
    sm = nk_mc.pmc._sample_parameter_dict(dists, np.random.default_rng(np.random.SeedSequence(1000 + i)), corr)
    mp_ = {k: v for k, v in sm.items() if k in set(dists)}
    mp_.setdefault('horizon_extrapolation_type', nk_mc.mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', nk_mc.mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    return nk.ref_from_params(mp_)
for s in S:
    ref, data = ref_for(s['i'])
    lp = dict(s['leak']); lp['cap_gap_G'] = np.inf if lp['cap_gap_G'] is None else lp['cap_gap_G']
    for pk in [{}, dict(pause=dict(trigger='AC', dur=1.0, kind='training', overhang=True))]:
        a = simulate2(ref, data, t_end=2045.0, **lp, **pk); b = simulate3(ref, data, t_end=2045.0, **lp, **pk)
        ma, mb = a['milestones']['TED-AI'], b['milestones']['TED-AI']
        print(s['i'], 'pause' if pk else 'none', 'v3', ma['us'], ma['cn_held'], '| v4', mb['us'], mb['cn_held'])
