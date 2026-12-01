"""US-China two-actor race built on the AI Futures Model's core ODE.

Both actors integrate the AIFM's own RHS (progress_model.progress_rate.progress_rate_at_time)
with their own input series. The AIFM itself has no US/China structure; everything here
that is not that RHS (policies, leakage channels, China's inputs) is an added assumption.

State per actor: logE (log10 cumulative effective compute, raw coords) and RS (research stock;
software efficiency SW = r_software * log10(RS/RS_0)). Capability milestones are thresholds
on logE (from the reference run). AI R&D automation is a function of logE, so stealing
capability also steals research uplift (limited by the thief's own compute).

US policy levers
  pause:   trigger (year or milestone) + duration + kind
             'training' : no frontier training (logE frozen), research continues (RS grows)
             'full'     : logE and RS both frozen
           overhang=True : US compute keeps being built during the pause (inputs follow the
                           calendar); False: US inputs are time-shifted (as if frozen).
  pacing:  US internal logE capped at China logE + margin_ooms (training throttled);
           research continues; starts at a trigger.
  security level (SL2..SL5): costs a fraction of US inputs (after a ramp), and sets the
           leakage-channel strengths below.
  deploy:  'public' (frontier deployed after deploy_lag) / 'restricted' (longer lag, harder
           to distill) / 'none' (nothing beyond what was deployed at the trigger).

China leakage channels (all floors on China's state, with lags):
  algos:       SW_cn >= SW_US_internal(t - L_algo) - d_algo        (espionage + diffusion)
  distill:     logE_cn >= logE_US_deployed(t - L_dist) - d_dist    (API distillation)
  transcripts: logE_cn >= logE_US_internal(t - L_tx) - d_tx        (stolen internal traces)
  weights:     Poisson events (rate lam_w); on theft logE_cn := max(logE_cn, logE_US_internal(t))
"""
from __future__ import annotations
import sys, copy
import numpy as np
import os
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the aifm-public checkout this folder lives in
sys.path.insert(0, REPO)
import logging
logging.disable(logging.CRITICAL)
import warnings
warnings.filterwarnings('ignore')
from progress_model import Parameters, load_time_series_data, TimeSeriesData
from progress_model import config as mcfg_mod
from progress_model.progress_rate import progress_rate_at_time
from plan_a_covert_proj.sim import run_default
from plan_a_covert_proj.pipeline import mc

LN10 = np.log(10.0)

# ---------------------------------------------------------------- security levels
# Loosely after RAND "Securing AI Model Weights" SL levels. ALL NUMBERS ARE GUESSES.
SECURITY = {
    #       cost: fraction of US inputs lost   ramp: yrs to reach full effect
    #       lam_w: weights-theft events/yr (by a top-tier state actor, once it wants them)
    'SL2': dict(cost=0.00, ramp=0.0, lam_w=1.0,  L_algo=0.50, d_algo=0.0, tx=True,  L_tx=0.33, d_tx=0.5),
    'SL3': dict(cost=0.02, ramp=0.5, lam_w=0.6,  L_algo=0.60, d_algo=0.0, tx=True,  L_tx=0.50, d_tx=0.6),
    'SL4': dict(cost=0.08, ramp=1.0, lam_w=0.2,  L_algo=1.00, d_algo=0.3, tx=True,  L_tx=1.00, d_tx=0.8),
    'SL5': dict(cost=0.20, ramp=2.0, lam_w=0.03, L_algo=2.00, d_algo=0.8, tx=False, L_tx=9e9,  d_tx=9e9),
}
DEPLOY = {
    'public':     dict(lag=0.25, L_dist=0.25, d_dist=0.6),
    'restricted': dict(lag=0.75, L_dist=0.50, d_dist=1.2),   # KYC, no frontier API, anti-distill
    'none':       dict(lag=9e9,  L_dist=0.50, d_dist=1.2),
}


def load_reference(model_cfg='plan_a_covert_proj/config/model_uncertain_thomas.yaml', overrides=None,
                   time_range=(2017.0, 2045.0)):
    m = mc._load_config(f'{REPO}/{model_cfg}')
    med = mc._get_median_parameter_dict(m['parameters'])
    med.setdefault("horizon_extrapolation_type", mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    med.setdefault("taste_schedule_type", mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    if overrides:
        med.update(overrides)
    data = load_time_series_data(f'{REPO}/inputs/input_data.csv')
    ref = run_default(Parameters(**med), data, list(time_range))
    return ref, data


def scaled(data, comp=1.0, lab=1.0, t_grid=None, comp_growth=0.0, t0=2026.0):
    """Copy of `data` with compute x comp*10**(comp_growth*(t-t0)) and labor x lab."""
    t = data.time if t_grid is None else t_grid
    f = comp * 10 ** (comp_growth * np.clip(t - t0, 0, None))
    li = lambda arr: np.exp(np.interp(t, data.time, np.log(np.maximum(arr, 1e-300))))
    return TimeSeriesData(t, li(data.L_HUMAN) * lab, li(data.inference_H100e) * f,
                          li(data.experiment_H100e) * f, li(data.training_H100e) * f)


BASE_RD_SHARE = 0.62   # [AIFM] R&D / total_ai_company_H100e in inputs/input_data.csv, flat from 2026

def apply_rd_cap(data, start, share=None, mult=None, series='all', ramp=0.0):
    """Cut US R&D compute from `start` (step, or linear ramp over `ramp` yrs). Labor untouched.
    share: R&D capped at this share of total company compute  -> mult = share / BASE_RD_SHARE  (all series)
    mult:  explicit multiplier; series = 'all' or a tuple of series names it applies to."""
    if mult is None:
        mult = min(share / BASE_RD_SHARE, 1.0)
    names = ('inference_H100e', 'experiment_H100e', 'training_H100e')
    sel = names if series == 'all' else tuple(series)
    t = np.unique(np.concatenate([data.time, np.arange(start - 0.5, min(start + 20, data.time[-1]), 0.02),
                                  [start - 1e-6, start + 1e-6]]))
    li = lambda arr: np.exp(np.interp(t, data.time, np.log(np.maximum(arr, 1e-300))))
    on = np.clip((t - start) / ramp, 0, 1) if ramp > 0 else (t >= start).astype(float)
    out = {k: li(getattr(data, k)) * ((1 - on + on * mult) if k in sel else 1.0) for k in names}
    return TimeSeriesData(t, li(data.L_HUMAN), out['inference_H100e'], out['experiment_H100e'], out['training_H100e'])


class Hist:
    """Append-only history for lagged lookups. Backed by growable float arrays, so a lookup is one
    np.interp on views (O(log n)) instead of converting two Python lists every call (O(n)); same values."""
    def __init__(self, cap=1024):
        self._t = np.empty(cap); self._v = np.empty(cap); self.n = 0
    def add(self, t, v):
        if self.n == len(self._t):
            self._t = np.concatenate([self._t, np.empty(self.n)]); self._v = np.concatenate([self._v, np.empty(self.n)])
        self._t[self.n] = t; self._v[self.n] = v; self.n += 1
    @property
    def t(self):
        return self._t[:self.n]
    @property
    def v(self):
        return self._v[:self.n]
    def at(self, t):
        if self.n == 0 or t < self._t[0]:
            return -np.inf
        return float(np.interp(t, self._t[:self.n], self._v[:self.n]))


def simulate(ref, data, *, t0=2026.0, t_end=2034.0, dt=0.005, seed=0,
             # China
             cn_comp=0.15, cn_comp_growth=-0.07, cn_lab=0.5, cn_lag0=0.58,
             # US policy
             security='SL2', sec_start=2026.0, deploy='public',
             pause=None,     # dict(trigger=year|'AC'|..., dur=yrs, kind='training'|'full', overhang=True)
             pacing=None,    # dict(trigger=year|milestone, margin=OOMs, until=year|None)
             weights_theft=True, transcripts=True, distill=True, algos=True,
             forced_theft_times=(), theft_start=2027.5, jump_mode='cumulative', theft_at_pause=False, dist_cfg=None, rd_cap=None,
             record=False):
    rng = np.random.default_rng(seed)
    if dist_cfg is not None:
        deploy = 'custom'
        DEPLOY['custom'] = dict(dist_cfg)
    P = ref['prepared_params']; RS_0 = ref['RS_0']; r_sw = P.r_software; off = ref['rebase_offset']
    times, prog, RS = ref['times'], ref['progress'], ref['RS']
    ms_raw = {k: v['e'] - off for k, v in ref['milestones'].items()}   # raw-coordinate thresholds
    sec = SECURITY[security]; dep = DEPLOY[deploy]

    us_base = data if rd_cap is None else apply_rd_cap(data, **rd_cap)
    us_data_cache = {}
    def us_data(cost):
        key = round(cost, 3)
        if key not in us_data_cache:
            us_data_cache[key] = scaled(us_base, comp=1 - key, lab=1 - key)
        return us_data_cache[key]
    cn_data = scaled(data, comp=cn_comp, lab=cn_lab, comp_growth=cn_comp_growth, t0=t0)

    def ref_at(t):
        return float(np.interp(t, times, prog)), float(np.exp(np.interp(t, times, np.log(RS))))

    E_us, RS_us = ref_at(t0)
    E_cn, RS_cn = ref_at(t0 - cn_lag0)
    H_us_int, H_us_dep, H_us_sw = Hist(), Hist(), Hist()
    # seed history with the reference past so lagged lookups work at t0
    for tt in np.arange(t0 - 3, t0, 0.01):
        e, rs = ref_at(tt)
        H_us_int.add(tt, e); H_us_dep.add(tt, e); H_us_sw.add(tt, r_sw * np.log10(rs / RS_0))
    H_cn = Hist()
    for tt in np.arange(t0 - 3, t0, 0.01):
        H_cn.add(tt, ref_at(tt - cn_lag0)[0])

    def trig_time(trig, E):   # returns True once trigger condition met
        if isinstance(trig, (int, float)):
            return None
        return ms_raw[trig]

    t = t0; tau = t0          # tau = US input-series clock (time-warped during no-overhang pauses)
    pause_start = None; pace_start = None; deployed_cap = None
    theft_log = []
    J_cn = 0.0
    forced = sorted(forced_theft_times)
    out = {k: [] for k in ('t', 'E_us', 'E_cn', 'E_dep', 'RS_us', 'RS_cn', 'paused', 'pacing')}

    while t < t_end - 1e-9:
        # ---------- policy state
        def triggered(trig):
            if isinstance(trig, (int, float)):
                return t >= trig
            return E_us >= ms_raw[trig]
        paused = False
        if pause is not None:
            if pause_start is None and triggered(pause['trigger']):
                pause_start = t
                if theft_at_pause:
                    forced.append(t + 0.01); forced.sort()
            if pause_start is not None and t < pause_start + pause['dur']:
                paused = True
        pacing_on = False
        if pacing is not None:
            if pace_start is None and triggered(pacing['trigger']):
                pace_start = t
            if pace_start is not None and (pacing.get('dur') is None or t < pace_start + pacing['dur']):
                pacing_on = True
        # hardening cost ramps in from sec_start over sec['ramp'] yrs
        if t < sec_start:
            frac_in = 0.0
        else:
            frac_in = 1.0 if sec['ramp'] <= 0 else min(1.0, (t - sec_start) / sec['ramp'])
        # channel strengths interpolate from SL2 to target level as hardening ramps in
        base = SECURITY['SL2']
        mix = lambda k: base[k] + frac_in * (sec[k] - base[k])
        cost = frac_in * sec['cost']
        lam_w = np.exp(np.log(base['lam_w']) + frac_in * (np.log(sec['lam_w']) - np.log(base['lam_w'])))
        L_algo, d_algo = mix('L_algo'), mix('d_algo')
        tx_on = transcripts and (sec['tx'] or frac_in < 1.0)
        L_tx = base['L_tx'] if not sec['tx'] else mix('L_tx'); d_tx = base['d_tx'] if not sec['tx'] else mix('d_tx')
        if not sec['tx']:  # SL5: transcripts channel shuts once fully ramped; degrade before
            L_tx = base['L_tx'] + frac_in * 1.0; d_tx = base['d_tx'] + frac_in * 0.5

        # ---------- US step
        step = min(dt, t_end - t)
        d_logE, dRS = progress_rate_at_time(tau, [E_us, RS_us], us_data(cost), P, RS_0=RS_0)
        if paused and pause['kind'] in ('training', 'full'):
            d_logE = 0.0
        if paused and pause['kind'] == 'full':
            dRS = 0.0
        E_us_new = E_us + np.log10(1.0 + d_logE * LN10 * step)
        RS_us_new = max(RS_us + dRS * step, 1e-30)
        if pacing_on:
            E_us_new = min(E_us_new, max(E_us, E_cn + pacing['margin']))
        # input clock
        if paused and not pause.get('overhang', True):
            pass  # inputs frozen in time
        else:
            tau += step

        # ---------- China step
        d_logE_c, dRS_c = progress_rate_at_time(t, [E_cn, RS_cn], cn_data, P, RS_0=RS_0)
        if jump_mode == 'offset':
            d_logE_c = d_logE_c * 10 ** J_cn   # growth as if the jumped-over stock were never paid for
        E_cn_new = E_cn + np.log10(1.0 + d_logE_c * LN10 * step)
        E_cn_pre = E_cn_new
        RS_cn_new = max(RS_cn + dRS_c * step, 1e-30)

        tn = t + step
        # US deployed capability
        if deploy == 'none':
            if deployed_cap is None:
                deployed_cap = H_us_int.at(tn - DEPLOY['public']['lag'])
            E_dep = deployed_cap
        else:
            E_dep = H_us_int.at(tn - dep['lag'])

        # ---------- leakage floors onto China
        if algos:
            sw_floor = H_us_sw.at(tn - L_algo) - d_algo
            RS_cn_new = max(RS_cn_new, RS_0 * 10 ** (sw_floor / r_sw))
        if distill:
            E_cn_new = max(E_cn_new, H_us_dep.at(tn - dep['L_dist']) - dep['d_dist'])
        if tx_on:
            E_cn_new = max(E_cn_new, H_us_int.at(tn - L_tx) - d_tx)
        theft = False
        if weights_theft and t >= theft_start and rng.random() < lam_w * step:
            theft = True
        while forced and forced[0] <= tn:
            forced.pop(0); theft = True
        if theft and E_us_new > E_cn_new:
            theft_log.append((tn, E_us_new - E_cn_new))
            E_cn_new = E_us_new

        J_cn += max(E_cn_new - E_cn_pre, 0.0)
        E_us, RS_us, E_cn, RS_cn, t = E_us_new, RS_us_new, E_cn_new, RS_cn_new, tn
        H_us_int.add(t, E_us); H_us_dep.add(t, E_dep); H_us_sw.add(t, r_sw * np.log10(RS_us / RS_0))
        H_cn.add(t, E_cn)
        for k, v in (('t', t), ('E_us', E_us), ('E_cn', E_cn), ('E_dep', E_dep), ('RS_us', RS_us),
                     ('RS_cn', RS_cn), ('paused', paused), ('pacing', pacing_on)):
            out[k].append(v)
        # stop once both are well past ASI
        if E_cn > ms_raw.get('ASI', 1e9) + 0.5 and E_us > ms_raw.get('ASI', 1e9) + 0.5:
            break

    o = {k: np.asarray(v) for k, v in out.items()}
    o['thefts'] = theft_log
    o['hist_paused'] = np.concatenate([np.zeros(len(H_us_int.t) - len(out['paused']), bool), np.asarray(out['paused'], bool)])
    o['pause_start'] = pause_start; o['pace_start'] = pace_start
    o['hist_t'] = np.asarray(H_us_int.t); o['hist_us'] = np.asarray(H_us_int.v); o['hist_cn'] = np.asarray(H_cn.v)
    o['ms_raw'] = ms_raw
    o['milestones'] = {}
    for name in ('AC', 'SAR-level-experiment-selection-skill', 'TED-AI', 'ASI'):
        lv = ms_raw[name]
        tu = _cross(o['t'], o['E_us'], lv); tc = _cross(o['t'], o['E_cn'], lv)
        o['milestones'][name] = (tu, tc)
    return o


def _cross(t, e, level):
    idx = np.nonzero(e >= level)[0]
    return float(t[idx[0]]) if idx.size else None


def lead_series(o):
    """US lead in years (+) or China lead (-): how long ago the leader had the laggard's
    current capability (internal, running-max paths)."""
    t = o['hist_t']; Eu = np.maximum.accumulate(o['hist_us']); Ec = np.maximum.accumulate(o['hist_cn'])
    lead = np.zeros(len(t))
    for i in range(len(t)):
        if Eu[i] >= Ec[i]:
            j = np.searchsorted(Eu[:i + 1], Ec[i]); lead[i] = t[i] - t[j]
        else:
            j = np.searchsorted(Ec[:i + 1], Eu[i]); lead[i] = -(t[i] - t[j])
    n = len(o['t']); return lead[-n:]


def _old_lead_series(o):
    """US lead in years: how long ago the US (internal) had China's current capability.
    Uses the US's realized internal path (running max)."""
    t, Eu, Ec = o['t'], np.maximum.accumulate(o['E_us']), o['E_cn']
    lead = np.full(len(t), np.nan)
    for i in range(len(t)):
        j = np.searchsorted(Eu[:i + 1], Ec[i])  # first index where US >= China now
        if j <= i:
            lead[i] = t[i] - t[j]
        else:
            lead[i] = -0.0  # China ahead (or tied); handled separately
    return lead


SHORT = {'AC': 'AC', 'SAR-level-experiment-selection-skill': 'SAR', 'TED-AI': 'TED-AI', 'ASI': 'ASI'}
