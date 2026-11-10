import json, numpy as np, sys
R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'nk_central.json'))
def cell(m, unit):
    if unit == 'mo':
        v = m['active_months']
        return 'CN ahead' if (v != v) else f'{v:.0f}'
    return f"{m['gap_py26']:.2f}"
def mat(timing, regime, jump, when, unit, overhang=True, kind='training', ref_cf=False):
    rows = [r for r in R if r['timing'] == timing and r['regime'] == regime and r['jump'] == jump and r['overhang'] == overhang and r['kind'] == kind]
    ns = sorted({r['n'] for r in rows}); ks = sorted({r['k'] for r in rows})
    out = ['| lead n \\ pause k | ' + ' | '.join(f'{k} mo' for k in ks) + ' | no pause |', '|---' * (len(ks) + 2) + '|']
    for n in ns:
        cs = []
        for k in ks:
            r = next(x for x in rows if x['n'] == n and x['k'] == k)
            cs.append(cell(r['pause'][when], unit))
        cf = next(x for x in rows if x['n'] == n and x['k'] == ks[-1])  # no-pause value at same 'when' depends on k; show k=6 one
        cf = next(x for x in rows if x['n'] == n and x['k'] == 6)
        out.append(f'| {n} mo | ' + ' | '.join(cs) + f" | {cell(cf['nopause'][when], unit)} |")
    return '\n'.join(out)
import io
buf = io.StringIO()
for timing in ['now (2027.0)', 'at AC']:
    for regime, jump in [('own engine only', 'cumulative'), ('rope (perfect distill, lag n)', 'cumulative'), ('rope (perfect distill, lag n)', 'offset'),
                         ('lossy rope (lag n/2, -0.5 OOM)', 'cumulative'), ('rope + algos (lag n)', 'cumulative'), ('rope + algos (lag n)', 'offset')]:
        print(f'\n#### Pause {timing} · {regime} · {jump}', file=buf)
        for when, lab in [('end', 'at pause end'), ('plus12', '12 months after resuming')]:
            for unit, ul in [('mo', 'active months'), ('py', '2026-progress-years')]:
                print(f'\n*Lead {lab}, in {ul}*\n', file=buf); print(mat(timing, regime, jump, when, unit), file=buf)
    for regime in ['own engine only', 'rope (perfect distill, lag n)']:
        for overhang, kind, lab in [(False, 'training', 'no compute overhang'), (True, 'full', 'full stop (research too)')]:
            print(f'\n#### Pause {timing} · {regime} · {lab}', file=buf)
            for when, wl in [('end', 'at pause end'), ('plus12', '12 months after resuming')]:
                print(f'\n*Lead {wl}, active months*\n', file=buf); print(mat(timing, regime, 'cumulative', when, 'mo', overhang, kind), file=buf)
open('nk_tables.md', 'w').write(buf.getvalue())
