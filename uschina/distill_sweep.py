import json, itertools, numpy as np, multiprocessing as mp
from race import *
import nk
D_L = [(0.0, 1/12), (0.0, 3/12), (3/12, 3/12), (6/12, 6/12)]   # (deploy lag, distill time) yrs
SHORT_OOM = [0.0, 0.25, 0.5, 1.0]
K = [0, 6, 12]
def cell(args):
    timing, (D, L), d, k, jump = args
    ref, data = nk._G['ref'], nk._G['data']
    t_p = 2027.0 if timing == 'now' else ref['ac_time']
    t0 = t_p - 1.5
    kw = dict(weights_theft=False, transcripts=False, algos=False, dist_cfg=dict(lag=D, L_dist=L, d_dist=d),
              t0=t0, t_end=min(max(t_p + k/12 + 3.0, ref['ted_ai_time'] + k/12 + 2.5), 2045.), dt=0.01, cn_lag0=D + L, jump_mode=jump)
    if k: kw['pause'] = dict(trigger=t_p, dur=k/12, kind='training', overhang=True)
    o = simulate(ref, data, **kw)
    m = nk.metrics(o, ref, t_p, k/12)
    return dict(timing=timing, D=D, L=L, d=d, k=k, jump=jump, m=m)
if __name__ == '__main__':
    tasks = list(itertools.product(['now', 'at AC'], D_L, SHORT_OOM, K, ['cumulative', 'offset']))
    with mp.Pool(4, initializer=nk._init) as pool: recs = pool.map(cell, tasks, chunksize=4)
    json.dump(recs, open('distill_sweep.json', 'w'))
    for timing in ['now', 'at AC']:
        for jump in ['cumulative', 'offset']:
            print(f'\n**Pause {timing}, {jump}**: lead just before pause → at pause end → China lag at TED-AI (months); [2026-progress-yrs gap at US TED-AI]\n')
            print('| deploy+distill lag | shortfall | no pause: lead / TED lag | k=6: end / TED lag | k=12: end / TED lag |'); print('|---|---|---|---|---|')
            for (D, L), d in itertools.product(D_L, SHORT_OOM):
                g = {r['k']: r['m'] for r in recs if r['timing']==timing and r['jump']==jump and r['D']==D and r['L']==L and r['d']==d}
                f = lambda v: 'CN ahead' if v != v else f'{v:.0f}'
                ted = lambda m: ('∞' if m['ted_cn'] is None else f"{(m['ted_cn']-m['ted_us'])*12:.0f}") + f" [{m.get('ted_gap_py26', float('nan')):.1f}]"
                print(f"| {(D+L)*12:.0f} mo ({D*12:.0f}+{L*12:.0f}) | {d} OOM | {f(g[0]['start']['active_months'])} / {ted(g[0])} | {f(g[6]['end']['active_months'])} / {ted(g[6])} | {f(g[12]['end']['active_months'])} / {ted(g[12])} |")
