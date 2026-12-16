"""v4 simulator: mainline-world levers.

Same AIFM core and channels as china_inputs.simulate2 (gap-share distillation, Plan-A algorithm siphon,
stolen weights), plus:

  deploy_cap      : nothing above this US milestone is ever publicly deployed (API-distillation teacher capped)
  harden          : security hardening as a SCHEDULE, h(t) = clip((t - start)/ramp, 0, 1):
                      f(t)      = f0 - h * (f0 - max(f_floor, f0*(1-e)))   fractional algo leak with an un-closable floor
                      lag(t)    = algo_lag + h * lag_add                    stolen algorithms take longer to use
                      S(t)     *= (1 - h*(1-q)) * (1 - 0.25*log10(1/(1 - h*c)))   counter-distillation: quality q, volume c
                      US inputs *= (1 - h*cost)                             security costs US productivity
                    harden['start'] may also be 'pause': h stays 0 until pause number harden.get('pause_idx', 0)
                    starts, then ramps at the same base rate 1/ramp (security investment starts with the pause).
                    harden['pause_boost'] = (pre_AC, post_AC): while the US is paused, the ramp runs that many times
                    faster (labs redirect staff and compute to security); back to 1/ramp after the pause. Under an
                    R&D cap (from its start, for good) the speed-up is 1 + (M - 1) x share of R&D compute removed
                    (harden['rdcap_boost']=False turns that off).
                    harden['ai_alpha'], harden['ai_cap']: 'ramp' is then the HUMAN-ONLY time to full, and the rate is
                    multiplied by min(ai_cap, uplift^ai_alpha), uplift = the AIFM's AI software-R&D speedup at the US's
                    current capability (so it freezes while the US is paused). pause_boost may be a scalar.
                    harden['t_min'] = (pre_AC, post_AC): the fastest this package can plausibly go from none to full
                    (yr). By default only REPORTED (o['harden']['feasible'] is False if the ramp ever ran faster); with
                    harden['cap_rate']=True the ramp is slowed to that speed instead.
                    harden['theft_e'] overrides theft_e (weights protection at full hardening); harden['theft_e_scale']
                    multiplies it, so packages can differ.
  pauses          : list of pauses. Each: trigger (year | milestone), kind (training|full), overhang,
                    and EITHER dur (fixed) OR until_lead=M months with max_dur (lead-conditional: stay paused
                    while the US lead over China's held capability exceeds M months of US active time).
"""
from __future__ import annotations
import numpy as np
import os
from race import scaled, apply_rd_cap, Hist, SHORT, LN10, progress_rate_at_time
from fast_rate import fast_rate
# Fast scalar RHS (fast_rate.py; same formulas, checked by fast_rate_check.py). USCHINA_SLOW_RHS=1 uses the
# original progress_rate_at_time everywhere, for comparisons.
_SLOW = os.environ.get('USCHINA_SLOW_RHS', '') not in ('', '0')
def _rhs(t, logE, RS, data, P, RS_0, boost=1.0, stolen=0.0):
    if _SLOW:
        return progress_rate_at_time(t, [logE, RS], data, P, RS_0=RS_0, boost=boost, stolen_rs_growth_rate=stolen)
    return fast_rate(data, P, RS_0)(t, logE, RS, boost, stolen)
from progress_model import config as _cfg
_LOG10_FPH = float(np.log10(_cfg.FLOP_PER_H100E_YEAR))


def _dlogE(t, logE, RS, data, r_sw, RS_0):
    """d(logE)/dt exactly as in progress_model.progress_rate.progress_rate_at_time (cumulative formula + cap),
    without the research-effort machinery that this quantity doesn't depend on."""
    tc = float(np.interp(t, data.time, data.log10_training_H100e)) + _LOG10_FPH
    ec = tc + r_sw * np.log10(max(RS, 1e-30) / RS_0)
    d = 10.0 ** (ec - logE) / LN10
    return min(d, _cfg.MAX_NORMALIZED_PROGRESS_RATE)
from china_inputs import lead_months, _cross   # noqa: F401  (re-exported)


def simulate3(ref, data, *, t0=2026.0, t_end=2045.0, dt=0.01,
              cn_comp=0.15, cn_comp_growth=-0.07, cn_lab=0.5, cn_lag0=0.58,
              algo_frac=0.0, algo_boost=True, algo_lag=0.0,
              S0=0.5, cap_gap_G=np.inf, counter_c=0.0, deploy_lag=0.25, access_lag=0.0, deploy_cap=None,
              distill_from_stolen=True, thefts=(), helper=True,
              harden=None, pauses=(), rd_cap=None,
              stop_after_asi=1.0,     # stop once BOTH sides exceed ASI + this many OOM
              cn_surge=0.0,           # extra China compute growth (OOM/yr) accrued while the US is paused (China reacts)
              cn_erosion=0.0, cn_erosion_start=2028.0,   # extra China compute-share growth (OOM/yr) from a date (export controls erode)
              theft_rate=0.0, theft_start=2027.0, theft_ac_mult=1.0, theft_e=0.0, theft_seed=0,
                                      # weights theft: Poisson events at rate theft_rate/yr from theft_start, x theft_ac_mult once
                                      # the US has reached AC, x (1 - h*theft_e) as hardening ramps in. Common random numbers:
                                      # one uniform per step from theft_seed, so policies in the same world share their luck.
              stop_at=None,           # e.g. 'TED-AI': stop once BOTH the US and China's held capability have crossed it
              theft_base=True,        # stolen weights become the base China keeps training from (own line ratchets up to them)
              distill_mode=None, distill_oom=None, teacher=None, pause=None,   # accepted for compatibility, ignored
              **_ignored):
    P = ref['prepared_params']; RS_0 = ref['RS_0']
    times, prog, RSr = ref['times'], ref['progress'], ref['RS']
    ms_raw = {k: v['e'] - ref['rebase_offset'] for k, v in ref['milestones'].items()}
    ref_at = lambda t: (float(np.interp(t, times, prog)), float(np.exp(np.interp(t, times, np.log(RSr)))))
    cap_E = ms_raw.get(deploy_cap, np.inf) if deploy_cap else np.inf
    if pause is not None and not pauses:
        pauses = (pause,)
    pauses = [dict(p) for p in pauses]
    for p in pauses:
        p.update(start=None, end=None)

    us_base = data if rd_cap is None else apply_rd_cap(data, **rd_cap)
    _cache = {}
    def us_data(cost):
        k = round(cost, 3)
        if k not in _cache:
            _cache[k] = scaled(us_base, comp=1 - k, lab=1 - k) if k > 0 else us_base
        return _cache[k]
    _cn_cache = {}
    def cn_data_for(b):
        k = round(b, 2)
        if k not in _cn_cache:
            base = scaled(data, comp=cn_comp * 10 ** k, lab=cn_lab, comp_growth=cn_comp_growth, t0=t0)
            if cn_erosion:
                tt = base.time
                fac = 10 ** (cn_erosion * np.clip(tt - cn_erosion_start, 0, None))
                from progress_model import TimeSeriesData
                base = TimeSeriesData(tt, base.L_HUMAN, base.inference_H100e * fac, base.experiment_H100e * fac, base.training_H100e * fac)
            _cn_cache[k] = base
        return _cn_cache[k]
    cn_boost = 0.0

    hz = harden or {}
    def h_of(t):
        if not hz:
            return 0.0
        if h_stateful:
            return hs['h']
        r = hz.get('ramp', 0.0)
        return float(np.clip((t - hz['start']) / r, 0.0, 1.0)) if r > 0 else float(t >= hz['start'])
    # stateful ramp (pause-triggered, or speed-limited by t_min); the plain date ramp keeps its closed form above
    h_stateful = bool(hz) and (hz.get('start') == 'pause' or hz.get('cap_rate', False) or bool(hz.get('ai_alpha'))
                               or (bool(hz.get('pause_boost')) and (len(pauses) > 0 or rd_cap is not None)))
    _rd_removed = 0.0
    if rd_cap is not None:
        from race import BASE_RD_SHARE
        _rd_removed = 1.0 - (rd_cap['mult'] if rd_cap.get('mult') is not None else min(rd_cap['share'] / BASE_RD_SHARE, 1.0))
    if hz and hz.get('ai_alpha'):
        # AIFM's AI software-R&D uplift (ai_sw_progress_mult_ref_present_day), a pure function of capability
        _upl_e = ref.get('uplift_map_e') if ref.get('uplift_map_e') is not None else ref['effective_compute']
        _upl_u = ref.get('uplift_map_u') if ref.get('uplift_map_u') is not None else ref['uplift']
        _upl_e, _upl_u = np.asarray(_upl_e, float), np.asarray(_upl_u, float)
    hs = dict(h=0.0, t_on=None, h_end_pause=None, full_at=None, feasible=True, min_t_min=None)
    if hz and 'theft_e' in hz:
        theft_e = hz['theft_e']
    if hz and 'theft_e_scale' in hz:
        theft_e = theft_e * hz['theft_e_scale']   # e.g. partial security protects weights less than strong
    f_hard = max(hz.get('f_floor', 0.0), algo_frac * (1 - hz.get('e', 0.0))) if hz else algo_frac
    f_hard = min(f_hard, algo_frac)

    E_us, RS_us = ref_at(t0)
    E_cn, RS_cn = ref_at(t0 - cn_lag0)
    RS_us0 = RS_us
    H_us, H_re, H_rs = Hist(), Hist(), Hist()
    act_hist = []
    for tt in np.arange(t0 - 3, t0, 0.01):
        e, rs = ref_at(tt); H_us.add(tt, e); H_rs.add(tt, rs); H_re.add(tt, float(np.interp(tt, times, ref['RE'])))
        act_hist.append(tt)
    act = act_hist[-1]
    E_stolen = -np.inf; pending = list(thefts); theft_log = []
    E_floor = -np.inf; _cut_done = False   # harden['keep']: what China keeps when a cut-off (e = 1, q = 0, ramp = 0) starts
    _trng = np.random.default_rng(theft_seed) if theft_rate > 0 else None
    _stop_E = ms_raw.get(stop_at, None) if stop_at else None
    t = t0; tau = t0
    keys = ('t', 'E_us', 'E_cn', 'E_held', 'RS_us', 'RS_cn', 'paused', 'f', 'S', 'h')
    out = {k: [] for k in keys}

    def S_now(t, gap):
        h = h_of(t)
        q = 1 - h * (1 - hz.get('q', 1.0)) if hz else 1.0
        c = h * hz.get('c', 0.0) if hz else 0.0
        c_tot = 1 - (1 - c) * (1 - counter_c)
        data_fac = max(0.0, 1 - 0.25 * np.log10(1 / max(1e-9, 1 - c_tot)))
        return S0 * q * data_fac / (1 + gap / cap_gap_G)

    def held(E_own, t, E_t):
        gap = max(0.0, E_t - E_own) if np.isfinite(E_t) else 0.0
        S = S_now(t, gap) if gap > 0 else 0.0
        return max(E_own + S * gap, E_stolen, E_floor), S

    def us_trig(trig):
        return t >= trig if isinstance(trig, (int, float)) else E_us >= ms_raw.get(trig, np.inf)

    def teacher_at(tt):
        return min(H_us.at(tt - deploy_lag - access_lag), cap_E)

    E_held_now = held(E_cn, t, teacher_at(t))[0]
    k_step = 0
    while t < t_end - 1e-9:
        step = min(dt, t_end - t)
        h = h_of(t)
        # ---- pauses
        paused = False; kind_full = False; frozen_inputs = False; ofrac = 1.0
        for p in pauses:
            if p['start'] is None and p['end'] is None and us_trig(p['trigger']):
                p['start'] = t
            if p['start'] is not None and p['end'] is None:
                el = t - p['start']
                if 'until_lead' in p:
                    if el >= p.get('max_dur', 99):
                        p['end'] = t
                    elif k_step % 5 == 0:
                        Eh = np.asarray(H_us.v); j = int(np.searchsorted(Eh, E_held_now))
                        lead = (act - act_hist[j]) * 12 if j < len(Eh) else -1.0
                        if lead <= p['until_lead']:
                            p['end'] = t
                elif el >= p['dur']:
                    p['end'] = t
                if p['end'] is None:
                    paused = True
                    kind_full |= p.get('kind', 'training') == 'full'
                    frozen_inputs |= not p.get('overhang', True)
                    ofrac = min(ofrac, float(p.get('overhang_frac', 1.0 if p.get('overhang', True) else 0.0)))
        # ---- security ramp
        if hz:
            tmin = hz.get('t_min')
            post_ac = E_us >= ms_raw.get('AC', np.inf)
            tm = (tmin[1] if post_ac else tmin[0]) if tmin else None
            in_pause = paused
            if hz.get('start') == 'pause':
                pp = pauses[hz.get('pause_idx', 0)] if len(pauses) > hz.get('pause_idx', 0) else None
                on = pp is not None and pp['start'] is not None
                if pp is not None and pp['end'] is not None and hs['h_end_pause'] is None:
                    hs['h_end_pause'] = hs['h']
            else:
                on = t >= hz['start']
            if on and hs['t_on'] is None:
                hs['t_on'] = t
            if h_stateful:
                h = hs['h']
                if on and hs['h'] < 1.0:
                    r = hz.get('ramp', 0.0)
                    rate = 1.0 / r if r > 0 else np.inf
                    if hz.get('ai_alpha'):    # AI labor speeds security work: x min(cap, uplift(E_us)^alpha)
                        upl = float(np.interp(E_us + ref['rebase_offset'], _upl_e, _upl_u))
                        hs['boost'] = min(hz.get('ai_cap', np.inf), max(upl, 1.0) ** hz['ai_alpha'])
                        rate *= hs['boost']
                    pb = hz.get('pause_boost')
                    if pb:
                        m_full = pb if np.isscalar(pb) else (pb[1] if post_ac else pb[0])
                        m = m_full if in_pause else 1.0
                        if rd_cap is not None and t >= rd_cap['start'] and hz.get('rdcap_boost', True):
                            # an R&D cap frees part of the effort too: 1 + (M - 1) x share of R&D compute removed
                            m = max(m, 1.0 + (m_full - 1.0) * _rd_removed)
                        rate *= m
                    if tm is not None:
                        if rate > 1.0 / tm + 1e-9:
                            if hz.get('cap_rate', False):
                                rate = 1.0 / tm
                            else:
                                hs['feasible'] = False
                    hs['h'] = min(1.0, hs['h'] + step * rate)
            elif on and tm is not None and h < 1.0 and hz.get('ramp', 0.0) < tm - 1e-9:
                hs['feasible'] = False
            if hs['full_at'] is None and (hs['h'] if h_stateful else h) >= 1.0 - 1e-9:
                hs['full_at'] = t
        # ---- US
        cost = h * hz.get('cost', 0.0) if hz else 0.0
        d_logE, dRS = _rhs(tau, E_us, RS_us, us_data(cost), P, RS_0)
        if paused:
            d_logE = 0.0
            if kind_full:
                dRS = 0.0
        if paused:
            tau += step * (0.0 if frozen_inputs else ofrac)   # partial overhang: buildout continues at this fraction
            cn_boost += cn_surge * step
        else:
            tau += step
        cn_data = cn_data_for(cn_boost)
        E_us_n = E_us + np.log10(1.0 + d_logE * LN10 * step)
        RS_us_n = max(RS_us + dRS * step, 1e-30)
        re_us = dRS
        # ---- weights theft
        still = []
        for trig in pending:
            if us_trig(trig):
                E_stolen = max(E_stolen, E_us); theft_log.append((t, E_us))
            else:
                still.append(trig)
        pending = still
        if _trng is not None:
            u = _trng.random()
            if t >= theft_start:
                lam = theft_rate * (theft_ac_mult if E_us >= ms_raw.get('AC', np.inf) else 1.0) * (1.0 - h * theft_e)
                if u < lam * step and E_us > E_stolen:
                    E_stolen = E_us; theft_log.append((t, E_us))
        # ---- China
        if theft_base and E_stolen > E_cn:
            E_cn = E_stolen     # China continues training from the stolen weights; further own growth adds its compute to that stock
        f_t = algo_frac - h * (algo_frac - f_hard)
        lag_t = algo_lag + h * hz.get('lag_add', 0.0) if hz else algo_lag
        rs_l = H_rs.at(t - lag_t) if lag_t else RS_us
        re_l = H_re.at(t - lag_t) if lag_t else re_us
        stolen = f_t * re_l / rs_l if (f_t > 0 and rs_l > 0) else 0.0
        boost = (rs_l / RS_us0) ** f_t if (f_t > 0 and algo_boost) else 1.0
        E_helper = E_held_now if helper else E_cn
        _, dRS_c = _rhs(t, E_helper, RS_cn, cn_data, P, RS_0, boost, stolen)
        d_logE_c = _dlogE(t, E_cn, RS_cn, cn_data, P.r_software, RS_0)
        E_cn_n = E_cn + np.log10(1.0 + d_logE_c * LN10 * step)
        RS_cn_n = max(RS_cn + dRS_c * step, 1e-30)

        E_us, RS_us, E_cn, RS_cn = E_us_n, RS_us_n, E_cn_n, RS_cn_n
        t += step; k_step += 1
        if not paused:
            act += step
        H_us.add(t, E_us); H_re.add(t, re_us); H_rs.add(t, RS_us); act_hist.append(act)
        if hz and hz.get('keep') and not _cut_done and t >= hz['start']:
            # (checked before China's level is recomputed at the new t) the moment China is cut off from the US: 'floor' = it keeps the models it holds (own training line unchanged);
            # 'base' = its own training continues from the level it holds; 'drop' = it falls back to its own line
            _cut_done = True
            if hz['keep'] == 'floor': E_floor = E_held_now
            elif hz['keep'] == 'base': E_cn = max(E_cn, E_held_now)
        E_t = teacher_at(t)
        if distill_from_stolen:
            E_t = max(E_t, E_stolen)
        E_held_now, S_cur = held(E_cn, t, E_t)
        for k, v in zip(keys, (t, E_us, E_cn, E_held_now, RS_us, RS_cn, paused, f_t, S_cur, h_of(t))):
            out[k].append(v)
        if _stop_E is not None and E_us >= _stop_E and E_held_now >= _stop_E:
            break
        if E_us > ms_raw.get('ASI', np.inf) + stop_after_asi and E_held_now > ms_raw.get('ASI', np.inf) + stop_after_asi:
            break

    o = {k: np.asarray(v) for k, v in out.items()}
    o['n_pre'] = len(H_us.t) - len(out['t'])
    o['hist_t'] = np.asarray(H_us.t); o['hist_E'] = np.asarray(H_us.v)
    o['ms_raw'] = ms_raw; o['thefts'] = theft_log; o['anchor'] = ref['anchor_progress_rate']
    o['pauses'] = [(p['start'], (p['end'] if p['end'] is not None else (t if p['start'] is not None else None))) for p in pauses]
    o['pause_start'] = pauses[0]['start'] if pauses else None
    o['harden'] = dict(t_on=hs['t_on'], h_end_pause=hs['h_end_pause'], full_at=hs['full_at'], feasible=hs['feasible']) if hz else None
    o['milestones'] = {}
    for name in ('AC', 'SAR-level-experiment-selection-skill', 'TED-AI', 'ASI'):
        lv = ms_raw.get(name, np.inf)
        o['milestones'][SHORT[name]] = dict(us=_cross(o['t'], o['E_us'], lv), cn_own=_cross(o['t'], o['E_cn'], lv),
                                           cn_held=_cross(o['t'], o['E_held'], lv))
    return o
