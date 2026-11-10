import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from race import *
from figs import C, INK, INK2, GRID, SURF
from scenarios import SCEN
KEY = [('B0 baseline (SL2, public)', 'Baseline: leaky, no pause'), ('B5 SL5 + restricted', 'Harden: SL5 + no frontier API'),
       ('P1 pause@AC 1y, leaky', 'Pause 1y at AC, leaky'), ('P3 pause@AC 1y, hardened', 'Pause 1y at AC, hardened'),
       ('R2 pace +1 OOM, hardened', 'Pace +1 OOM, hardened')]
fig, axes = plt.subplots(2, 1, figsize=(10, 8), dpi=200)
for ax, (w, ov, te) in zip(axes, [('central', None, 2035.), ('slow', dict(ai_research_taste_slope=1.5), 2040.)]):
    ref, data = load_reference(overrides=ov)
    for (k, lab), c in zip(KEY, C):
        o = simulate(ref, data, t_end=te, dt=0.01, **dict(SCEN[k], weights_theft=False))
        gap = o['E_us'] - o['E_cn']
        ax.plot(o['t'], gap, color=c, lw=2, label=lab)
        ted = o['milestones']['TED-AI'][0]
        if ted: ax.plot(ted, np.interp(ted, o['t'], gap), 'o', color=c, ms=8, mec=SURF, mew=1.5)
    ax.axhline(0, color=INK2, lw=0.8); ax.grid(axis='y', color=GRID, lw=0.6)
    ax.set_xlim(2026, te); ax.set_ylim(-1.5, 6)
    ax.set_title(f'{w} takeoff world   (dot = US reaches TED-AI)', loc='left', color=INK, fontsize=11)
    ax.set_ylabel('US − China capability gap\n(OOMs of effective compute)')
    ax.text(2026.1, -1.3, 'below 0 = China ahead', fontsize=8, color=INK2)
axes[1].set_xlabel('year')
axes[0].legend(frameon=False, fontsize=8.5, loc='upper left', ncol=2)
fig.suptitle('Capability gap over time (AIFM-native mode, no weights theft so the lines show the policy, not theft luck)', x=0.01, ha='left', color=INK, fontsize=11)
fig.tight_layout(); fig.savefig('figures/fig_gap_ooms.png')
