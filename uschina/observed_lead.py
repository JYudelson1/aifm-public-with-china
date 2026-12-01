"""Observed US lead over China on the Epoch Capabilities Index (ECI), from public release dates.

Data: data/epoch_eci_scores_2026-11.csv, Epoch AI's ECI scores as downloaded on 2026-12-01 (Epoch's Nov 2026 method;
CC-BY, Epoch AI). Lead at a checkpoint date c = c minus the date the US *public* frontier (running max of ECI by
release date) first reached the ECI of the best Chinese model released by c. The US frontier is interpolated
linearly between successive frontier models. This is a public-vs-public measure, so the model-side equivalent is
China's held capability against the US *deployed* frontier (US internal frontier minus the deploy lag).
"""
import csv, os, numpy as np
PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'epoch_eci_scores_2026-11.csv')

def _load():
    out = []
    for r in csv.DictReader(open(PATH)):
        if not r['eci'] or not r['date']:
            continue
        d = r['date']; t = int(d[:4]) + (int(d[5:7]) - 1) / 12 + (int(d[8:10]) - 1) / 365
        out.append((t, float(r['eci']), r['Country (of organization)'].strip(), r['Model']))
    return sorted(out)

def observed_leads(checks):
    P = _load()
    us = [(t, v) for t, v, c, m in P if 'United States' in c]
    cn = [(t, v, m) for t, v, c, m in P if c == 'China']
    tu = np.array([p[0] for p in us]); vu = np.maximum.accumulate([p[1] for p in us])
    res = []
    for c in checks:
        best = [x for x in cn if x[0] <= c]
        b = max(best, key=lambda x: x[1])
        k = int(np.searchsorted(vu, b[1]))
        du = tu[0] if k == 0 else tu[k - 1] + (tu[k] - tu[k - 1]) * (b[1] - vu[k - 1]) / max(vu[k] - vu[k - 1], 1e-9)
        res.append(dict(t=c, lead=float(12 * (c - du)), cn_model=b[2], cn_eci=b[1]))
    return res

if __name__ == '__main__':
    for r in observed_leads(np.arange(2023.5, 2026.95, 0.25).tolist() + [2026.9]):
        print(f"{r['t']:.2f}  {r['lead']:5.1f} mo   best CN: {r['cn_model']} ({r['cn_eci']:.1f})")
