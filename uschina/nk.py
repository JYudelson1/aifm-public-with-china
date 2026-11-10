"""n-month lead, k-month pause experiment.

At pause date t_p, China is placed exactly n months behind on the US reference path
(China state = US reference state at t_p - n). The US then pauses for k months.
We compare against the same start with no pause.

Lead metrics (see ASSUMPTIONS.md):
  active_months : how long ago, in US *active* (unpaused) time, the US had China's current capability
  gap_oom       : US - China capability, OOMs of effective compute (the AIFM's capability scale)
  gap_py26      : gap_oom / anchor_progress_rate = "2026-equivalent progress-years" (AIFM's own unit)
"""
import os, sys, json, itertools, numpy as np, multiprocessing as mp
from race import *

# ----- China-progress regimes. Only the leak channels differ; China's own engine is always on.
def regimes(n_yr):
    return {
        # no leaks: lead comes purely from China's own (smaller) engine
        'own engine only': dict(weights_theft=False, transcripts=False, distill=False, algos=False),
        # pure water-skier: China gets exactly what the US had n months ago (perfect distillation, rope = n)
        'rope (perfect distill, lag n)': dict(weights_theft=False, transcripts=False, algos=False,
                                              dist_cfg=dict(lag=0.0, L_dist=n_yr, d_dist=0.0)),
        # lossy rope: shorter lag, but the student lands 0.5 OOM below the teacher
        'lossy rope (lag n/2, -0.5 OOM)': dict(weights_theft=False, transcripts=False, algos=False,
                                               dist_cfg=dict(lag=0.0, L_dist=n_yr / 2, d_dist=0.5)),
        # rope + algorithmic secrets leaking with the same lag (China also trains better on its own)
        'rope + algos (lag n)': dict(weights_theft=False, transcripts=False,
                                     dist_cfg=dict(lag=0.0, L_dist=n_yr, d_dist=0.0), algo_override=(n_yr, 0.0)),
    }

N_MONTHS = [3, 6, 12, 24]
K_MONTHS = [3, 6, 12, 24]

_G = {}
def _init(overrides=None, seed_params=None):
    if seed_params is not None:
        _G['ref'], _G['data'] = ref_from_params(seed_params)
    else:
        _G['ref'], _G['data'] = load_reference(overrides=overrides, time_range=(2017.0, 2045.0))


def ref_from_params(mp_):
    data = load_time_series_data(f'{REPO}/inputs/input_data.csv')
    return run_default(Parameters(**mp_), data, [2017.0, 2045.0]), data


def metrics(o, ref, t_p, k_yr):
    """Lead metrics at pause end, 12 months after resume, the minimum, and at US TED-AI."""
    t = o['hist_t']; Eu = o['hist_us']; Ec = o['hist_cn']; paused = o['hist_paused']
    dt = np.diff(t, prepend=t[0])
    act = np.cumsum(np.where(paused, 0.0, dt))            # US active clock
    Eu_max = np.maximum.accumulate(Eu)
    rate = ref['anchor_progress_rate']
    def at(tt):
        i = min(np.searchsorted(t, tt), len(t) - 1)
        gap = Eu[i] - Ec[i]
        if Ec[i] <= Eu_max[i]:
            j = np.searchsorted(Eu_max[:i + 1], Ec[i]); am = (act[i] - act[j]) * 12
        else:
            am = -np.nan
        return dict(gap_oom=float(gap), gap_py26=float(gap / rate), active_months=float(am))
    m = {'end': at(t_p + k_yr), 'plus12': at(t_p + k_yr + 1.0), 'start': at(t_p + 1e-6)}
    w = (t >= t_p) & (t <= t_p + k_yr + 1.5)
    m['min_gap_oom'] = float((Eu - Ec)[w].min())
    m['china_ahead'] = bool(((Eu - Ec)[w] < -1e-6).any())
    tu, tc = o['milestones']['TED-AI']
    m['ted_us'], m['ted_cn'] = tu, tc
    if tu is not None:
        i = np.searchsorted(t, tu); m['ted_gap_oom'] = float(Eu[i] - Ec[i]); m['ted_gap_py26'] = float((Eu[i] - Ec[i]) / rate)
    return m


def run_cell(args):
    timing, n, k, regime, jump, overhang, kind = args
    ref, data = _G['ref'], _G['data']
    t_p = 2027.0 if timing == 'now (2027.0)' else ref['ac_time']
    n_yr, k_yr = n / 12, k / 12
    kw = dict(regimes(n_yr)[regime])
    algo_override = kw.pop('algo_override', None)
    if algo_override is not None:  # temporarily set SL2 algo lag to the rope
        SECURITY['SL2']['L_algo'], SECURITY['SL2']['d_algo'] = algo_override
    t_end = min(max(t_p + k_yr + 3.0, (ref['ted_ai_time'] or t_p) + k_yr + 2.0), 2045.0)
    common = dict(t0=t_p, t_end=t_end, dt=0.01, cn_lag0=n_yr, jump_mode=jump, **kw)
    pz = dict(trigger=t_p, dur=k_yr, kind=kind, overhang=overhang)
    o_p = simulate(ref, data, pause=pz, **common)
    o_c = simulate(ref, data, **common)
    if algo_override is not None:
        SECURITY['SL2']['L_algo'], SECURITY['SL2']['d_algo'] = 0.5, 0.0
    return dict(timing=timing, n=n, k=k, regime=regime, jump=jump, overhang=overhang, kind=kind,
                pause=metrics(o_p, ref, t_p, k_yr), nopause=metrics(o_c, ref, t_p, k_yr),
                t_p=t_p, us_rate_at_tp=float(np.interp(t_p + 1e-3, o_c['t'], np.gradient(o_c['E_us'], o_c['t']))),
                anchor=ref['anchor_progress_rate'])


def grid():
    for timing in ['now (2027.0)', 'at AC']:
        for n, k in itertools.product(N_MONTHS, K_MONTHS):
            for regime in regimes(1.0):
                for jump in ['cumulative', 'offset']:
                    if regime == 'own engine only' and jump == 'offset':
                        continue  # no jumps without leaks: identical
                    yield (timing, n, k, regime, jump, True, 'training')
            # pause-type variants on the main regime only
            for overhang, kind in [(False, 'training'), (True, 'full')]:
                yield (timing, n, k, 'rope (perfect distill, lag n)', 'cumulative', overhang, kind)
                yield (timing, n, k, 'own engine only', 'cumulative', overhang, kind)


if __name__ == '__main__':
    tasks = list(grid())
    print(len(tasks), 'cells')
    with mp.Pool(4, initializer=_init) as pool:
        recs = pool.map(run_cell, tasks, chunksize=4)
    json.dump(recs, open('nk_central.json', 'w'))
    print('done')
