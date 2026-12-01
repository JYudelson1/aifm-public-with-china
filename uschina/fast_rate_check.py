"""Check fast_rate.FastRate against progress_model.progress_rate_at_time.

  python fast_rate_check.py points [n_worlds]        pointwise: random (t, logE, RS, boost, stolen) on mc3-style worlds
  python fast_rate_check.py worlds LO HI out.json     mc3.run_sample on worlds LO..HI-1 (4 procs)
  python fast_rate_check.py diff a.json b.json        max relative difference + any discrete differences

End-to-end: run `worlds` once with USCHINA_SLOW_RHS=1 (or on the pre-speedup commit) and once without, then `diff`.
"""
import sys, time, numpy as np
import mc3, nk, nk_mc
from race import scaled, progress_rate_at_time
from fast_rate import FastRate

def world(i, dists, corr):
    sm = nk_mc.pmc._sample_parameter_dict(dists, np.random.default_rng(np.random.SeedSequence(1000 + i)), corr)
    mp_ = {k: v for k, v in sm.items() if k in set(dists)}
    mp_.setdefault('horizon_extrapolation_type', nk_mc.mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', nk_mc.mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    return nk.ref_from_params(mp_)

def points(n_worlds):
    dists, corr = nk_mc.load_dists()
    worst = 0.0; ntot = 0; t_orig = t_fast = 0.0
    for i in range(n_worlds):
        try:
            ref, data = world(i, dists, corr)
        except Exception as e:
            print(i, 'skip', repr(e)[:80]); continue
        P, RS_0 = ref['prepared_params'], ref['RS_0']
        rng = np.random.default_rng(i)
        for dat in (data, scaled(data, comp=0.05, lab=0.5, comp_growth=-0.05, t0=2026.0)):
            fr = FastRate(dat, P, RS_0)
            assert fr.ok, 'fast path disabled'
            for _ in range(400):
                t = rng.uniform(2023.0, 2045.0)
                tt = np.asarray(ref['times'])
                logE = float(np.interp(t, tt, ref['progress'])) + rng.normal(0, 2.0)
                RS = float(np.exp(np.interp(t, tt, np.log(ref['RS'])))) * float(np.exp(rng.normal(0, 2)))
                boost = 1.0 if rng.random() < 0.5 else float(rng.uniform(1, 3))
                stolen = 0.0 if rng.random() < 0.5 else float(rng.uniform(0, 2))
                a0 = time.perf_counter(); a = progress_rate_at_time(t, [logE, RS], dat, P, RS_0=RS_0, boost=boost, stolen_rs_growth_rate=stolen)
                a1 = time.perf_counter(); b = fr._fast(t, logE, RS, boost, stolen)
                a2 = time.perf_counter(); t_orig += a1 - a0; t_fast += a2 - a1
                for x, y in zip(a, b):
                    rel = abs(x - y) / max(abs(x), 1e-300) if x != y else 0.0
                    worst = max(worst, rel)
                ntot += 1
    print(f'{ntot} points, max rel diff {worst:.2e}; orig {1e6*t_orig/ntot:.0f} us/call, fast {1e6*t_fast/ntot:.1f} us/call')


def worlds(ids, out):
    """mc3.run_sample on the given worlds -> JSON (run once with USCHINA_SLOW_RHS=1, once without, then `diff`)."""
    import json, multiprocessing as mp
    dists, corr = nk_mc.load_dists()
    t = time.time()
    with mp.Pool(4, initializer=mc3._winit, initargs=(dists, corr)) as pool:
        R = pool.map(mc3.run_sample, ids, chunksize=1)
    print(f'{len(ids)} worlds in {time.time() - t:.1f}s')
    json.dump(R, open(out, 'w'))

def diff(a, b):
    import json
    A, B = json.load(open(a)), json.load(open(b))
    worst = [0.0, None]; struct = []
    def walk(x, y, path):
        if isinstance(x, dict):
            if set(x) != set(y): struct.append(path); return
            for k in x: walk(x[k], y[k], f'{path}.{k}')
        elif isinstance(x, list):
            if len(x) != len(y): struct.append(path); return
            for k, (u, v) in enumerate(zip(x, y)): walk(u, v, f'{path}[{k}]')
        elif isinstance(x, float) and isinstance(y, float):
            d = abs(x - y) / max(abs(x), 1e-12)      # relative (absolute below 1e-12)
            if d > worst[0]: worst[:] = [d, path]
        elif x != y:
            struct.append(f'{path}: {x!r} vs {y!r}')
    walk(A, B, '')
    print('max rel diff', worst[0], 'at', worst[1]); print('structural/discrete differences:', len(struct)); [print(' ', s) for s in struct[:20]]

if __name__ == '__main__':
    if sys.argv[1] == 'points':
        points(int(sys.argv[2]) if len(sys.argv) > 2 else 5)
    elif sys.argv[1] == 'worlds':          # worlds LO HI OUT.json
        worlds(list(range(int(sys.argv[2]), int(sys.argv[3]))), sys.argv[4])
    elif sys.argv[1] == 'diff':
        diff(sys.argv[2], sys.argv[3])
