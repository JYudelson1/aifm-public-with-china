"""Spread-view runs for the explorer: every calibrated mc3 world (AIFM takeoff draw x leak params fit to today's gap),
per deployment x security x policy. Saves each world's MONTHLY paths (2026-2040), nothing dropped:
  cu, cc  capability of the US / China (held), OOM relative to the world's own TED-AI level, for as long as the run follows the world
          (a run stops once both sides are 2.6 OOM past ASI, or in 2040)
  lf      forward lead, calendar months: how long until China reaches the level the US has at that date (negative = China ahead).
          Kept for every world at every date: once the run can no longer tell (it stopped, or stopped before China got there) the
          last value is held; China not there by 2040 is stored as 'not by 2040' (LF_CENS).
  py      capability gap / the world's 2026 progress rate (progress-years), last value held after the run stops
Workers write one file per world into a scratch folder, so an interrupted run resumes; the merged output is one .npz."""
import json, itertools, os, sys, numpy as np, multiprocessing as mp
from china_v4 import simulate3
from china_inputs import lead_forward
import nk, nk_mc
import viz_grid as vg

D3 = json.load(open('mc3.json')); S3 = [s for s in D3['samples'] if 'err' not in s]
TM = np.round(2026.0 + np.arange(0, 14 * 12 + 1) / 12, 6)      # monthly grid 2026.0 .. 2040.0 (every 3rd point = the page's quarterly grid)
LF_CENS = 32000                                                 # lf value for 'China not at the US level by 2040'
# Spread-view policies: the one-world set plus the full pause grid (start Jan 2027 / Jul 2027 / Jan 2028 / at US AC x 6/12/24 mo).
_PZ = lambda trig, dur: [dict(trigger=trig, dur=dur, kind='training', overhang=True)]
POL = dict(vg.POL)
for _tn, _tr in (('2027', 2027.0), ('Jul2027', 2027.5), ('Jan2028', 2028.0), ('AC', 'AC')):
    for _d in (6, 12, 24):
        POL.setdefault(f'pause{_d}_{_tn}', _PZ(_tr, _d / 12))
FULL_DEPLOY = os.environ.get('VIZ_FULL_DEPLOY', 'capAC').split(',')   # deployments that get the full pause grid
THEFT = os.environ.get('USCHINA_THEFT', '') not in ('', '0')   # theft-on twin for the explorer toggle
# only canonical runs (vg.canon: e.g. 'starts at a pause' with no pause = very little security, so it is not rerun)
COMBOS = [c for c in itertools.product(vg.DEPLOY, vg.HARD, POL) if (c[2] in vg.POL or c[0] in FULL_DEPLOY)
          and vg.canon(c[1], POL[c[2]]) == c[1]]
# China cut off from the US (vg.CUT): no distillation and no theft from 2027, so deployment and the theft toggle no longer matter.
# Run once (nothing above AC public, theft off); the 'drop' variant only for no policy and the 12-month 2027 pause.
COMBOS = [c for c in COMBOS if not c[1].startswith('cutoff') or
          (c[0] == 'capAC' and not THEFT and (c[1] != 'cutoff_drop' or c[2] in ('none', 'pause12_2027')))]
# VIZ_TRIM=1: the theft-on twin and the frontier-public deployment get only today's levels plus the x4 versions
if os.environ.get('VIZ_TRIM', '') not in ('', '0'):
    COMBOS = [c for c in COMBOS if not ((THEFT or c[0] == 'public') and '_pause' in c[1])]
KEYS = ['|'.join(c) for c in COMBOS]
OUT = os.environ.get('OUT', 'viz_mc_theft.npz' if THEFT else 'viz_mc.npz')
SCRATCH = os.environ.get('SCRATCH', OUT[:-4] + '_worlds')
_SH = {}
def _winit(d, c): _SH['dists'], _SH['corr'] = d, c

def hold(a):
    """Forward-fill NaN with the last value (a world keeps its last value once the run can no longer tell)."""
    a = np.array(a, float); ok = np.isfinite(a) | np.isinf(a)
    idx = np.where(ok, np.arange(len(a)), -1); np.maximum.accumulate(idx, out=idx)
    return np.where(idx >= 0, a[np.maximum(idx, 0)], np.nan)

def run(j):
    fn = f'{SCRATCH}/w{j:04d}.npz'
    if os.path.exists(fn): return j
    s = S3[j]; i = s['i']
    sm = nk_mc.pmc._sample_parameter_dict(_SH['dists'], np.random.default_rng(np.random.SeedSequence(1000 + i)), _SH['corr'])
    mp_ = {k: v for k, v in sm.items() if k in set(_SH['dists'])}
    mp_.setdefault('horizon_extrapolation_type', nk_mc.mcfg_mod.DEFAULT_HORIZON_EXTRAPOLATION_TYPE)
    mp_.setdefault('taste_schedule_type', nk_mc.mcfg_mod.DEFAULT_TASTE_SCHEDULE_TYPE)
    ref, data = nk.ref_from_params(mp_)
    ms = {k: v['e'] - ref['rebase_offset'] for k, v in ref['milestones'].items()}
    cap = ms.get('ASI', ms['TED-AI'] + 3) + 2      # display ceiling: 2 OOM past ASI
    lp = dict(s['leak']); lp['cap_gap_G'] = np.inf if lp['cap_gap_G'] is None else lp['cap_gap_G']
    tl = ms['TED-AI']; C, n = len(COMBOS), len(TM)
    cu = np.full((C, n), np.nan, 'f4'); cc = np.full((C, n), np.nan, 'f4'); lf = np.full((C, n), np.nan, 'f4'); py = np.full((C, n), np.nan, 'f4')
    tu = np.full(C, np.nan); tc = np.full(C, np.nan); te = np.full(C, np.nan)
    for ci, (dep, hd, pol) in enumerate(COMBOS):
        kw = dict(lp, deploy_cap=('AC' if dep == 'capAC' else None), harden=vg.HARD[hd])
        if THEFT:   # mc3.json stores theft_rate = 0 (mainline); redraw the world's V7 theft parameters
            import mc3
            rt = np.random.default_rng(np.random.SeedSequence([13, i]))
            kw.update({k: f(rt) for k, f in mc3.THEFT.items()}); kw['theft_seed'] = 20000 + i
        p = POL[pol]
        if p == 'rd25': kw['rd_cap'] = dict(start=2027.0, share=0.25)
        elif p == 'rd10': kw['rd_cap'] = dict(start=2027.0, share=0.10)
        else: kw['pauses'] = p
        o = simulate3(ref, data, t_end=vg.T1, stop_after_asi=2.6, **kw)   # starts at the world's calibrated t0 (2024)
        t = o['t']; ran = TM <= t[-1] + 1e-9
        eu = np.interp(TM, t, o['E_us']); ec = np.interp(TM, t, o['E_held'])
        cu[ci, ran] = (eu - tl)[ran]; cc[ci, ran] = (ec - tl)[ran]
        lf[ci] = hold(lead_forward(o, TM, t_cens=vg.T1))
        py[ci] = hold(np.where(ran, (eu - ec) / ref['anchor_progress_rate'], np.nan))
        m = o['milestones']['TED-AI']
        tu[ci] = np.nan if m['us'] is None else m['us']; tc[ci] = np.nan if m['cn_held'] is None else m['cn_held']; te[ci] = t[-1]
    i16 = lambda a, sc: np.where(np.isfinite(a), np.clip(np.round(a * sc), -32000, 31000), -32768).astype('<i2')
    lfi = i16(lf, 10); lfi[np.isposinf(lf)] = LF_CENS
    np.savez(fn + '.tmp.npz', cu=i16(cu, 1000), cc=i16(cc, 1000), lf=lfi, py=py, tu=tu, tc=tc, te=te,
             cap=cap - tl, ac=ms['AC'] - tl, asi=(ms['ASI'] - tl) if 'ASI' in ms else np.nan)
    os.replace(fn + '.tmp.npz', fn)
    return j

if __name__ == '__main__':
    os.makedirs(SCRATCH, exist_ok=True)
    IDX = list(range(len(S3)))
    if len(sys.argv) > 1: IDX = IDX[::max(1, len(S3) // int(sys.argv[1]))][:int(sys.argv[1])]   # python viz_mc.py N: a spread-out sample of N worlds
    d, c = nk_mc.load_dists()
    with mp.Pool(int(os.environ.get('NPROC', 4)), initializer=_winit, initargs=(d, c)) as pool:
        for k, j in enumerate(pool.imap_unordered(run, IDX, chunksize=1)):
            if k % 50 == 0: print('world', k, 'of', len(IDX), flush=True)
    W = [np.load(f'{SCRATCH}/w{j:04d}.npz') for j in IDX]
    st = lambda k: np.stack([w[k] for w in W])
    np.savez_compressed(OUT, tm=TM, combos=np.array(KEYS), world=np.array(IDX), i=np.array([S3[j]['i'] for j in IDX]),
                        cu=st('cu'), cc=st('cc'), lf=st('lf'), py=st('py'), ted_us=st('tu'), ted_cn=st('tc'), t_end=st('te'),
                        cap=st('cap'), ac=st('ac'), asi=st('asi'), lf_cens=LF_CENS,
                        note='cu/cc: int16, OOM x 1000 relative to the world TED-AI level, -32768 after the run stopped (hold at cap = ASI + 2 for display). '
                             'lf: int16, forward lead in months x 10, last value held, lf_cens = China not at the US level by 2040. py: progress-years, held.')
    print('worlds', len(W), 'combos', len(KEYS), '->', OUT)
