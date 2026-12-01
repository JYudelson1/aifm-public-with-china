"""Backtest AIFM takeoff draws against the Epoch Capabilities Index (ECI) frontier, and derive importance weights.

For each AIFM parameter draw (seed 1000+i, the same draws as mc3), compute the model's capability_ecis path and
compare it with the observed public frontier (running max of ECI by release date, inputs/epoch/epoch_capabilities_index.csv,
plus any later points passed in EXTRA). Likelihood: independent Gaussian errors at quarterly checkpoints, sigma = SIGMA
ECI points (release timing, eval noise). Weights w_i ∝ exp(-SSE_i / (2 sigma^2)), normalized over accepted mc3 worlds.
"""
import csv, json, os, sys, numpy as np, multiprocessing as mp
import nk_mc
from progress_model import Parameters, load_time_series_data
from progress_model._impl import ProgressModel
from race import REPO

SIGMA = float(os.environ.get('SIGMA', 2.0))
EXTRA = json.loads(os.environ.get('EXTRA', '[]'))      # e.g. [[2026.85, 165.0]]
CHECK = [2024.5, 2024.75, 2025.0, 2025.25, 2025.5, 2025.75, 2026.0, 2026.25, 2026.5]

def frontier():
    rows = [r for r in csv.DictReader(open(f'{REPO}/inputs/epoch/epoch_capabilities_index.csv')) if r['ECI Score'] and r['Release date']]
    pts = sorted((int(r['Release date'][:4]) + (int(r['Release date'][5:7]) - 1) / 12 + (int(r['Release date'][8:10]) - 1) / 365, float(r['ECI Score'])) for r in rows)
    t = np.array([p[0] for p in pts]); v = np.maximum.accumulate([p[1] for p in pts])
    obs = [(c, float(v[np.searchsorted(t, c, side='right') - 1])) for c in CHECK]
    return obs + [tuple(x) for x in EXTRA]

_SH = {}
def _winit(d, c): _SH['d'], _SH['c'] = d, c
def eci_path(i):
    sm = nk_mc.pmc._sample_parameter_dict(_SH['d'], np.random.default_rng(np.random.SeedSequence(1000 + i)), _SH['c'])
    mp_ = {k: v for k, v in sm.items() if k in set(_SH['d'])}
    mp_.setdefault('horizon_extrapolation_type', nk_mc.mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', nk_mc.mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    try:
        m = ProgressModel(Parameters(**mp_), load_time_series_data(f'{REPO}/inputs/input_data.csv'))
        m.compute_progress_trajectory([2017.0, 2045.0], rebase_output=True)
    except Exception as e:
        return i, None, None
    t = np.asarray(m.results['times']); e = np.asarray(m.results['capability_ecis'])
    ac = (m.results.get('milestones', {}) or {}).get('AC', {}).get('time')
    return i, [float(np.interp(x, t, e)) for x in [o[0] for o in frontier()]], ac

if __name__ == '__main__':
    S = [s for s in json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'mc3.json'))['samples'] if 'err' not in s]
    obs = frontier()
    d, c = nk_mc.load_dists()
    with mp.Pool(4, initializer=_winit, initargs=(d, c)) as pool:
        R = pool.map(eci_path, [s['i'] for s in S])
    y = np.array([o[1] for o in obs])
    sse = {i: float(np.sum((np.array(p) - y) ** 2)) for i, p, _ in R if p is not None}
    ll = np.array([-sse[i] / (2 * SIGMA ** 2) for i in sorted(sse)]); w = np.exp(ll - ll.max()); w /= w.sum()
    W = dict(zip(sorted(sse), w.tolist()))
    ess = 1 / np.sum(w ** 2)
    json.dump(dict(sigma=SIGMA, obs=obs, weights=W, pred={i: p for i, p, _ in R}, ac={i: a for i, _, a in R}), open('eci_weights.json', 'w'))
    P = np.array([p for i, p, _ in R if p is not None])
    print(f'{len(W)} draws; sigma = {SIGMA} ECI pts; effective sample size = {ess:.1f} of {len(W)}')
    print('checkpoint  observed  model median [min, max] across draws')
    for k, (t_, o) in enumerate(obs):
        print(f'  {t_:.2f}   {o:6.1f}   {np.median(P[:, k]):6.1f} [{P[:, k].min():.1f}, {P[:, k].max():.1f}]')
    acs = np.array([a if a else np.nan for i, _, a in sorted(R, key=lambda r: r[0]) if i in W]); ws = np.array([W[i] for i in sorted(W)])
    print(f'max weight {w.max():.3f}, min {w.min():.4f}; weighted median AC {np.nanmedian(acs):.1f} (unweighted) vs weighted mean AC {np.nansum(acs * ws) / np.nansum(ws[~np.isnan(acs)]):.1f}')
