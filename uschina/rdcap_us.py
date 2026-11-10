from race import *
ref, data = load_reference()
M = 0.10 / BASE_RD_SHARE
rows = [('baseline (62% R&D)', dict(share=0.62)), ('R&D 40%', dict(share=0.40)), ('R&D 25%', dict(share=0.25)),
        ('R&D 10%  [the mandate]', dict(share=0.10)), ('R&D 5%', dict(share=0.05)),
        ('training only x0.16', dict(mult=M, series=('training_H100e',))),
        ('experiments only x0.16', dict(mult=M, series=('experiment_H100e',))),
        ('research-inference only x0.16', dict(mult=M, series=('inference_H100e',)))]
print('| US alone, cut from 2027.0 | AC | SAR | TED-AI | ASI | TED-AI delay |'); print('|---|---|---|---|---|---|')
base = None
for lab, kw in rows:
    o = simulate(ref, data, t_end=2045.0, dt=0.01, rd_cap=dict(start=2027.0, **kw), weights_theft=False, transcripts=False, distill=False, algos=False)
    ms = [o['milestones'][k][0] for k in SHORT]
    base = base or ms[2]
    print(f"| {lab} | " + ' | '.join(f'{m:.2f}' if m else '—' for m in ms) + f" | {(ms[2]-base)*12:+.0f} mo |")
