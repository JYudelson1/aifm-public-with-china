import multiprocessing as mp, itertools
from china_inputs import *
import nk
def cell(a):
    f, lag, d = a
    ref, data = nk._G['ref'], nk._G['data']
    o = simulate2(ref, data, t_end=2040.0, algo_frac=f, algo_lag=lag / 12, distill_oom=d)
    m = o['milestones']; L = lead_months(o, at=[2027.0, 2028.0, 2028.9])
    u, c = m['TED-AI']['us'], m['TED-AI']['cn_held']
    return a, L, (None if c is None else (c - u) * 12)
if __name__ == '__main__':
    T = list(itertools.product([0.2, 0.4, 0.67], [0, 1, 3, 6, 12], [0.0, 0.5]))
    with mp.Pool(4, initializer=nk._init) as pool: R = pool.map(cell, T)
    print('| algo frac | algo lag | distill δ | lead 2027 / 2028 / 2028.9 (mo) | China lag @TED-AI (mo) |'); print('|---|---|---|---|---|')
    for (f, lag, d), L, tl in R:
        print(f"| {f} | {lag} mo | {d} | {'/'.join(f'{x:.0f}' for x in L)} | {'>120' if tl is None else f'{tl:.0f}'} |")
