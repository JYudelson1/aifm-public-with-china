import itertools, multiprocessing as mp, numpy as np
from china_inputs import *
import nk
def cell(a):
    f, d = a
    ref, data = nk._G['ref'], nk._G['data']
    o = simulate2(ref, data, t_end=2029.0, algo_frac=f, distill_oom=d)
    return a, lead_months(o, at=[2026.5, 2027.0, 2027.5, 2028.0, 2028.5, 2028.9])
if __name__ == '__main__':
    F = [0.0, 0.2, 0.4, 0.67, 0.9]; D = [0.0, 0.25, 0.5, 1.0, 2.0]
    with mp.Pool(4, initializer=nk._init) as pool: R = dict(pool.map(cell, list(itertools.product(F, D))))
    print('US lead in months at 2027.0 / 2028.0 / 2028.9 (China starts 7 mo behind in 2026; China 0.15x compute, -0.07 OOM/yr; 0.5x labor)\n')
    print('| algo frac \\ distill OOMs | ' + ' | '.join(str(d) for d in D) + ' |'); print('|---' * (len(D) + 1) + '|')
    for f in F:
        print(f'| {f} | ' + ' | '.join('/'.join(f'{x:.0f}' for x in R[(f, d)][[1, 3, 5]]) for d in D) + ' |')
