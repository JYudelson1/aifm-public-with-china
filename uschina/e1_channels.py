import multiprocessing as mp, numpy as np
from china_inputs import *
import nk
W = {'A algo-led (f=0.4, δ=0.25)': dict(algo_frac=0.4, distill_oom=0.25),
     'B mixed (f=0.4, δ=0.5)': dict(algo_frac=0.4, distill_oom=0.5),
     'C distill-led (f=0.2, δ=1.0)': dict(algo_frac=0.2, distill_oom=1.0)}
B = W['B mixed (f=0.4, δ=0.5)']
ROWS = [
 ('own engine only', dict()),
 ('+ US algorithms only (f=0.4)', dict(algo_frac=0.4)),
 ('+ distillation only (δ=0.5, deployed teacher)', dict(distill_oom=0.5)),
 ('+ stolen internal transcripts only (δ=0.5, internal teacher, 1-mo access)', dict(distill_oom=0.5, teacher='internal', access_lag=1/12)),
 ('B: algos + distillation', B),
 ('B + weights stolen at US AC: helper agents only', dict(B, thefts=('AC',), distill_from_stolen=False)),
 ('B + weights stolen at US AC: helpers + teacher', dict(B, thefts=('AC',))),
 ('B + weights stolen at US SAR: helpers + teacher', dict(B, thefts=('SAR-level-experiment-selection-skill',))),
 ('B + weights stolen 2028.0: helpers + teacher', dict(B, thefts=(2028.0,))),
 ('own engine + weights at US AC: helpers only', dict(thefts=('AC',), distill_from_stolen=False)),
 ('own engine + weights at US AC: helpers + teacher (δ=0.5)', dict(thefts=('AC',), distill_oom=0.5, teacher='none')),
]
def cell(r):
    lab, kw = r
    ref, data = nk._G['ref'], nk._G['data']
    o = simulate2(ref, data, t_end=2040.0, **kw)
    m = o['milestones']
    L = lead_months(o, at=[2028.0])
    f = lambda x: '—' if x is None else f'{x:.2f}'
    def lag(k, w):
        u, c = m[k]['us'], m[k][w]
        return '—' if u is None else ('>' + f'{(2040-u)*12:.0f}' if c is None else f'{(c-u)*12:.0f}')
    return f"| {lab} | {L[0]:.0f} | {f(m['AC']['cn_own'])} | {f(m['TED-AI']['cn_own'])} / {f(m['TED-AI']['cn_held'])} | {lag('AC','cn_held')} | {lag('TED-AI','cn_own')} / {lag('TED-AI','cn_held')} |"
if __name__ == '__main__':
    with mp.Pool(4, initializer=nk._init) as pool: out = pool.map(cell, ROWS)
    print('No US policy. US (AIFM mainline): AC 2029.23, TED-AI 2030.00.\n')
    print('| China gets… | lead 2028 (mo) | China AC (own) | China TED-AI own / held | lag @AC held (mo) | lag @TED-AI own / held (mo) |')
    print('|---|---|---|---|---|---|'); print('\n'.join(out))
