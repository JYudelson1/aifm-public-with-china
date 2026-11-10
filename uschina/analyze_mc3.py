import json, sys, numpy as np
D = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'mc3.json')); S = [s for s in D['samples'] if 'err' not in s]
H = 2045.0
def lagv(Ss, p):
    return np.array([((s['pol'][p]['ted_cn'] or H) - s['pol'][p]['ted_us']) * 12 for s in Ss if 'err' not in s['pol'][p] and s['pol'][p]['ted_us'] is not None])
def cell(L): return f'{np.median(L):.0f} [{np.percentile(L,10):.0f}, {np.percentile(L,90):.0f}] · {np.mean(L<0):.0%}' if len(L) else '—'
print(f'n = {len(S)} accepted samples\n')
print('| policy | China lag @TED-AI, mo: median [10, 90] · P(China first) | lead at pause end, mo (median [10,90]; <0 = China ahead) | US lead @US TED-AI, prog-yrs |'); print('|---|---|---|---|')
for p in D['policies']:
    L = lagv(S, p)
    E = np.array([s['pol'][p]['lead_at_pause_end'] for s in S if s['pol'][p].get('lead_at_pause_end') is not None], float)
    E = E[np.isfinite(E)] if len(E) else E
    G = np.array([s['pol'][p]['gap_py'] for s in S if s['pol'][p].get('gap_py') is not None])
    et = f'{np.median(E):.0f} [{np.percentile(E,10):.0f}, {np.percentile(E,90):.0f}]' if len(E) else '—'
    print(f'| {p} | {cell(L)} | {et} | {np.median(G):.1f} [{np.percentile(G,10):.1f}, {np.percentile(G,90):.1f}] |')
print('\n**Conditional on capacity-gap decay G** (China lag @TED-AI · P(China first))\n')
key = ['no policy', 'pause 24 mo at US AC', 'R&D ≤ 10%', 'counter-distillation (90% data cut)', 'algo leak closed (f=0)', 'full security (f=0, 90% cut, +6 mo)']
print('| subset | n | ' + ' | '.join(key) + ' |'); print('|---' * (len(key) + 2) + '|')
subsets = [('G = ∞ (IFP constant share)', lambda s: s['leak']['cap_gap_G'] is None),
           ('G > 5 OOM', lambda s: s['leak']['cap_gap_G'] is not None and s['leak']['cap_gap_G'] > 5),
           ('G ≤ 5 OOM (strong decay)', lambda s: s['leak']['cap_gap_G'] is not None and s['leak']['cap_gap_G'] <= 5),
           ('S0 < 0.45', lambda s: s['leak']['S0'] < 0.45), ('S0 ≥ 0.45', lambda s: s['leak']['S0'] >= 0.45),
           ('f < 0.5', lambda s: s['leak']['algo_frac'] < 0.5), ('f ≥ 0.5', lambda s: s['leak']['algo_frac'] >= 0.5)]
for lab, fn in subsets:
    Ss = [s for s in S if fn(s)]
    print(f'| {lab} | {len(Ss)} | ' + ' | '.join(cell(lagv(Ss, p)) for p in key) + ' |')
f = np.array([s['leak']['algo_frac'] for s in S]); S0 = np.array([s['leak']['S0'] for s in S])
print(f'\nposterior f 10/50/90: {np.percentile(f,[10,50,90]).round(2)};  S0: {np.percentile(S0,[10,50,90]).round(2)};  corr(f, S0) = {np.corrcoef(f, S0)[0,1]:+.2f}')
