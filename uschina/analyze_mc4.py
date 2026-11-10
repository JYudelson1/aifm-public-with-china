import json, numpy as np
D = json.load(open('mc4.json')); S = D['samples']; H = 2045.0
def q(v, p=(5, 50, 95), d=1):
    v = np.array([np.inf if x is None else x for x in v], float)
    lo, md, hi = np.percentile(v, p)
    f = lambda x: '>2045' if not np.isfinite(x) else f'{x:.{d}f}'
    return f'{f(md)} [{f(lo)}, {f(hi)}]'
def qm(v, d=0):
    v = np.array([x for x in v if x is not None], float)
    return f'{np.median(v):.{d}f} [{np.percentile(v,10):.{d}f}, {np.percentile(v,90):.{d}f}]' if len(v) else '—'
print(f'n = {len(S)} samples. Mainline: nothing above AC is publicly deployed. Dates: median [90% interval]; months: median [80% interval].\n')
print('| scenario | US AC | US TED-AI | China AC | China TED-AI | lead at US AC (mo) | pause bought at AC (mo) | China lag @TED-AI (mo) | P(China first) |')
print('|---|---|---|---|---|---|---|---|---|')
for sc in D['scen']:
    V = [s['scen'][sc] for s in S]
    lag = [((v['ted_cn'] or H) - v['ted_us']) * 12 for v in V if v['ted_us'] is not None]
    print(f"| {sc} | {q([v['ac_us'] for v in V])} | {q([v['ted_us'] for v in V])} | {q([v['ac_cn'] for v in V])} | {q([v['ted_cn'] for v in V])} | "
          f"{qm([v['lead_at_us_ac'] for v in V])} | {qm([v['ac_pause_mo'] for v in V])} | {qm(lag)} | {np.mean(np.array(lag) < 0):.0%} |")
# drivers of pause bought in F
print('\n**What drives the pause you can afford at AC** (scenario F: harden + lead-burn, keep 3 mo). Median [80%] months bought:\n')
F = 'F harden + lead-burn pause at AC'
def split(name, key, cuts, src='hp'):
    print(f'- **{name}:** ' + '; '.join(
        f"{lo}–{hi}: {qm([s['scen'][F]['ac_pause_mo'] for s in S if lo <= s[src][key] < hi])} (n={sum(lo <= s[src][key] < hi for s in S)})"
        for lo, hi in cuts))
split('un-closable floor f_floor', 'f_floor', [(0.1, 0.2), (0.2, 0.3), (0.3, 0.41)])
split('hardening ramp (yr)', 'ramp', [(1, 1.7), (1.7, 2.4), (2.4, 3.01)])
split('effectiveness e', 'e', [(0.5, 0.65), (0.65, 0.8), (0.8, 0.96)])
split('distillation quality q after counter-distillation', 'q', [(0.5, 0.63), (0.63, 0.77), (0.77, 0.91)])
split('pre-hardening leak f0', 'algo_frac', [(0, 0.4), (0.4, 0.7), (0.7, 1.01)], src='leak')
for s in S: s['leak']['_ac'] = s['ac_ref']
split('US AC date (takeoff timing)', '_ac', [(2027, 2028.5), (2028.5, 2030.5), (2030.5, 2043)], src='leak')
