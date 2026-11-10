from race import *
for w, ov in [('central', None), ('slow', dict(ai_research_taste_slope=1.5))]:
    ref, data = load_reference(overrides=ov)
    for mode in ['cumulative', 'offset']:
        o = simulate(ref, data, weights_theft=False, jump_mode=mode, t_end=2029.0, dt=0.01)
        L = lead_series(o)
        print(w, mode, ' '.join(f"{y}:{L[np.searchsorted(o['t'],y)]*12:.1f}mo" for y in [2026.5,2027,2027.5,2028,2028.5,2028.9]))
