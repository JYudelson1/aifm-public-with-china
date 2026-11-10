import time, numpy as np
from race import *
ref, data = load_reference()
off = ref['rebase_offset']
t0=time.time(); o = simulate(ref, data, weights_theft=False, transcripts=False, distill=False, algos=False); print('sim s', round(time.time()-t0,1))
for y in [2026.5, 2027, 2028, 2029, 2029.5]:
    i=np.searchsorted(o['t'], y); print(y, 'US sim', round(o['E_us'][i]+off,3), 'ref', round(float(np.interp(y, ref['times'], ref['effective_compute'])),3))
def show(o, label):
    L = lead_series(o)
    s = ' '.join(f"{y}:{L[np.searchsorted(o['t'],y)]:.2f}" for y in [2026.5,2027,2027.5,2028,2028.5,2029] if np.searchsorted(o['t'],y)<len(L))
    m = ' '.join(f"{SHORT[k]} US {a and round(a,2)} CN {b and round(b,2)}" for k,(a,b) in o['milestones'].items())
    print(f"{label:28s} lead(yrs) {s}\n{'':28s} {m}  thefts={len(o['thefts'])}")
show(o, 'no leakage at all')
show(simulate(ref, data, weights_theft=False, transcripts=False, distill=False), 'algos only')
show(simulate(ref, data, weights_theft=False, transcripts=False, algos=False), 'distill only')
show(simulate(ref, data, weights_theft=False), 'all but weights')
show(simulate(ref, data, seed=1), 'all (seed1)')
