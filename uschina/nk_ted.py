import json
R = json.load(open('nk_central.json'))
def tab(timing, regime, jump):
    rows = [r for r in R if r['timing']==timing and r['regime']==regime and r['jump']==jump and r['overhang'] and r['kind']=='training']
    ks = sorted({r['k'] for r in rows}); ns = sorted({r['n'] for r in rows})
    print(f"\n**{timing} · {regime} · {jump}** — China lag at TED-AI, wall-clock months (gap in 2026-progress-years)\n")
    print('| n \\ k | ' + ' | '.join(f'{k} mo' for k in ks) + ' | no pause |'); print('|---'*(len(ks)+2)+'|')
    def c(m):
        if m['ted_us'] is None: return 'US none'
        lag = '∞' if m['ted_cn'] is None else f"{(m['ted_cn']-m['ted_us'])*12:.0f}"
        return f"{lag} ({m['ted_gap_py26']:.1f})"
    for n in ns:
        cs=[c(next(r for r in rows if r['n']==n and r['k']==k)['pause']) for k in ks]
        print(f'| {n} mo | '+' | '.join(cs)+f" | {c(next(r for r in rows if r['n']==n and r['k']==6)['nopause'])} |")
for timing in ['now (2027.0)', 'at AC']:
    for regime, jump in [('own engine only','cumulative'),('rope (perfect distill, lag n)','cumulative'),('rope + algos (lag n)','offset')]:
        tab(timing, regime, jump)
