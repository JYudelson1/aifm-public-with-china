import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from race import *
import nk
from figs import C, INK, INK2, GRID, SURF
ref, data = load_reference()
n, k, t_p = 12, 6, 2027.0
def series(o):
    t = o['hist_t']; Eu = o['hist_us']; Ec = o['hist_cn']; pz = o['hist_paused']
    act = np.cumsum(np.where(pz, 0.0, np.diff(t, prepend=t[0]))); Eumax = np.maximum.accumulate(Eu)
    am = np.full(len(t), np.nan)
    for i in range(len(t)):
        if Ec[i] <= Eumax[i]:
            j = np.searchsorted(Eumax[:i + 1], Ec[i]); am[i] = (act[i] - act[j]) * 12
        else:
            j = np.searchsorted(np.maximum.accumulate(Ec)[:i + 1], Eu[i]); am[i] = -(t[i] - t[j]) * 12
    m = t >= t_p
    return t[m], am[m], ((Eu - Ec) / ref['anchor_progress_rate'])[m]
fig, axes = plt.subplots(2, 2, figsize=(11, 7), sharex=True, dpi=200)
for col, reg in enumerate(['rope (perfect distill, lag n)', 'own engine only']):
    kw = dict(nk.regimes(n / 12)[reg]); kw.pop('algo_override', None)
    common = dict(t0=t_p, t_end=2030.0, dt=0.01, cn_lag0=n / 12, **kw)
    for lab, extra, c in [('no pause', {}, C[0]), (f'US pauses {k} mo (2027.0–2027.5)', dict(pause=dict(trigger=t_p, dur=k / 12, kind='training', overhang=True)), C[1])]:
        t, am, py = series(simulate(ref, data, **extra, **common))
        axes[0, col].plot(t, am, color=c, lw=2, label=lab); axes[1, col].plot(t, py, color=c, lw=2, label=lab)
    for ax in axes[:, col]:
        ax.axvspan(t_p, t_p + k / 12, color=GRID, alpha=0.6, lw=0); ax.axhline(0, color=INK2, lw=0.8); ax.grid(axis='y', color=GRID, lw=0.6)
    axes[0, col].set_title({'rope (perfect distill, lag n)': 'Water skier: China gets exactly what the US had 12 mo ago',
                            'own engine only': 'Own engine: no leaks, China runs on 0.15× compute'}[reg], loc='left', fontsize=10, color=INK)
axes[0, 0].set_ylabel('US lead, months\n(US active time; pause excluded)'); axes[1, 0].set_ylabel('US lead, 2026-progress-years\n(OOM gap ÷ 1.53 OOM/yr)')
axes[0, 0].set_ylim(0, 22); axes[0, 1].set_ylim(0, 22)
axes[1, 0].set_xlabel('year'); axes[1, 1].set_xlabel('year'); axes[0, 0].legend(frameon=False, fontsize=8.5, loc='upper left')
axes[1, 0].text(t_p + 0.02, axes[1, 0].get_ylim()[1] * 0.9, 'pause', fontsize=8, color=INK2)
fig.suptitle('12-month lead, 6-month US pause starting 2027 (AIFM mainline parameters)', x=0.01, ha='left', fontsize=12, color=INK)
fig.tight_layout(); fig.savefig('figures/fig_skier.png')
