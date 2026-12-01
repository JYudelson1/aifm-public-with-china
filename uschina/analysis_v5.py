"""v5 tables: every headline probability with sampling uncertainty, unweighted and ECI-backtest-weighted.

Inputs: mc3.json, mc4.json, mc_security.json, eci_weights.json (all produced by run_v5.sh).
Output: markdown on stdout (run_v5 writes it to docs/results/v5_tables.md).

Uncertainty: P(China first) gets a Wilson 90% interval (unweighted) and a bootstrap 90% interval over worlds
(ECI-weighted). Differences against the no-policy / no-security baseline are PAIRED (same worlds), bootstrapped.
These intervals are Monte Carlo sampling error only: they say nothing about whether the priors are right.
"""
import json, numpy as np
from observed_lead import observed_leads

H = 2045.0
RNG = np.random.default_rng(7)
NB = 4000
W_ALL = {int(k): v for k, v in json.load(open('eci_weights.json'))['weights'].items()}

def wilson(k, n, z=1.645):
    if n == 0: return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

def weights(ids):
    w = np.array([W_ALL.get(i, np.nan) for i in ids], float)
    if np.any(~np.isfinite(w)): w = np.where(np.isfinite(w), w, 0.0)
    return w / w.sum()

def boot_w(x, w, idx):
    """Weighted mean of x over bootstrap resamples idx (NB x n)."""
    ww = w[idx]; return (ww * x[idx]).sum(1) / ww.sum(1)

def pct(a): return f'{a:.0%}'
def pfirst_cells(first, ids, base=None):
    """first: bool array (China first) aligned with ids. base: baseline bool array (same worlds) for paired diffs."""
    n = len(first); k = int(first.sum()); lo, hi = wilson(k, n)
    w = weights(ids); idx = RNG.integers(0, n, (NB, n))
    bw = boot_w(first.astype(float), w, idx)
    cells = [f'{k / n:.0%} [{lo:.0%}, {hi:.0%}]', f'{(w * first).sum():.0%} [{np.percentile(bw, 5):.0%}, {np.percentile(bw, 95):.0%}]']
    if base is not None:
        d = first.astype(float) - base.astype(float); bd = d[idx].mean(1)
        cells.append(f'{d.mean():+.0%} [{np.percentile(bd, 5):+.0%}, {np.percentile(bd, 95):+.0%}]')
    return cells

def lag_of(us, cn): return np.nan if us is None else ((cn if cn is not None else H) - us) * 12
def q(v, d=0, p=(10, 50, 90)):
    v = np.array([x for x in v if x is not None and np.isfinite(x)], float)
    if not len(v): return '—'
    lo, md, hi = np.percentile(v, p); return f'{md:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]'

# ---------------------------------------------------------------- mc3: calibration + policies (everything public)
D3 = json.load(open('mc3.json')); S = [s for s in D3['samples'] if 'err' not in s]; R = D3['samples']
from collections import Counter
from mc3 import CH1, CH2, OBS1, OBS2, TOL, PRIORS
print('# v5 results tables\n')
print('All probabilities: unweighted, with a Wilson 90% interval, then ECI-backtest-weighted, with a bootstrap 90% interval. '
      'Intervals are Monte Carlo sampling error only.\n')
print('## Calibration (history matching, 2024.0 → 2026.9)\n')
err = Counter(r['err'].split(':')[0] if 'AC' not in r['err'] else 'AC out of range' for r in R if 'err' in r)
print(f'- Draws: {len(R)}; accepted: **{len(S)}**; rejected: {dict(err)}. Median tries per accepted world: {np.median([s["tries"] for s in S]):.0f}.')
ob = observed_leads(CH1 + CH2)
print(f'- Observed public-vs-public lead (Epoch ECI, Nov 2026 data): window 1 (2024.5–2025.75) mean **{OBS1:.1f} mo**; window 2 (2026.0–2026.9) mean **{OBS2:.1f} mo**; tolerance ±{TOL} mo each.')
print('- Per checkpoint, observed vs accepted worlds (median [10, 90]):\n')
print('| checkpoint | observed | model (public basis) |'); print('|---|---|---|')
P = np.array([s['cal']['path'] for s in S])
for k, o in enumerate(ob):
    print(f"| {o['t']:.2f} | {o['lead']:.1f} | {q(P[:, k], 1)} |")
print('\n- No-policy public lead going forward (NOT constrained; months, median [10, 90]): ' +
      '; '.join(f"{t}: {q([s['pub_lead'][t] for s in S], 1)}" for t in ['2026.9', '2027.5', '2028.0', '2029.0']))
print('\n**Prior → posterior** (10/50/90):\n')
print('| parameter | prior | posterior |'); print('|---|---|---|')
pr = np.random.default_rng(0)
for k, lab in [('S0', 'distillation share S0'), ('algo_frac', 'algorithm leak f'), ('algo_lag', 'algorithm lag (yr)'),
               ('access_lag', 'distillation access lag (yr)'), ('deploy_lag', 'US deploy lag (yr)'),
               ('cn_comp', 'China compute share 2026'), ('cn_comp_growth', 'China share trend (OOM/yr)'), ('cal_L0', 'gap in 2024.0 (mo)')]:
    pv = np.array([PRIORS[k](pr) for _ in range(4000)], float)
    post = np.array([s['leak']['cn_comp_2026' if k == 'cn_comp' else k] for s in S], float)
    print(f'| {lab} | {np.percentile(pv, [10, 50, 90]).round(3).tolist()} | {np.percentile(post, [10, 50, 90]).round(3).tolist()} |')
G = [s['leak']['cap_gap_G'] for s in S]
print(f"| capacity-gap scale G | 30% ∞ | {np.mean([g is None for g in G]):.0%} ∞ |")
ids3 = [s['i'] for s in S]; w3 = weights(ids3)
print(f'\nECI-backtest weights over these worlds: effective sample size {1 / np.sum(w3 ** 2):.0f} of {len(S)}.\n')

print('## Policies, everything publicly deployed (mc3)\n')
print('| policy | P(China first to TED-AI) | weighted | Δ vs no policy (paired) | China lag at TED-AI, mo [10, 90] | US TED-AI |')
print('|---|---|---|---|---|---|')
first = {p: np.array([lag_of(s['pol'][p]['ted_us'], s['pol'][p]['ted_cn']) < 0 for s in S]) for p in D3['policies']}
for p in D3['policies']:
    c = pfirst_cells(first[p], ids3, None if p == 'no policy' else first['no policy'])
    if p == 'no policy': c.append('—')
    print(f"| {p} | {' | '.join(c)} | {q([lag_of(s['pol'][p]['ted_us'], s['pol'][p]['ted_cn']) for s in S])} | {q([s['pol'][p]['ted_us'] for s in S], 1)} |")

# ---------------------------------------------------------------- ECI slopes
print('\n## China\'s ECI slope: last year vs a 12-month US pause in 2027\n')
EG = D3['eg']; j = {t: EG.index(t) for t in EG}
def slope(s, p, a, b, k='E_held'):
    E = s['pol'][p]['E'][k]
    return None if E[j[a]] is None or E[j[b]] is None else s['ppp'] * (E[j[b]] - E[j[a]]) / (b - a)
rows = [('model, last year (2025.9→2026.9; in-sample)', 'no policy', 2025.9, 2026.9),
        ('model, 2027 with no US policy', 'no policy', 2027.0, 2028.0),
        ('model, 2027 during a 12-month US training pause', 'pause 12 mo in 2027', 2027.0, 2028.0),
        ('model, 2027 during a 12-month pause, no chip overhang', 'pause 12 mo in 2027, no overhang', 2027.0, 2028.0),
        ('model, 2028 (year after that pause ends)', 'pause 12 mo in 2027', 2028.0, 2029.0),
        ('model, 2028 with no US policy', 'no policy', 2028.0, 2029.0)]
print('Model ECI uses the AIFM\'s own mapping (15 ECI points/yr for the US at mid-2026, old Epoch method). Median [10, 90] across worlds.\n')
print('| | China ECI pts/yr | US ECI pts/yr | China ÷ US (same worlds) |'); print('|---|---|---|---|')
for lab, p, a, b in rows:
    c = [slope(s, p, a, b) for s in S]; u = [slope(s, p, a, b, 'E_us') for s in S]
    us26 = [slope(s, 'no policy', 2025.9, 2026.9, 'E_us') for s in S]
    ratio = [x / y for x, y in zip(c, us26) if x is not None and y]
    print(f'| {lab} | {q(c, 1)} | {q(u, 1)} | {q(ratio, 2)} (vs US 2026) |')
pz = [slope(s, 'pause 12 mo in 2027', 2027.0, 2028.0) / slope(s, 'no policy', 2027.0, 2028.0) for s in S
      if slope(s, 'no policy', 2027.0, 2028.0)]
print(f'\nChina\'s 2027 slope during the pause as a share of its no-policy 2027 slope (paired): {q(pz, 2)}.')

# ---------------------------------------------------------------- mc4: mainline levers (deploy capped at AC)
try:
    D4 = json.load(open('mc4.json')); S4 = D4['samples']
    print('\n## Mainline levers, nothing above AC deployed (mc4)\n')
    print('| scenario | P(China first) | weighted | Δ vs A (paired) | China lag at TED-AI, mo [10, 90] | US TED-AI | China TED-AI |')
    print('|---|---|---|---|---|---|---|')
    ids4 = [s['i'] for s in S4]; sc0 = D4['scen'][0]
    f4 = {sc: np.array([lag_of(s['scen'][sc]['ted_us'], s['scen'][sc]['ted_cn']) < 0 for s in S4]) for sc in D4['scen']}
    for sc in D4['scen']:
        c = pfirst_cells(f4[sc], ids4, None if sc == sc0 else f4[sc0])
        if sc == sc0: c.append('—')
        print(f"| {sc} | {' | '.join(c)} | {q([lag_of(s['scen'][sc]['ted_us'], s['scen'][sc]['ted_cn']) for s in S4])} | "
              f"{q([s['scen'][sc]['ted_us'] for s in S4], 1)} | {q([s['scen'][sc]['ted_cn'] for s in S4], 1)} |")
except FileNotFoundError:
    pass

# ---------------------------------------------------------------- security decomposition
try:
    DS = json.load(open('mc_security.json'))
    names = list(DS[0]['res'].keys())
    print('\n## Which part of security does the work? (one component at a time, same worlds)\n')
    print('Each row switches on ONE part of the hardening package (others neutral), using each world\'s own draws. '
          '"China TED-AI delay" and "US TED-AI delay" are paired medians vs no security, in months.\n')
    idsS = [r['i'] for r in DS]
    for dep in ('capAC', 'public'):
        print(f"\n**{'Nothing above AC deployed (mainline)' if dep == 'capAC' else 'Frontier publicly deployed'}**\n")
        print('| variant | P(China first) | weighted | Δ vs no security (paired) | China TED-AI delay, mo [10, 90] | US TED-AI delay, mo | mean thefts |')
        print('|---|---|---|---|---|---|---|')
        base = np.array([lag_of(*r['res'][f'{dep}|no security'][:2]) < 0 for r in DS])
        for nm in [n.split('|', 1)[1] for n in names if n.startswith(dep + '|')]:
            V = [r['res'][f'{dep}|{nm}'] for r in DS]; B = [r['res'][f'{dep}|no security'] for r in DS]
            fs = np.array([lag_of(v[0], v[1]) < 0 for v in V])
            c = pfirst_cells(fs, idsS, None if nm == 'no security' else base)
            if nm == 'no security': c.append('—')
            dcn = [((v[1] or H) - (b[1] or H)) * 12 for v, b in zip(V, B)]
            dus = [(v[0] - b[0]) * 12 for v, b in zip(V, B) if v[0] is not None and b[0] is not None]
            print(f"| {nm} | {' | '.join(c)} | {q(dcn, 1)} | {q(dus, 1)} | {np.mean([v[2] for v in V]):.2f} |")
except FileNotFoundError:
    pass
