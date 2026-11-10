import itertools, multiprocessing as mp
from china_inputs import *
from e2_pause import WORLDS
import nk
WORLDS = dict(WORLDS, **{'own engine only': dict()})
def cell(a):
    w, share, cc, cg = a
    ref, data = nk._G['ref'], nk._G['data']
    o = simulate2(ref, data, t_end=2040.0, rd_cap=dict(start=2027.0, share=share), cn_comp=cc, cn_comp_growth=cg, **WORLDS[w])
    m = o['milestones']['TED-AI']
    return a, m['us'], m['cn_held']
if __name__ == '__main__':
    T = list(itertools.product(WORLDS, [0.62, 0.25, 0.10], [0.15, 0.30], [-0.07, 0.0]))
    with mp.Pool(4, initializer=nk._init) as pool: R = pool.map(cell, T)
    print('R&D-share mandate from 2027.0. Cell = US TED-AI date / China lag at TED-AI (months; negative = China first)\n')
    print('| world | China compute, trend | 62% (baseline) | 25% | 10% |'); print('|---|---|---|---|---|')
    for w in WORLDS:
        for cc, cg in itertools.product([0.15, 0.30], [-0.07, 0.0]):
            cs = []
            for s in [0.62, 0.25, 0.10]:
                _, u, c = next(x for x in R if x[0] == (w, s, cc, cg))
                cs.append(f"{u:.2f} / " + ('>' + f'{(2040 - u) * 12:.0f}' if c is None else f'{(c - u) * 12:.0f}'))
            print(f'| {w} | {cc}×, {cg:+.2f}/yr | ' + ' | '.join(cs) + ' |')
