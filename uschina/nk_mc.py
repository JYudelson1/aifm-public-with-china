"""n x k under takeoff uncertainty: parameter draws from the AIFM's own Monte Carlo distribution
(plan_a_covert_proj/config/model_uncertain_thomas.yaml -> config/sampling_config_daniel.yaml, with its
correlation matrix), exactly as plan_a_covert_proj/pipeline/mc.py samples them."""
import json, sys, numpy as np, multiprocessing as mp
from race import *
import nk
from plan_a_covert_proj.pipeline import mc as pmc

CFG = f'{REPO}/plan_a_covert_proj/config/model_uncertain_thomas.yaml'
CELLS = [(t, n, k, reg, jump) for t in ['now (2027.0)', 'at AC'] for (n, k) in [(6, 6), (6, 12), (12, 6), (12, 12), (12, 24)]
         for reg, jump in [('own engine only', 'cumulative'), ('rope (perfect distill, lag n)', 'cumulative'), ('rope + algos (lag n)', 'offset')]]

def load_dists():
    m = pmc._load_config(CFG)
    pd_, ts = m.get('parameters', {}) or {}, m.get('time_series_parameters', {}) or {}
    dists = {**pd_, **ts}
    c = m.get('correlation_matrix')
    if c and c.get('parameters') and c.get('correlation_matrix') is not None:   # mirrors mc.build_dataset._calibrate
        lat = pmc._calibrate_gaussian_copula_latent_corr(
            dists, c['parameters'], np.array(c['correlation_matrix'], float), np.random.default_rng(7),
            interpretation=str(c.get('correlation_type', c.get('interpretation', 'spearman'))),
            calibration_samples=int(c.get('calibration_samples', 20000)))
        c['latent_correlation_matrix'] = lat.tolist()
    return dists, c

_D = {}
def _winit(dists, corr):
    _D['dists'], _D['corr'] = dists, corr

def draw(i):
    dists, corr = _D['dists'], _D['corr']
    rng = np.random.default_rng(np.random.SeedSequence(1000 + i))
    sm = pmc._sample_parameter_dict(dists, rng, corr)
    mp_ = {k: v for k, v in sm.items() if k in set(dists)}
    mp_.setdefault('horizon_extrapolation_type', mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    try:
        ref, data = nk.ref_from_params(mp_)
    except Exception as e:
        return dict(i=i, err=repr(e)[:200])
    if ref['ac_time'] is None or ref['ted_ai_e'] is None or ref['ac_time'] < 2027.2 or ref['ac_time'] > 2042:
        return dict(i=i, err=f"ac={ref['ac_time']}")
    nk._G['ref'], nk._G['data'] = ref, data
    out = dict(i=i, ac=ref['ac_time'], ted=ref['ted_ai_time'], cells=[])
    for c in CELLS:
        try:
            r = nk.run_cell((c[0], c[1], c[2], c[3], c[4], True, 'training'))
            out['cells'].append(r)
        except Exception as e:
            out['cells'].append(dict(cell=c, err=repr(e)[:200]))
    return out

if __name__ == '__main__':
    N = int(sys.argv[1])
    dists, corr = load_dists()
    with mp.Pool(4, initializer=_winit, initargs=(dists, corr)) as pool:
        recs = pool.map(draw, range(N), chunksize=1)
    json.dump(recs, open('nk_mc.json', 'w'))
    ok = [r for r in recs if 'err' not in r]
    print('ok draws', len(ok), 'of', N, '| errs:', [r['err'] for r in recs if 'err' in r][:5])
    print('AC dates pct 10/50/90:', np.percentile([r['ac'] for r in ok], [10, 50, 90]).round(2),
          'AC->TED yrs:', np.percentile([r['ted'] - r['ac'] for r in ok], [10, 50, 90]).round(2))
