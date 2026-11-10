import json, itertools, multiprocessing as mp, numpy as np
from china_inputs import *
import nk
WORLDS = {
 'A instant algos (f=.4, boost)':      dict(algo_frac=0.4, distill_oom=0.5),
 'B slow algos (f=.4, 6-mo lag)':      dict(algo_frac=0.4, distill_oom=0.5, algo_lag=0.5),
 'C PlanA f=.67, no boost':            dict(algo_frac=0.67, algo_boost=False, distill_oom=0.5),
 'D distill-led (f=.2, δ=1)':          dict(algo_frac=0.2, distill_oom=1.0),
}
VAR = {'training pause, overhang': dict(kind='training', overhang=True),
       'training pause, no overhang': dict(kind='training', overhang=False),
       'full stop (research too), overhang': dict(kind='full', overhang=True)}
def summarize(o, t_p, k):
    m = o['milestones']; rate = o['anchor']
    L = lead_months(o, at=[t_p - 0.01, t_p + k - 0.01, t_p + k + 1.0])
    u, c = m['TED-AI']['us'], m['TED-AI']['cn_held']
    gap = None
    if u is not None:
        i = np.searchsorted(o['t'], u); gap = float((o['E_us'][i] - o['E_held'][i]) / rate)
    ahead = bool((o['E_held'] > np.maximum.accumulate(o['E_us']) + 1e-6).any())
    return dict(L_before=L[0], L_end=L[1], L_plus12=L[2], ted_us=u, ted_cn=c,
                ted_lag=None if (u is None or c is None) else (c - u) * 12, gap_ted=gap, ever_ahead=ahead)
def cell(a):
    w, timing, k, var, theft = a
    ref, data = nk._G['ref'], nk._G['data']
    t_p = 2027.0 if timing == 'pause 2027.0' else ref['ac_time']
    kw = dict(WORLDS[w])
    if theft: kw['thefts'] = (t_p + 0.01,)
    pz = None if k == 0 else dict(trigger=t_p, dur=k / 12, **VAR[var])
    o = simulate2(ref, data, t_end=2040.0, pause=pz, **kw)
    return dict(world=w, timing=timing, k=k, var=var, theft=theft, **summarize(o, t_p, k / 12))
if __name__ == '__main__':
    T = [(w, tm, 0, 'none', th) for w in WORLDS for tm in ['pause 2027.0', 'pause at US AC'] for th in [False, True]]
    T += list(itertools.product(WORLDS, ['pause 2027.0', 'pause at US AC'], [6, 12, 24], VAR, [False, True]))
    with mp.Pool(4, initializer=nk._init) as pool: R = pool.map(cell, T)
    json.dump(R, open('e2_pause.json', 'w')); print(len(R), 'done')
