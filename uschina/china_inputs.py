"""US-China race v2: leaks act on AIFM *inputs and state*, not on China's capability directly.

China integrates the AIFM ODE on its own input series. Leak channels:

  algos   [AIFM-PlanA mechanism]  China's research stock grows by an extra frac * (RE_US/RS_US) * RS_cn
          (i.e. China captures `frac` of every OOM of US software progress), and China's own research
          effort is multiplied by boost = (RS_US(t)/RS_US(t0))**frac. This is exactly
          plan_a_covert_proj/sim.py:integrate_covert via progress_rate_at_time(boost=, stolen_rs_growth_rate=).
          Optional lag (default 0, as in Plan A).

  data    [NEW] training on US-model outputs (distillation / stolen transcripts) adds `distill_oom` OOMs to
          China's effective-compute *rate* while China's own trained capability is below the teacher.
          Teacher = US deployed model (API) or US internal model (stolen transcripts), seen with a lag.
          The AIFM has no data input; this maps data onto its effective-compute multiplier.

  weights [AIFM mechanics, NEW timing] a stolen model at level E_s gives China:
          (a) held capability  H_cn = max(E_cn, E_s)
          (b) research helpers: China's research effort is computed with automation/taste at
              max(E_cn, E_s) -- run on China's own inference compute
          (c) optionally a teacher for the data channel.
          China's own trained frontier E_cn still advances only through its own effective compute.

US levers: pause (training/full, overhang), R&D-share mandate, hardening input cost.
"""
from __future__ import annotations
import numpy as np
from race import (load_reference, scaled, apply_rd_cap, Hist, SHORT, LN10, progress_rate_at_time)


def simulate2(ref, data, *, t0=2026.0, t_end=2040.0, dt=0.01,
              # China inputs [NEW-param]
              cn_comp=0.15, cn_comp_growth=-0.07, cn_lab=0.5, cn_lag0=0.58,
              # algos [AIFM-PlanA mechanism]
              algo_frac=0.0, algo_boost=True, algo_lag=0.0,
              # data / distillation [NEW]
              distill_oom=0.0, teacher='deployed', deploy_lag=0.25, access_lag=0.0, distill_from_stolen=True,
              # v3 gap-share distillation (IFP-style): held = own + S*(teacher - own), S = S0*(data cut)/(1+gap/G)
              distill_mode='flat', S0=0.5, cap_gap_G=np.inf, counter_c=0.0,
              # weights theft [NEW timing]: list of triggers: year (float) or US milestone name
              thefts=(), helper=True,
              # US policy
              pause=None, rd_cap=None, us_cost=0.0,
              record=True):
    P = ref['prepared_params']; RS_0 = ref['RS_0']; r_sw = P.r_software
    times, prog, RSr = ref['times'], ref['progress'], ref['RS']
    ms_raw = {k: v['e'] - ref['rebase_offset'] for k, v in ref['milestones'].items()}
    ref_at = lambda t: (float(np.interp(t, times, prog)), float(np.exp(np.interp(t, times, np.log(RSr)))))

    us_base = data if rd_cap is None else apply_rd_cap(data, **rd_cap)
    us_data = scaled(us_base, comp=1 - us_cost, lab=1 - us_cost) if us_cost else us_base
    cn_data = scaled(data, comp=cn_comp, lab=cn_lab, comp_growth=cn_comp_growth, t0=t0)

    E_us, RS_us = ref_at(t0)
    E_cn, RS_cn = ref_at(t0 - cn_lag0)
    RS_us0 = RS_us
    H_us, H_us_re, H_us_rs = Hist(), Hist(), Hist()
    for tt in np.arange(t0 - 3, t0, 0.01):
        e, rs = ref_at(tt); H_us.add(tt, e); H_us_rs.add(tt, rs)
        H_us_re.add(tt, float(np.interp(tt, times, ref['RE'])))
    E_stolen = -np.inf
    pending = list(thefts)
    t = t0; tau = t0; pause_start = None
    keys = ('t', 'E_us', 'E_cn', 'E_held', 'E_helper', 'RS_us', 'RS_cn', 'paused', 'distilling')
    out = {k: [] for k in keys}
    theft_log = []

    S_eff0 = S0 * max(0.0, 1.0 - 0.25 * np.log10(1.0 / max(1e-9, 1.0 - counter_c)))   # IFP data-cut rule
    def gapshare(E_own, E_t):
        gap = max(0.0, E_t - E_own)
        if not np.isfinite(gap) or gap <= 0:
            return E_own
        S = S_eff0 / (1.0 + gap / cap_gap_G)                       # capacity-gap decay (G = inf -> IFP)
        return E_own + S * gap

    def us_trig(trig):
        return t >= trig if isinstance(trig, (int, float)) else E_us >= ms_raw[trig]

    while t < t_end - 1e-9:
        step = min(dt, t_end - t)
        # ---- US
        paused = False
        if pause is not None:
            if pause_start is None and us_trig(pause['trigger']):
                pause_start = t
            paused = pause_start is not None and t < pause_start + pause['dur']
        d_logE, dRS = progress_rate_at_time(tau, [E_us, RS_us], us_data, P, RS_0=RS_0)
        if paused:
            d_logE = 0.0
            if pause.get('kind', 'training') == 'full':
                dRS = 0.0
        if not (paused and not pause.get('overhang', True)):
            tau += step
        E_us_n = E_us + np.log10(1.0 + d_logE * LN10 * step)
        RS_us_n = max(RS_us + dRS * step, 1e-30)
        re_us = dRS

        # ---- weights theft events
        still = []
        for trig in pending:
            if us_trig(trig):
                E_stolen = max(E_stolen, E_us); theft_log.append((t, E_us))
            else:
                still.append(trig)
        pending = still

        # ---- China
        rs_us_l = H_us_rs.at(t - algo_lag) if algo_lag else RS_us
        re_us_l = H_us_re.at(t - algo_lag) if algo_lag else re_us
        stolen = algo_frac * re_us_l / rs_us_l if (algo_frac and rs_us_l > 0) else 0.0
        boost = (rs_us_l / RS_us0) ** algo_frac if (algo_frac and algo_boost) else 1.0
        # data channel: teacher level
        if teacher == 'deployed':
            E_teach = H_us.at(t - deploy_lag - access_lag)
        elif teacher == 'internal':
            E_teach = H_us.at(t - access_lag)
        else:
            E_teach = -np.inf
        if distill_from_stolen:
            E_teach = max(E_teach, E_stolen)
        E_dist = gapshare(E_cn, E_teach) if distill_mode == 'gapshare' else E_cn
        E_helper = max(E_dist, E_stolen) if helper else E_cn
        _, dRS_c = progress_rate_at_time(t, [E_helper, RS_cn], cn_data, P, RS_0=RS_0,
                                         boost=boost, stolen_rs_growth_rate=stolen)
        d_logE_c, _ = progress_rate_at_time(t, [E_cn, RS_cn], cn_data, P, RS_0=RS_0)
        distilling = distill_mode == 'flat' and distill_oom > 0 and E_cn < E_teach
        E_cn_plain = E_cn + np.log10(1.0 + d_logE_c * LN10 * step)
        if distilling:
            E_cn_n = E_cn + np.log10(1.0 + d_logE_c * 10 ** distill_oom * LN10 * step)
            E_cn_n = max(min(E_cn_n, E_teach), E_cn_plain)    # can't learn past the teacher
        else:
            E_cn_n = E_cn_plain
        RS_cn_n = max(RS_cn + dRS_c * step, 1e-30)

        E_us, RS_us, E_cn, RS_cn = E_us_n, RS_us_n, E_cn_n, RS_cn_n
        t += step
        H_us.add(t, E_us); H_us_re.add(t, re_us); H_us_rs.add(t, RS_us)
        if distill_mode == 'gapshare':
            E_t2 = H_us.at(t - deploy_lag - access_lag) if teacher == 'deployed' else (H_us.at(t - access_lag) if teacher == 'internal' else -np.inf)
            if distill_from_stolen: E_t2 = max(E_t2, E_stolen)
            E_held_now = max(gapshare(E_cn, E_t2), E_stolen)
        else:
            E_held_now = max(E_cn, E_stolen)
        for k, v in zip(keys, (t, E_us, E_cn, E_held_now, E_helper, RS_us, RS_cn, paused, distilling)):
            out[k].append(v)
        if E_us > ms_raw.get('ASI', np.inf) + 1.0 and E_held_now > ms_raw.get('ASI', np.inf) + 1.0:
            break

    o = {k: np.asarray(v) for k, v in out.items()}
    n_pre = len(H_us.t) - len(out['t'])
    o['hist_t'] = np.asarray(H_us.t); o['hist_E'] = np.asarray(H_us.v); o['n_pre'] = n_pre
    o['ms_raw'] = ms_raw; o['thefts'] = theft_log; o['pause_start'] = pause_start
    o['anchor'] = ref['anchor_progress_rate']
    o['milestones'] = {}
    for name in ('AC', 'SAR-level-experiment-selection-skill', 'TED-AI', 'ASI'):
        lv = ms_raw.get(name, np.inf)
        o['milestones'][SHORT[name]] = dict(us=_cross(o['t'], o['E_us'], lv), cn_own=_cross(o['t'], o['E_cn'], lv),
                                           cn_held=_cross(o['t'], o['E_held'], lv))
    return o


def _cross(t, e, lv):
    i = np.nonzero(e >= lv)[0]
    return float(t[i[0]]) if i.size else None


def lead_months(o, which='E_held', at=None):
    """US lead in months of US *active* time: how long ago (pause excluded) the US had China's current level.
    Negative = China ahead: how long ago China had the US's current level (calendar months)."""
    n_pre = o['n_pre']
    T = o['hist_t']; Eu_all = np.maximum.accumulate(o['hist_E'])
    pz = np.concatenate([np.zeros(n_pre, bool), o['paused']])
    act = np.cumsum(np.where(pz, 0.0, np.diff(T, prepend=T[0])))
    t = o['t']; Ec = np.maximum.accumulate(o[which])
    idx = range(len(t)) if at is None else [min(np.searchsorted(t, a), len(t) - 1) for a in at]
    res = []
    for i in idx:
        I = n_pre + i
        if Eu_all[I] >= Ec[i]:
            j = np.searchsorted(Eu_all[:I + 1], Ec[i])
            res.append(np.nan if j == 0 else (act[I] - act[j]) * 12)
        else:
            j = np.searchsorted(Ec[:i + 1], o['E_us'][i]); res.append(-(t[i] - t[j]) * 12)
    return np.array(res)


def lead_forward(o, at, which='E_held', t_cens=None):
    """US lead in calendar months, forward-looking: how long until China reaches the level the US has at that date
    (the same definition as the lag at a milestone). Negative = China ahead: how long ago China reached the US's current level.
    np.inf where China has not reached it when the run ends at t_cens (the 2040 horizon); np.nan where the run stopped earlier
    (both sides far past ASI) before China got there, or for dates after the run stopped."""
    t = o['t']; Eu = np.maximum.accumulate(o['E_us']); Ec = np.maximum.accumulate(o[which])
    res = np.full(len(at), np.nan)
    for k, g in enumerate(at):
        if g > t[-1] + 1e-9 or g < t[0] - 1e-9:
            continue
        u = float(np.interp(g, t, Eu)); c = float(np.interp(g, t, Ec))
        j = int(np.searchsorted(Ec, u))
        if j >= len(t):
            if t_cens is not None and t[-1] >= t_cens - 1e-6: res[k] = np.inf
            continue
        tau = t[0] if j == 0 else t[j - 1] + (u - Ec[j - 1]) / max(Ec[j] - Ec[j - 1], 1e-12) * (t[j] - t[j - 1])
        res[k] = (tau - g) * 12 if c > u + 1e-12 else max(0.0, (tau - g) * 12)
    return res
