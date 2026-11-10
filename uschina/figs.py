import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
C = ['#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#e87ba4']
INK, INK2, GRID, SURF = '#0b0b0b', '#52514e', '#e4e3df', '#fcfcfb'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': GRID, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.spines.top': False, 'axes.spines.right': False, 'figure.facecolor': SURF, 'axes.facecolor': SURF})
def load(w, tag=''):
    by = {}
    for r in json.load(open(f'results_{w}{tag}.json')): by.setdefault(r['name'], []).append(r)
    return by
if __name__ == '__main__':
    KEY = [('B0 baseline (SL2, public)', 'Baseline (leaky, no pause)'), ('B5 SL5 + restricted', 'Harden (SL5 + no frontier API)'),
           ('P1 pause@AC 1y, leaky', 'Pause 1y at AC, leaky'), ('P3 pause@AC 1y, hardened', 'Pause 1y at AC, hardened'),
           ('R2 pace +1 OOM, hardened', 'Pace +1 OOM, hardened')]
    # --- fig 1: lead over time
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True, dpi=200)
    for ax, w, xmax in [(axes[0], 'central', 2034), (axes[1], 'slow', 2039)]:
        by = load(w)
        for (k, lab), c in zip(KEY, C):
            rs = by[k]; n = min(len(r['lead_ts']) for r in rs)
            t = np.array([p[0] for p in rs[0]['lead_ts'][:n]]); L = np.median([[p[1] for p in r['lead_ts'][:n]] for r in rs], axis=0)
            ax.plot(t, L, color=c, lw=2, label=lab)
            ax.annotate(lab.split(',')[0] if False else lab, (t[-1], L[-1]), xytext=(4, 0), textcoords='offset points', fontsize=7.5, color=INK2, va='center')
        ax.axhline(0, color=INK2, lw=0.8)
        ax.set_xlim(2026, xmax + 2.8); ax.grid(axis='y', color=GRID, lw=0.6)
        ax.set_title(f"{w} takeoff world", loc='left', color=INK, fontsize=11)
        ax.set_xlabel('year')
    axes[0].set_ylabel('US lead (years; median over theft draws)')
    axes[0].legend(frameon=False, fontsize=8, loc='upper left')
    fig.suptitle('US lead over China, AIFM-native ("cumulative") mode', x=0.01, ha='left', color=INK, fontsize=12)
    fig.tight_layout(); fig.savefig('figures/fig_lead_over_time.png')
    # --- fig 2: lag at TED-AI, both modes
    rows = [('B0 baseline (SL2, public)', 'Baseline: leaky, no pause'), ('B3 SL5', 'SL5 only (API still open)'), ('B5 SL5 + restricted', 'SL5 + restricted deploy'),
            ('P1 pause@AC 1y, leaky', 'Pause 1y @AC, leaky'), ('P7 pause@AC 2y, leaky', 'Pause 2y @AC, leaky'),
            ('P3 pause@AC 1y, hardened', 'Pause 1y @AC, hardened'), ('P6 pause@AC 2y, hardened', 'Pause 2y @AC, hardened'),
            ('P3+weights stolen at pause start', 'Pause 1y hardened + weights stolen'),
            ('R1 pace +1 OOM, leaky', 'Pace +1 OOM, leaky'), ('R2 pace +1 OOM, hardened', 'Pace +1 OOM, hardened'), ('R3 pace +2 OOM, hardened', 'Pace +2 OOM, hardened')]
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.4), sharey=True, dpi=200)
    for ax, w in zip(axes, ['central', 'slow']):
        cum, off = load(w), load(w, '_off'); H = {'central': 2035., 'slow': 2040.}[w] + 5
        for j, (tag, src, c, dy) in enumerate([('AIFM-native (pay full freight to build on stolen capability)', cum, C[0], -0.15), ('generous to China (stolen capability is a free base)', off, C[1], 0.15)]):
            for i, (k, lab) in enumerate(rows):
                kk = k if src is cum else '[off] ' + k
                if kk not in src: continue
                lags = [((r['TED-AI'][1] or H) - (r['TED-AI'][0] or H)) for r in src[kk]]
                y = len(rows) - 1 - i + dy
                ax.plot([np.percentile(lags, 10), np.percentile(lags, 90)], [y, y], color=c, lw=2, alpha=0.5, solid_capstyle='round')
                ax.plot(np.median(lags), y, 'o', color=c, ms=7, mec=SURF, mew=1.5, label=tag if i == 0 else None)
        ax.axvline(0, color=INK2, lw=0.8); ax.grid(axis='x', color=GRID, lw=0.6)
        ax.text(-0.04, -0.9, '← China first', ha='right', fontsize=8, color=INK2); ax.text(0.04, -0.9, 'US first →', fontsize=8, color=INK2)
        ax.set_title(f'{w} takeoff world', loc='left', color=INK, fontsize=11); ax.set_xlabel('China lag at TED-AI (years)'); ax.set_ylim(-1.2, len(rows) - 0.4)
    axes[0].set_yticks(range(len(rows))); axes[0].set_yticklabels([lab for _, lab in rows][::-1])
    fig.legend(*axes[0].get_legend_handles_labels(), frameon=False, fontsize=8.5, loc='lower center', ncol=2)
    fig.suptitle('How far behind is China when the US reaches TED-AI?  (dot = median, bar = 10–90% over weights-theft draws)', x=0.01, ha='left', color=INK, fontsize=11)
    fig.tight_layout(rect=(0, 0.06, 1, 1)); fig.savefig('figures/fig_lag_at_tedai.png')
    print('ok')
    