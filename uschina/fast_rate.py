"""Fast scalar path for the AIFM ODE right-hand side.

`progress_rate_at_time` (progress_model/progress_rate.py) is written for arrays: every scalar call goes
through atleast_1d / broadcast_to / masks / clip in ~10 helper functions, ~0.8 ms per call. The two-country
simulators call it twice per step, so it is ~90% of a sweep's runtime.

`FastRate(data, P, RS_0)(t, logE, RS, boost, stolen)` computes the same quantity with the same formulas,
in the same order, on Python floats. It covers the configuration the uschina/ sweeps use
(optimal_ces coding labor, standard CES for research effort, all inputs positive). Anything outside that
path -- non-finite state, a CES edge case, a math domain error, a frontier inversion edge case -- falls
back to the original function, so results never depend on this file's handling of corner cases.

Agreement with the original is checked in fast_rate_check.py (pointwise, and end-to-end on mc3 worlds).
Not bit-identical in every case: numpy's vectorised exp/log/pow can differ from libm in the last ulp.
"""
from __future__ import annotations
import math
from bisect import bisect_left, bisect_right
import numpy as np
from progress_model import config as cfg
from progress_model.progress_rate import progress_rate_at_time

_LOG10_FPH = math.log10(cfg.FLOP_PER_H100E_YEAR)
_LN10 = math.log(10.0)
_LN_BASE = math.log(cfg.BASE_FOR_SOFTWARE_LOM)
_LOGE2 = math.log(2.0)
_npexp = np.exp
try:                                    # the compiled kernel behind np.interp (skips its Python wrapper)
    from numpy._core.multiarray import interp as _interp
except ImportError:                     # pragma: no cover
    _interp = np.interp


def _logaddexp(x, y):
    # numpy's npy_logaddexp
    if x == y:
        return x + _LOGE2
    d = x - y
    if d > 0:
        return x + math.log1p(math.exp(-d))
    if d <= 0:
        return y + math.log1p(math.exp(d))
    return float('nan')


def _grid_interp(xg, yg, x):
    """AutomationModel._interp on lists (clamped linear interpolation)."""
    j = bisect_right(xg, x) - 1
    if j < 0:
        j = 0
    elif j > len(xg) - 2:
        j = len(xg) - 2
    x0, x1 = xg[j], xg[j + 1]
    tt = (x - x0) / (x1 - x0) if x1 != x0 else 0.0
    tt = 0.0 if tt < 0.0 else (1.0 if tt > 1.0 else tt)
    return (1.0 - tt) * yg[j] + tt * yg[j + 1]


class _NS:
    pass


_P_CACHE = {}


class _Fallback(Exception):
    pass


def _invert_monotone(xg, yg, y):
    """AutomationModel._invert_monotone for a finite scalar y; raises _Fallback on its error cases."""
    n = len(xg)
    hi = bisect_left(yg, y)
    lo = hi - 1
    lo = 0 if lo < 0 else (n - 2 if lo > n - 2 else lo)
    hi = 1 if hi < 1 else (n - 1 if hi > n - 1 else hi)
    below = y <= yg[0]
    above = y >= yg[-1]
    y0, y1 = yg[lo], yg[hi]
    y0_ninf = y0 == -math.inf
    y1_pinf = y1 == math.inf
    if not (math.isfinite(y0) and math.isfinite(y1)) and not below and not above \
            and not (y0_ninf and math.isfinite(y1)) and not (y1_pinf and math.isfinite(y0)):
        raise _Fallback
    denom = y1 - y0
    if denom == 0 and not below and not above:
        raise _Fallback
    tt = (y - y0) / denom if (denom != 0 and math.isfinite(denom)) else 0.0
    tt = 0.0 if tt < 0.0 else (1.0 if tt > 1.0 else tt)
    r = (1.0 - tt) * xg[lo] + tt * xg[hi]
    if below:
        r = xg[0]
    if above:
        r = xg[-1]
    if y0_ninf and math.isfinite(y1):
        r = xg[hi]
    if y1_pinf and math.isfinite(y0):
        r = xg[lo]
    return r


class FastRate:
    def __init__(self, data, P, RS_0):
        self.data, self.P, self.RS_0 = data, P, RS_0
        self.ok = self._setup()

    def _setup(self):
        d, P = self.data, self.P
        if P.human_only or getattr(P, 'coding_labor_mode', 'simple_ces') != 'optimal_ces':
            return False
        if not (d.can_use_log_L_HUMAN and d.can_use_log_inference_H100e and d.can_use_log_experiment_H100e):
            return False
        if self.RS_0 is None or not self.RS_0 > 0:
            return False
        rho_x = float(P.rho_experiment_capacity)
        if abs(rho_x) < cfg.RHO_COBB_DOUGLAS_THRESHOLD or rho_x == 1.0 or rho_x < cfg.RHO_LEONTIEF_THRESHOLD:
            return False
        ent = _P_CACHE.get(id(P))
        if ent is None or ent[0] is not P:
            if len(_P_CACHE) > 64:
                _P_CACHE.clear()
            ent = _P_CACHE[id(P)] = (P, self._param_setup(P))
        if ent[1] is None:
            return False
        self.__dict__.update(ent[1])
        self.r_sw = float(P.r_software)
        if not (math.isfinite(self.r_sw) and self.r_sw >= 0.01):
            return False
        self.time = d.time
        return True

    @staticmethod
    def _param_setup(P):
        """Everything that depends only on the parameters (frontier grids, taste distribution, CES weights)."""
        g = _NS()
        pc = P.automation_model._ensure_frontier(P)
        if pc is None:
            return None
        g.pc = pc
        g.g_i = [float(x) for x in pc.grid_i]
        g.g_leaut = [float(x) for x in pc.log_Eaut]
        g.g_F = [float(x) for x in pc.log_F]
        g.g_Q = [float(x) for x in pc.log_Q]
        g.g_R = [float(x) for x in pc.log_R]
        g.g_B = [float(x) for x in pc.log_B]
        g.rho_c, g.theta, g.eta = float(pc.rho), float(pc.theta), float(pc.eta_init)
        g.pp, g.norm = float(P.parallel_penalty), float(P.coding_labor_normalization)
        td = P.taste_distribution
        g.td = td
        g.taste = FastRate._make_taste_transform(td)
        g.t_slope = float(P.ai_research_taste_slope)
        g.t_off = float(P.ai_research_taste_at_coding_automation_anchor_sd) - g.t_slope * float(P.progress_at_aa)
        g.t_mu, g.t_sig = float(td.mu), float(td.sigma)
        g.f_lo, g.f_hi, g.t_lim = float(td._floor_grid_low), float(td._floor_grid_high), float(td.taste_limit)
        g.f_mean = float(td._computed_mean)
        g.f_x, g.f_y = td._floor_grid_floors, td._floor_grid_means
        g.ece = min(max(float(P.experiment_compute_exponent), cfg.experiment_compute_exponent_CLIP_MIN),
                    cfg.experiment_compute_exponent_CLIP_MAX)
        a = float(P.alpha_experiment_capacity)
        g.w1 = min(max(a, 0.0), 1.0)           # clipped in compute_research_effort (and again, idempotently, in _ces_function)
        g.w2 = 1 - g.w1
        if not (0 < g.w1 < 1):
            return None
        g.rho_x = float(P.rho_experiment_capacity)
        return vars(g)

    @staticmethod
    def _make_taste_transform(td):
        """Scalar copy of TasteDistribution._transform (non-Cobb-Douglas branch); checked against it on a grid."""
        A, L = td.taste_limit, td.taste_limit_smoothing
        if abs(L - 0.5) < 1e-6:
            return td._transform
        o = 1.0 / L - 1.0
        Ar = o * o
        c1 = 1.0 - Ar
        rho = float(2.0 * np.log(o) / np.log(A))
        lo_clip = 0.0 if c1 < 0 else 1e-300
        inv = 1.0 / rho
        def f(x):
            a = rho * x / c1
            a = -700.0 if a < -700.0 else (700.0 if a > 700.0 else a)
            inner = Ar + c1 * float(_npexp(a))     # np.exp, as the original (libm exp can differ by an ulp)
            if inner < lo_clip:
                inner = lo_clip
            return inner ** inv
        xs = td.mu + td.sigma * np.linspace(-12, 12, 241)
        ref = np.array([td._transform(float(x)) for x in xs]); got = np.array([f(float(x)) for x in xs])
        if not np.allclose(got, ref, rtol=1e-13, atol=0.0, equal_nan=True):
            return td._transform
        return f

    def __call__(self, t, logE, RS, boost=1.0, stolen=0.0):
        if self.ok:
            try:
                return self._fast(t, logE, RS, boost, stolen)
            except (_Fallback, ValueError, OverflowError, ZeroDivisionError):
                pass
        return progress_rate_at_time(t, [logE, RS], self.data, self.P, RS_0=self.RS_0,
                                     boost=boost, stolen_rs_growth_rate=stolen)

    def _fast(self, t, logE, RS, boost, stolen):
        isf = math.isfinite
        if not (isf(t) and isf(logE) and isf(RS) and RS > 0):
            raise _Fallback
        d = self.data
        tm = self.time
        L_H = math.exp(_interp(t, tm, d.log_L_HUMAN))
        C = math.exp(_interp(t, tm, d.log_inference_H100e))
        X = math.exp(_interp(t, tm, d.log_experiment_H100e))
        if not (isf(L_H) and isf(C) and isf(X)) or L_H <= 0.0:
            raise _Fallback

        # --- AI research taste -> aggregate taste (taste_distribution)
        sd = self.t_slope * logE + self.t_off
        if sd > cfg.AI_RESEARCH_TASTE_MAX_SD:
            sd = cfg.AI_RESEARCH_TASTE_MAX_SD
        ai_taste = self.taste(self.t_mu + sd * self.t_sig)
        if not isf(ai_taste):
            raise _Fallback
        fl = 0.0 if ai_taste < 0 else ai_taste
        if fl < self.f_lo:
            agg = self.f_mean
        elif fl > self.f_hi or fl >= self.t_lim:
            agg = fl
        else:
            agg = _interp(fl, self.f_x, self.f_y)
            if agg < fl:
                agg = fl
        if not (isf(agg) and agg >= 0):
            raise _Fallback

        # --- coding labor (AutomationModel.coding_labor_optimal_ces, scalar)
        lnE = float(_LN_BASE * logE)     # progress_rate_at_time passes ln(effective compute)
        gi = self.g_i
        j = bisect_right(self.g_leaut, lnE) - 1
        j = 0 if j < 0 else (len(gi) - 2 if j > len(gi) - 2 else j)
        le0, le1 = self.g_leaut[j], self.g_leaut[j + 1]
        if le1 != le0:
            tE = (lnE - le0) / (le1 - le0)
            tE = 0.0 if tE < 0.0 else (1.0 if tE > 1.0 else tE)
        else:
            tE = 0.0
        i_E = (1.0 - tE) * gi[j] + tE * gi[j + 1]
        kappa = C / max(L_H, 1e-18)
        logS = math.log(max(kappa * self.eta, 1e-300)) + (self.theta * lnE)
        log_F_iE = _grid_interp(gi, self.g_F, i_E)
        rho = self.rho_c
        if logS <= log_F_iE:
            i_c = _invert_monotone(gi, self.g_F, logS)
            log_h = _grid_interp(gi, self.g_Q, i_c)
            log_comp = logS + _grid_interp(gi, self.g_R, i_c)
        else:
            log_h = _grid_interp(gi, self.g_Q, i_E)
            log_comp = (rho * logS) + ((1.0 - rho) * _grid_interp(gi, self.g_B, i_E))
        log_L = math.log(L_H) + (1.0 / rho) * _logaddexp(log_h, log_comp)
        L_opt = math.exp(log_L)
        coding = (L_opt ** self.pp) * self.norm
        if not (isf(coding) and coding >= 0):
            raise _Fallback

        # --- research effort (compute_research_effort -> _ces_function, standard branch)
        X1 = X ** self.ece
        X2 = coding
        if not (X1 > 0 and X2 > 0):
            raise _Fallback
        rx = self.rho_x
        total = self.w1 * X1 ** rx + self.w2 * X2 ** rx
        if not total > 0:
            raise _Fallback
        rate = total ** (1 / rx)
        if not isf(rate):
            raise _Fallback
        rate = min(max(rate, 0.0), cfg.MAX_RESEARCH_EFFORT)
        RE = min(max(rate * agg, 0.0), cfg.MAX_RESEARCH_EFFORT)
        if boost != 1.0 or stolen != 0.0:
            RE = boost * RE + stolen * RS
        if not (isf(RE) and RE >= 0):
            raise _Fallback

        # --- d(logE)/dt, cumulative formula
        tc_abs = _interp(t, tm, d.log10_training_H100e) + _LOG10_FPH
        se = self.r_sw * math.log10(max(RS, 1e-30) / self.RS_0)
        d_logE = 10.0 ** ((tc_abs + se) - logE) / _LN10
        if not (isf(d_logE) and d_logE >= 0):
            raise _Fallback
        if d_logE > cfg.MAX_NORMALIZED_PROGRESS_RATE:
            d_logE = cfg.MAX_NORMALIZED_PROGRESS_RATE
        return [float(d_logE), float(RE)]


_CACHE = {}


def fast_rate(data, P, RS_0):
    """FastRate for this (data, params, RS_0), cached by identity (data objects are reused within a run)."""
    k = (id(data), id(P), RS_0)
    fr = _CACHE.get(k)
    if fr is None or fr.data is not data or fr.P is not P:
        if len(_CACHE) > 256:
            _CACHE.clear()
        fr = _CACHE[k] = FastRate(data, P, RS_0)
    return fr
