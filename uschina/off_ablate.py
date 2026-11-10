from race import *
for w, ov, te in [('central', None, 2035.), ('slow', dict(ai_research_taste_slope=1.5), 2040.)]:
    ref, data = load_reference(overrides=ov)
    for name, kw in [('B0 no-weights', dict(weights_theft=False)),
                     ('B0 no-weights no-tx', dict(weights_theft=False, transcripts=False)),
                     ('B0 no-weights restricted', dict(weights_theft=False, deploy='restricted')),
                     ('P1 leaky pause no-weights', dict(weights_theft=False, pause=dict(trigger='AC', dur=1.0, kind='training', overhang=True))),
                     ('P3 hardened pause no-weights', dict(weights_theft=False, security='SL5', deploy='restricted', pause=dict(trigger='AC', dur=1.0, kind='training', overhang=True))),
                     ]:
        o = simulate(ref, data, jump_mode='offset', t_end=te, dt=0.01, **kw)
        m = ' | '.join(f"{SHORT[k]} lag {('%.2f' % (b - a)) if (a and b) else (a, b)}" for k, (a, b) in o['milestones'].items())
        print(f"{w:8s} offset {name:30s} {m}")
