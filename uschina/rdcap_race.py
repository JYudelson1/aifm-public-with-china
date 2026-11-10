import json, numpy as np, multiprocessing as mp, itertools
from race import *
import nk
LAG0 = 0.58
REG = {
  'own engine (no leaks)': dict(weights_theft=False, transcripts=False, distill=False, algos=False),
  'rope 7 mo (perfect distill)': dict(weights_theft=False, transcripts=False, algos=False, dist_cfg=dict(lag=0.0, L_dist=LAG0, d_dist=0.0)),
  'calibrated leaky (SL2, public API)': dict(weights_theft=False),
  'hardened (SL5 + restricted)': dict(weights_theft=False, security='SL5', deploy='restricted'),
}
SHARES = [0.62, 0.40, 0.25, 0.10, 0.05]
def cell(args):
    reg, share, jump = args
    ref, data = nk._G['ref'], nk._G['data']
    o = simulate(ref, data, t0=2026.0, t_end=2045.0, dt=0.01, cn_lag0=LAG0, jump_mode=jump,
                 rd_cap=dict(start=2027.0, share=share), **REG[reg])
    L = lead_series(o) * 12
    t = o['t']; rate = ref['anchor_progress_rate']
    at = lambda y: float(L[min(np.searchsorted(t, y), len(t)-1)])
    (tu, tc) = o['milestones']['TED-AI']; (au, ac) = o['milestones']['AC']
    gap_ted = None
    if tu: i = np.searchsorted(t, tu); gap_ted = float((o['E_us'][i] - o['E_cn'][i]) / rate)
    return dict(reg=reg, share=share, jump=jump, lead2028=at(2028.0), lead_atUSAC=at(au) if au else None,
                ac_us=au, ac_cn=ac, ted_us=tu, ted_cn=tc, gap_ted_py26=gap_ted,
                ever_cn_ahead=bool((o['E_cn'] > np.maximum.accumulate(o['E_us']) + 1e-6).any()))
if __name__ == '__main__':
    tasks = list(itertools.product(REG, SHARES, ['cumulative', 'offset']))
    with mp.Pool(4, initializer=nk._init) as pool: R = pool.map(cell, tasks)
    json.dump(R, open('rdcap_race.json', 'w'))
    f = lambda x, d=2: '—' if x is None else f'{x:.{d}f}'
    for jump in ['cumulative', 'offset']:
        print(f'\n**{jump} jump mode** (mandate from 2027.0; China starts 7 mo behind; no random weights theft)\n')
        print('| China regime | US R&D share | US TED-AI | China TED-AI | China lag @TED-AI (mo) | gap @US TED-AI (2026-prog-yrs) | lead 2028 (mo) | lead at US AC (mo) | China ever ahead |')
        print('|---|---|---|---|---|---|---|---|---|')
        for r in [x for x in R if x['jump'] == jump]:
            lag = None if (r['ted_us'] is None) else (((r['ted_cn'] or 2045.0) - r['ted_us']) * 12)
            lagtxt = '—' if lag is None else (f'{lag:.0f}' + ('+' if r['ted_cn'] is None else ''))
            print(f"| {r['reg']} | {r['share']:.0%} | {f(r['ted_us'])} | {f(r['ted_cn'])} | {lagtxt} | {f(r['gap_ted_py26'],1)} | {f(r['lead2028'],0)} | {f(r['lead_atUSAC'],0)} | {'yes' if r['ever_cn_ahead'] else 'no'} |")
