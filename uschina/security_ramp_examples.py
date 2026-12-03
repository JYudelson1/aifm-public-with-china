"""Design prototype (2026-12-03): rate-based security ramp examples. Rate = (1/base human-only years) x min(cap, AIFM AI-R&D uplift^alpha) x pause speed-up while paused.
Not wired into the explorer yet; pending Joey's OK on the defaults. Writes figures/security_ramp_examples.png."""
import sys, json, numpy as np
sys.path.insert(0,'.')
from _ramp_worlds import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
vg._G['dc'] = (d, c)
END = dict(partial=vg.HARD['partial'], strong=vg.HARD['strong'])
BASE = dict(partial=2.0, strong=4.0); A, CAP, M = 0.5, 5.0, 4.0
def lvl(name, at_pause, boost=True):
    h = {k: v for k, v in END[name].items() if k not in ('t_min',)}
    h.update(ramp=BASE[name], ai_alpha=A, ai_cap=CAP, start=('pause' if at_pause else 2027.0))
    if boost: h['pause_boost'] = M
    return h
PP = lambda trig, dur: [dict(trigger=trig, dur=dur, kind='training', overhang=True)]
mc3w = {s['i']: s for s in S3}
WORLDS = [('fast world (US TED-AI early 2029)', 2097), ('AIFM-median world (TED-AI ~2030)', None)]
cols = [('6-mo pause, Jan 2027', 2027.0, 0.5), ('12-mo pause, Jan 2027', 2027.0, 1.0), ('6-mo pause at US AC', 'AC', 0.5), ('12-mo pause at US AC', 'AC', 1.0)]
fig, ax = plt.subplots(2, 4, figsize=(15, 6.4), sharey=True)
C = dict(partial='#257de0', strong='#f47230')
rows = []
for r, (wl, wi) in enumerate(WORLDS):
    if wi is None:
        from race import load_reference
        ref, data = vg.ref_for('median'); lp = dict(mc3w[2097]['leak'])   # median takeoff; leak params from a typical calibrated world
        lp['cap_gap_G'] = np.inf if lp['cap_gap_G'] is None else lp['cap_gap_G']
    else:
        ref, data, lp = world(mc3w[wi])
    base = {}
    for name in ('partial', 'strong'):
        o = simulate3(ref, data, t_end=2040, stop_at='TED-AI', deploy_cap='AC', harden=lvl(name, False), **lp)
        base[name] = o['harden']['full_at']
    for cix, (cl, trig, dur) in enumerate(cols):
        a = ax[r, cix]
        for name in ('partial', 'strong'):
            for at_pause in (True, False):
                o = simulate3(ref, data, t_end=2040, stop_at='TED-AI', deploy_cap='AC', harden=lvl(name, at_pause), pauses=PP(trig, dur), **lp)
                a.plot(o['t'], o['h'], color=C[name], lw=2, ls='-' if at_pause else '--',
                       label=f"{name}, {'starts at pause' if at_pause else 'starts Jan 2027'}")
                ps, pe = o['pauses'][0]
                hz = o['harden']
                hend = float(np.interp(pe, o['t'], o['h'])) if pe else None
                rows.append(dict(world=wl.split(' (')[0], pause=cl, level=name, start='at pause' if at_pause else 'Jan 2027',
                                 pause_span=f'{ps:.2f}–{pe:.2f}' if ps else '—', h_end=None if hend is None else round(hend, 2),
                                 full_at=None if hz['full_at'] is None else round(hz['full_at'], 2), nopause_full=round(base[name], 2) if base[name] else None))
        if ps: a.axvspan(ps, pe, color='#9c9c9c', alpha=0.18, lw=0)
        a.axvline(ref['ac_time'], color='#6b6b6b', lw=1, ls=':')
        a.text(ref['ac_time'], 1.04, ' US AC', fontsize=8, color='#4a4a4a', va='bottom')
        lo = 2026.8 if trig == 2027.0 else ref['ac_time'] - 1.0
        a.set_xlim(lo, lo + 3.5); a.set_ylim(-0.02, 1.12)
        import matplotlib.ticker as mt
        a.xaxis.set_major_locator(mt.MultipleLocator(1.0)); a.xaxis.set_minor_locator(mt.MultipleLocator(0.5))
        a.xaxis.set_major_formatter(mt.FuncFormatter(lambda x, _: f'{int(x)}'))
        if trig == 2027.0: a.text(lo + 1.75, 0.08, 'Jan-2027 pause: "starts at pause"\n= "starts Jan 2027" (lines overlap)', fontsize=7.5, color='#4a4a4a')
        a.set_title(cl if r == 0 else '', fontsize=10)
        a.grid(alpha=0.25, lw=0.6); [a.spines[s].set_visible(False) for s in ('top', 'right')]
        if cix == 0: a.set_ylabel(wl + '\nsecurity level h (0 = current, 1 = full)', fontsize=9)
fig.legend(*ax[0, 0].get_legend_handles_labels(), fontsize=9, frameon=False, loc='lower center', ncol=4)
fig.suptitle('How fast security ramps (pause speed-up 4×, AI boost = √(AIFM AI R&D speedup), max 5×; grey = US pause)', fontsize=11)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig('figures/security_ramp_examples.png', dpi=130)
json.dump(rows, open('figures/security_ramp_examples.json', 'w'))
for x in rows: print(x)
for wl, wi in WORLDS:
    pass
