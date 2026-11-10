import numpy as np
import viz_grid as vg, nk_mc
from china_v4 import simulate3
vg._G['dc'] = nk_mc.load_dists()
ref, data = vg.ref_for('median')
ms = {k: v['e'] - ref['rebase_offset'] for k, v in ref['milestones'].items()}
kw = dict(vg.FIXED, algo_frac=0.5, S0=0.5, cn_comp=0.12, cn_lag0=0.58 / 0.5, deploy_cap='AC', harden=vg.HARD['strong'],
          pauses=vg.POL['leadburn_AC'])
o = simulate3(ref, data, t0=2026.0, t_end=2040.0, **kw)
print(f"ASI = {ms['ASI']:.2f}, early-stop threshold ASI+1 = {ms['ASI']+1:.2f}, chart cap ASI+2 = {ms['ASI']+2:.2f}")
print(f"sim stopped at t = {o['t'][-1]:.2f}: US E = {o['E_us'][-1]:.2f}, China held E = {o['E_held'][-1]:.2f}")
# same run, no early stop: temporarily disable by pretending ASI is far away
ref2 = dict(ref); ref2['milestones'] = {k: (dict(v, e=v['e'] + 1000) if k == 'ASI' else v) for k, v in ref['milestones'].items()}
o2 = simulate3(ref2, data, t0=2026.0, t_end=2040.0, **kw)
for y in [2033.0, 2033.5, 2034.0, 2034.5, 2035.0, 2036.0, 2038.0]:
    i = np.searchsorted(o2['t'], y)
    print(f"  no early stop {y}: US {o2['E_us'][i]:.1f}  China {o2['E_held'][i]:.1f}  gap {o2['E_us'][i]-o2['E_held'][i]:.1f} OOM")
