import json, numpy as np
D = json.load(open('mc3_ms.json')); S = D['samples']
H = 2045.0
LAB = {'no policy': 'No policy', 'pause 6 mo in 2027': 'Pause 6 mo in 2027', 'pause 12 mo in 2027': 'Pause 12 mo in 2027',
       'pause 24 mo in 2027': 'Pause 24 mo in 2027', 'pause 12 mo in 2027, no overhang': 'Pause 12 mo in 2027, buildout paused too',
       'pause 6 mo at US AC': 'Pause 6 mo at AC', 'pause 12 mo at US AC': 'Pause 12 mo at AC', 'pause 24 mo at US AC': 'Pause 24 mo at AC',
       'pause 12 mo at US AC, no overhang': 'Pause 12 mo at AC, buildout paused too', 'R&D ≤ 25%': 'R&D ≤ 25% of compute',
       'R&D ≤ 10%': 'R&D ≤ 10% of compute', 'counter-distillation (90% data cut)': 'Counter-distillation (90% data cut)',
       'restricted deployment (+6 mo)': 'Restricted deployment (+6 mo)', 'algo leak closed (f=0)': 'Algorithm leak closed',
       'full security (f=0, 90% cut, +6 mo)': 'Full security (all three)', 'full security + pause 24 mo at AC': 'Full security + pause 24 mo at AC',
       'full security + R&D ≤ 10%': 'Full security + R&D ≤ 10%'}
def dates(pol, key):
    v = np.array([np.inf if s['pol'][pol][key] is None else s['pol'][pol][key] for s in S])
    lo, med, hi = np.percentile(v, [5, 50, 95])
    f = lambda x: '>2045' if not np.isfinite(x) else f'{x:.1f}'
    return f'{f(med)} [{f(lo)}, {f(hi)}]'
def lag(pol):
    L = []
    for s in S:
        p = s['pol'][pol]
        if p['TED-AI_us'] is None: continue
        L.append(((p['TED-AI_cn_held'] or H) - p['TED-AI_us']) * 12)
    L = np.array(L); return f'{np.median(L):.0f}', f'{np.mean(L < 0):.0%}'
print(f'n = {len(S)} samples. Dates: median [5th, 95th percentile] (90% interval). China = held capability (own + distilled + stolen).\n')
print('| Policy | US AC | US TED-AI | China AC | China TED-AI | China lag @TED-AI (median, mo) | P(China first) |')
print('|---|---|---|---|---|---|---|')
for p in D['policies']:
    m, pf = lag(p)
    print(f"| {LAB[p]} | {dates(p,'AC_us')} | {dates(p,'TED-AI_us')} | {dates(p,'AC_cn_held')} | {dates(p,'TED-AI_cn_held')} | {m} | {pf} |")
