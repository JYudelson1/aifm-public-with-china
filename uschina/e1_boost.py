import multiprocessing as mp, itertools
from china_inputs import *
import nk
def cell(a):
    f, lag, boost = a
    ref, data = nk._G['ref'], nk._G['data']
    o = simulate2(ref, data, t_end=2040.0, algo_frac=f, algo_lag=lag / 12, algo_boost=boost, distill_oom=0.5)
    m = o['milestones']; L = lead_months(o, at=[2027.0, 2028.0, 2028.9])
    u, c = m['TED-AI']['us'], m['TED-AI']['cn_held']
    return a, L, (None if c is None else (c - u) * 12)
if __name__ == '__main__':
    T = list(itertools.product([0.4, 0.67, 0.9], [0, 6], [True, False]))
    with mp.Pool(4, initializer=nk._init) as pool: R = pool.map(cell, T)
    print('δ = 0.5 throughout\n\n| algo frac | lag | Plan-A boost term | lead 2027/2028/2028.9 | China lag @TED-AI (mo) |'); print('|---|---|---|---|---|')
    for (f, lag, b), L, tl in R:
        print(f"| {f} | {lag} mo | {'on' if b else 'off'} | {'/'.join(f'{x:.0f}' for x in L)} | {'>120' if tl is None else f'{tl:.0f}'} |")
