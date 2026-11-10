import itertools, multiprocessing as mp
from race import *
import nk
from rdcap_race import REG, LAG0
def cell(a):
    reg, jump, cc, cg, share = a
    ref, data = nk._G['ref'], nk._G['data']
    o = simulate(ref, data, t0=2026.0, t_end=2045.0, dt=0.01, cn_lag0=LAG0, jump_mode=jump, cn_comp=cc, cn_comp_growth=cg,
                 rd_cap=dict(start=2027.0, share=share), **REG[reg])
    tu, tc = o['milestones']['TED-AI']
    return a, tu, tc
if __name__ == '__main__':
    T = list(itertools.product([('own engine (no leaks)', 'cumulative'), ('rope 7 mo (perfect distill)', 'offset'), ('calibrated leaky (SL2, public API)', 'offset')],
                               [0.05, 0.15, 0.30, 0.60], [-0.07, 0.0], [0.62, 0.25, 0.10]))
    T = [(r, j, cc, cg, s) for (r, j), cc, cg, s in T]
    with mp.Pool(4, initializer=nk._init) as pool: R = pool.map(cell, T)
    print('China lag at TED-AI in months (negative = China first). US TED-AI: 62% → 2030.00, 25% → 2031.05, 10% → 2032.34\n')
    print('| China regime / jump | China compute ÷ US (2026) | China trend | R&D 62% | R&D 25% | R&D 10% |'); print('|---|---|---|---|---|---|')
    for (reg, jump) in [('own engine (no leaks)', 'cumulative'), ('rope 7 mo (perfect distill)', 'offset'), ('calibrated leaky (SL2, public API)', 'offset')]:
        for cc, cg in itertools.product([0.05, 0.15, 0.30, 0.60], [-0.07, 0.0]):
            cs = []
            for s in [0.62, 0.25, 0.10]:
                (_, tu, tc) = next(x for x in R if x[0] == (reg, jump, cc, cg, s))
                cs.append('>' + f'{(2045 - tu) * 12:.0f}' if tc is None else f'{(tc - tu) * 12:.0f}')
            print(f'| {reg} / {jump} | {cc} | {cg:+.2f} OOM/yr | ' + ' | '.join(cs) + ' |')
