import json, sys, numpy as np
def fmt(x): return '—' if x is None else f'{x:+.2f}'
def summarize(world, tag=''):
    recs = json.load(open(f'results_{world}{tag}.json'))
    by = {}
    for r in recs: by.setdefault(r['name'], []).append(r)
    horizon = {'central': 2035.0, 'slow': 2040.0}[world]
    rows = []
    for name, rs in by.items():
        row = {'name': name}
        for ms in ['AC', 'TED-AI', 'ASI']:
            lags, cnfirst, us_t = [], [], []
            both_none = all(r[ms][0] is None and r[ms][1] is None for r in rs)
            for r in rs:
                tu, tc = r[ms]
                us_t.append(tu)
                tu_ = tu if tu is not None else horizon + 5; tc_ = tc if tc is not None else horizon + 5
                lags.append(tc_ - tu_); cnfirst.append(tc_ < tu_)
            lags = np.array(lags)
            row[ms] = (np.median(lags), np.percentile(lags, 10), np.percentile(lags, 90), np.mean(cnfirst),
                       np.median([u for u in us_t if u is not None]) if any(u is not None for u in us_t) else None,
                       any(r[ms][1] is None for r in rs), both_none)
        row['thefts'] = np.mean([r['thefts'] for r in rs])
        row['ever'] = np.mean([(r['min_lead'] is not None and r['min_lead'] < -0.01) for r in rs])
        rows.append(row)
    return rows
def table(world, tag=''):
    rows = summarize(world, tag)
    out = [f'### {world} world\n', '| scenario | US TED-AI | China lag @AC (yrs) | lag @TED-AI | lag @ASI | P(CN first to TED-AI) | P(CN ever ahead) | thefts/run |', '|---|---|---|---|---|---|---|---|']
    for r in rows:
        def cell(ms):
            med, lo, hi, p, _, never, both = r[ms]
            if both: return 'neither by horizon'
            s = f'{med:.2f}' if abs(hi - lo) < 0.03 else f'{med:.2f} [{lo:.2f}, {hi:.2f}]'
            return s + ('*' if never else '')
        out.append(f"| {r['name']} | {r['TED-AI'][4] if r['TED-AI'][4] is None else round(r['TED-AI'][4],2)} | {cell('AC')} | {cell('TED-AI')} | {cell('ASI')} | {r['TED-AI'][3]:.0%} | {r['ever']:.0%} | {r['thefts']:.1f} |")
    return '\n'.join(out)
if __name__ == '__main__':
    tag = sys.argv[1]
    for w in sys.argv[2:]: print(table(w, tag)); print()
