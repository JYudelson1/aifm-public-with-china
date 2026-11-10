import json, sys, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
C = ['#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#e87ba4']
INK, INK2, GRID, SURF = '#0b0b0b', '#52514e', '#e4e3df', '#fcfcfb'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': GRID, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.spines.top': False, 'axes.spines.right': False, 'figure.facecolor': SURF, 'axes.facecolor': SURF})
D = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'mc3.json'))
OUTP = sys.argv[2] if len(sys.argv) > 2 else 'figures/fig_mc3'
S = [s for s in D['samples'] if 'err' not in s]
H = 2045.0
N = len(S)

def lags(pol):
    out, cens, first = [], 0, []
    for s in S:
        p = s['pol'].get(pol)
        if not p or 'err' in p or p['ted_us'] is None: continue
        if p['ted_cn'] is None: out.append((H - p['ted_us']) * 12); cens += 1
        else: out.append((p['ted_cn'] - p['ted_us']) * 12)
        first.append(out[-1] < 0)
    return np.array(out), cens, np.mean(first) if first else np.nan

def gaps(pol):
    return np.array([s['pol'][pol]['gap_py'] for s in S if s['pol'].get(pol, {}).get('gap_py') is not None])

ORDER = [('no policy', 'No US policy'),
         None,
         ('pause 6 mo in 2027', 'Pause 6 mo in 2027'),
         ('pause 12 mo in 2027', 'Pause 12 mo in 2027'),
         ('pause 24 mo in 2027', 'Pause 24 mo in 2027'),
         ('pause 12 mo in 2027, no overhang', 'Pause 12 mo in 2027, buildout paused too'),
         None,
         ('pause 6 mo at US AC', 'Pause 6 mo at US Automated Coder'),
         ('pause 12 mo at US AC', 'Pause 12 mo at US AC'),
         ('pause 24 mo at US AC', 'Pause 24 mo at US AC'),
         ('pause 12 mo at US AC, no overhang', 'Pause 12 mo at US AC, buildout paused too'),
         None,
         ('R&D ≤ 25%', 'R&D ≤ 25% of compute (from 2027)'),
         ('R&D ≤ 10%', 'R&D ≤ 10% of compute (from 2027)'),
         None,
         ('counter-distillation (90% data cut)', 'Counter-distillation (90% of harvested data cut)'),
         ('restricted deployment (+6 mo)', 'Restricted deployment (+6 mo before public)'),
         ('algo leak closed (f=0)', 'Algorithm leak closed (f = 0)'),
         ('full security (f=0, 90% cut, +6 mo)', 'Full security (all three)'),
         ('full security + pause 24 mo at AC', 'Full security + pause 24 mo at AC'),
         ('full security + R&D ≤ 10%', 'Full security + R&D ≤ 10%')]

# ---------- Figure A: lag at TED-AI with 80% intervals
rows = [r for r in ORDER]
fig, axes = plt.subplots(1, 2, figsize=(13, 9.0), sharey=True, dpi=200, gridspec_kw=dict(width_ratios=[1.35, 1]))
y = 0; yt, yl = [], []
for r in rows[::-1]:
    if r is None:
        y += 0.5; continue
    key, lab = r
    L, cens, pf = lags(key); G = gaps(key)
    for ax, v, unit in [(axes[0], L, 'mo'), (axes[1], G, 'py')]:
        if len(v) == 0: continue
        lo, med, hi = np.percentile(v, [10, 50, 90])
        ax.plot([lo, hi], [y, y], color=C[0], lw=3, alpha=0.35, solid_capstyle='round')
        ax.plot(med, y, 'o', color=C[0], ms=7, mec=SURF, mew=1.5)
    lo, med, hi = np.percentile(L, [10, 50, 90])
    axes[0].text(1.0, y, f'  {med:.0f} [{lo:.0f}, {hi:.0f}] mo\n  P(China first) {pf:.0%}', transform=axes[0].get_yaxis_transform(),
                 va='center', fontsize=7.5, color=INK2, linespacing=1.2)
    glo, gmed, ghi = np.percentile(G, [10, 50, 90])
    axes[1].text(1.0, y, f'  {gmed:.1f} [{glo:.1f}, {ghi:.1f}]', transform=axes[1].get_yaxis_transform(), va='center', fontsize=7.5, color=INK2)
    yt.append(y); yl.append(lab); y += 1
for ax in axes:
    ax.axvline(0, color=INK2, lw=0.8); ax.grid(axis='x', color=GRID, lw=0.6)
axes[0].set_yticks(yt); axes[0].set_yticklabels(yl)
axes[0].set_xlabel('China lag behind US at TED-AI (months; < 0 = China first)')
axes[1].set_xlabel('US lead at US TED-AI (2026-equivalent progress-years)')
axes[0].set_title('Calendar months', loc='left', color=INK, fontsize=11)
axes[1].set_title('Progress-years (OOM gap ÷ 2026 progress rate)', loc='left', color=INK, fontsize=11)
lo0, hi0 = axes[0].get_xlim(); axes[0].set_xlim(max(lo0, -40), min(hi0, 60))
lo1, hi1 = axes[1].get_xlim(); axes[1].set_xlim(max(lo1, -15), min(hi1, 8))
fig.suptitle(f'Lag at TED-AI under US policies: median and 80% interval over {N} samples '
             f'(v3: gap-share distillation)', x=0.01, ha='left', color=INK, fontsize=11.5)
fig.text(0.01, 0.01, 'Dot = median; bar = 10th–90th percentile. Gap-share distillation (IFP) with capacity-gap decay; leak params from priors, kept if no-policy lead is 4–12 mo in 2027 and 2028. '
         'China never reaching TED-AI by 2045 is counted at 2045.', fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 0.94, 0.95)); fig.subplots_adjust(wspace=0.42); fig.savefig(OUTP + '_lag.png')

# ---------- Figure B: lead over time, median + 80% band
grid = np.array(D['grid'])
PB = [('no policy', 'No US policy'), ('pause 24 mo at US AC', 'Pause 24 mo at US AC'),
      ('R&D ≤ 10%', 'R&D ≤ 10% of compute'), ('full security (f=0, 90% cut, +6 mo)', 'Full security (algo leak closed, 90% data cut, +6 mo deploy)')]
fig, axes = plt.subplots(2, 2, figsize=(12, 7.5), sharex=True, sharey=True, dpi=200)
for ax, (key, lab), c in zip(axes.flat, PB, C):
    M = np.array([[np.nan if v is None else v for v in s['pol'][key]['lead']] for s in S if 'err' not in s['pol'][key]], float)
    lo, med, hi = (np.nanpercentile(M, q, axis=0) for q in (10, 50, 90))
    ok = np.sum(np.isfinite(M), axis=0) >= max(2, 0.5 * len(M))
    ax.fill_between(grid[ok], lo[ok], hi[ok], color=c, alpha=0.22, lw=0)
    ax.plot(grid[ok], med[ok], color=c, lw=2)
    base = np.array([[np.nan if v is None else v for v in s['pol']['no policy']['lead']] for s in S], float)
    if key != 'no policy':
        ax.plot(grid[ok], np.nanmedian(base, axis=0)[ok], color=INK2, lw=1, ls='--', label='no-policy median')
        ax.legend(frameon=False, fontsize=8, loc='lower left')
    ax.axhline(0, color=INK2, lw=0.8); ax.grid(axis='y', color=GRID, lw=0.6)
    ax.set_title(lab, loc='left', fontsize=10.5, color=INK)
    ax.set_ylim(-30, 30)
for ax in axes[:, 0]: ax.set_ylabel('US lead (months of US active time)\n< 0 = China ahead')
for ax in axes[1]: ax.set_xlabel('year')
fig.suptitle(f'US lead over time: median and 80% band over {N} samples', x=0.01, ha='left', color=INK, fontsize=12)
fig.text(0.01, 0.005, 'Each sample ends once both countries pass ASI, so later years summarize only the slower-takeoff samples (shown where ≥50% of samples remain).\n'
         'Lead = how long ago, in US active time (pauses excluded), the US had China\'s current capability.', fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(OUTP + '_lead.png')
print('ok', N)
