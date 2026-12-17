import json, base64, numpy as np
import viz_grid as vg
import nk_mc
D = json.load(open('viz_data.json'))
vg._G['dc'] = nk_mc.load_dists()
hist = {}
for w in D['meta']:
    ref, _ = vg.ref_for(w)
    ht = np.round(np.arange(2023.0, 2025.76, 0.25), 2)
    hist[w] = dict(t=[float(x) for x in ht], E=[round(float(np.interp(x, ref['times'], ref['progress'])), 3) for x in ht])
def enc(a):
    q = np.clip(np.round(np.asarray(a) * 20), -32768, 32767).astype('<i2')
    return base64.b64encode(q.tobytes()).decode()
us_tab, cn_tab, idx_us, idx_cn, runs = [], [], {}, {}, {}
cap = {w: (m['ms'].get('ASI', m['ms']['TED-AI'] + 3) + 2) for w, m in D['meta'].items()}
for k, r in D['runs'].items():
    c = cap[k.split('|')[0]]
    eu, ec = enc(np.minimum(r['us'], c)), enc(np.minimum(r['cn'], c))
    if eu not in idx_us: idx_us[eu] = len(us_tab); us_tab.append(eu)
    if ec not in idx_cn: idx_cn[ec] = len(cn_tab); cn_tab.append(ec)
    runs[k] = [idx_us[eu], idx_cn[ec], r['pauses']]
axes = {k: [str(v) for v in vals] for k, vals in D['axes'].items()}
axes['theft'] = ['off', 'on']
axes['pmode'] = ['off', 'boost', 'only']   # security during pauses / R&D caps; folded into the run key (widget_template.html effHd)
_grid = [f'pause{d}_{t}' for t in ('2027', 'Jul2027', 'Jan2028', 'AC') for d in (6, 12, 24)]
axes['policy'] = list(dict.fromkeys(['none'] + _grid + [p for p in axes['policy'] if p not in _grid]))   # spread view only: no-theft mainline (viz_mc.json.gz) vs weights theft on (viz_mc_theft.json.gz)
# ---- uncertainty cloud from viz_mc.npz (viz_mc.py: monthly per-world paths, every world kept at every date)
import os
mc = None
CUT_SHOW = os.environ.get('CUT_SHOW', 'cutoff')   # which 'China cut off' variant the page shows: cutoff (keeps its models as a floor) / cutoff_base / cutoff_drop
axes['harden'] = [h for h in axes['harden'] if h != 'cutoff'] + ['cutoff']
MC_F, MCT_F, WDIR = os.environ.get('VIZ_MC', 'viz_mc.npz'), os.environ.get('VIZ_MC_THEFT', 'viz_mc_theft.npz'), os.environ.get('WIDGET_DIR', 'widget')
if os.path.exists(MC_F):
    _ld = lambda f: {k: v for k, v in np.load(f).items()}   # read each array once (the file is compressed)
    Z = _ld(MC_F); WI = [int(x) for x in Z['world']]; N = len(WI)
    _S3all = [x for x in json.load(open('mc3.json'))['samples'] if 'err' not in x]
    S3 = [_S3all[j] for j in WI]
    assert [x['i'] for x in S3] == [int(x) for x in Z['i']]
    assert np.allclose(Z['tm'][::3], D['t']); NT = len(D['t'])
    LV = [2.5, 5, 10, 25, 50, 75, 90, 95, 97.5]
    CENS, LMAX, CS = 127, 119, 8      # lead: 127 = China not at the US level by 2040, real values clipped to +-119 months; capability in 1/8 OOM
    CAPR = Z['cap'].astype(float)     # each world's display ceiling (ASI + 2 OOM), relative to its TED-AI level
    def encQ(a):
        q = np.array([(-32768 if (v is None or not np.isfinite(v)) else int(np.clip(round(v * 10), -32767, 32767))) for v in a], dtype='<i2')
        return base64.b64encode(q.tobytes()).decode()
    def enc8(a):
        a = np.asarray(a, float)
        return base64.b64encode(np.where(np.isfinite(a), np.clip(np.round(a), -127, 127), -128).astype('i1').tobytes()).decode()
    def encT(vals):
        q = np.array([(-32768 if not np.isfinite(v) else int(round((v - 2020.0) * 100))) for v in vals], dtype='<i2')
        return base64.b64encode(q.tobytes()).decode()
    def capq(Zs, k, ci):
        """Quarterly capability, every world at every date: held at the world's ceiling once past it (a run only stops after both are)."""
        a = Zs[k][:, ci, ::3].astype(float); a = np.where(a == -32768, np.inf, a / 1000)
        return np.minimum(a, CAPR[:, None])
    def leadq(Zs, ci):
        """Quarterly forward lead, every world at every date. Past the display ceiling (US beyond ASI + 2 OOM) the model is out of
        range, so the world's last lead before that is held."""
        a = Zs['lf'][:, ci].astype(float); assert (a != -32768).all()
        cu = Zs['cu'][:, ci]; past = (cu == -32768) | (cu / 1000 >= CAPR[:, None]); past[:, 0] = False
        idx = np.where(past, -1, np.arange(a.shape[1])[None, :]); np.maximum.accumulate(idx, axis=1, out=idx)
        a = np.take_along_axis(a, idx, axis=1)[:, ::3]
        return np.where(a == int(Zs['lf_cens']), CENS, np.clip(a / 10, -LMAX, LMAX))
    rng = np.random.default_rng(5); pick = rng.permutation(N)[:12]
    # Per-world ECI conversion. The AIFM's ECI is linear in progress (ac_anchor.fit_eci_trend): ECI = k + ppp * (E - E_TED).
    # Anchor k with the world's own no-policy US ECI at 2026.0 (eci_backtest prediction) and its US capability then.
    _EW = json.load(open('eci_weights.json')); _ci = [o[0] for o in _EW['obs']].index(2026.0)
    PPP = np.array([x['ppp'] for x in S3], float)
    KE = np.array([_EW['pred'][str(x['i'])][_ci] for x in S3], float) - PPP * capq(Z, 'cu', list(Z['combos']).index('public|none|none'))[:, 0]
    combos = {}
    def build_combos(Zs, suffix=''):
        tu_all, tc_all = Zs['ted_us'], Zs['ted_cn']
        for ci, cb in enumerate(Zs['combos']):
            cu, cc, mo, py = capq(Zs, 'cu', ci), capq(Zs, 'cc', ci), leadq(Zs, ci), Zs['py'][:, ci, ::3].astype(float)
            S = dict(mo=mo, py=py, cu=cu, cc=cc, eu=KE[:, None] + PPP[:, None] * cu, ec=KE[:, None] + PPP[:, None] * cc)
            ent = {}
            for u, mat in S.items():
                qs = np.percentile(mat, LV, axis=0)
                if u == 'mo': qs = np.where(qs > LMAX + 0.5, CENS, qs)   # a percentile in the 'not by 2040' worlds is itself 'not by 2040'
                ent[u] = [encQ(r) for r in qs]
            ent['paths'] = {u: [encQ(S[u][j]) for j in pick] for u in ('mo', 'py')}
            tu, tc = tu_all[:, ci], tc_all[:, ci]; ok = np.isfinite(tu)
            lag = (np.where(np.isfinite(tc), tc, 2040.0) - tu)[ok] * 12
            ent['summary'] = dict(pfirst=float(np.mean(lag < 0)), lag=[float(x) for x in np.percentile(lag, [10, 50, 90])], n=int(len(lag)))
            # per world, quarterly, so the page can filter worlds: lead in whole months, capability in 1/CS OOM (US rows then China rows per world)
            ent['w'] = enc8(mo); ent['tu'] = encT(tu); ent['tc'] = encT(tc)
            ent['wc'] = enc8(np.stack([cu, cc], axis=1) * CS)
            combos[str(cb) + suffix] = ent
    build_combos(Z)
    if os.path.exists(MCT_F):   # every security level that was run gets a theft-on twin
        Zt = _ld(MCT_F); assert list(Zt['world']) == list(Z['world'])
        build_combos(Zt, '|theft')
    # ---- per-world attributes so the spread view can filter worlds by setting (bands computed in the page)
    attr = dict(speed=[x['ted'] for x in S3], f=[x['leak']['algo_frac'] for x in S3],
                S0=[x['leak']['S0'] for x in S3], cn=[x['leak']['cn_comp_2026'] for x in S3])
    NB = dict(speed=4, f=3, S0=2, cn=2)
    FIXED_EDGES = dict(speed=[2028.0, 2029.0, 2031.0])   # finer at the fast end; others are quantiles
    filt = {}
    for k, v in attr.items():
        v = np.asarray(v, float)
        edges = np.array([v.min()] + FIXED_EDGES[k] + [v.max()]) if k in FIXED_EDGES else np.quantile(v, np.linspace(0, 1, NB[k] + 1))
        code = np.clip(np.searchsorted(edges[1:-1], v, side='right'), 0, NB[k] - 1)
        filt[k] = dict(edges=[float(e) for e in edges], code=''.join(str(int(c)) for c in code))
    lv_rel = dict(ac=enc8(Z['ac'].astype(float) * CS), asi=enc8(Z['asi'].astype(float) * CS), cap=enc8(CAPR * CS))
    # Split the spread-view runs into files of at most FMAX runs per deployment x theft x security group (each under the 16 MB
    # artifact file limit); the page fetches the file a setting needs on first use (mc.keys[i] is in mc.flist[mc.kf[i]]).
    def grp(k):
        hd = k.split('|')[1]
        return 'cut' if hd.startswith('cutoff') else 'pause' if '_pause' in hd else ('x4' if hd.endswith('_x4') else 'now')
    os.makedirs(WDIR + '/data', exist_ok=True)
    for old_f in os.listdir(WDIR + '/data'):
        if old_f.startswith('mc_') and old_f.endswith('.json'): os.remove(WDIR + '/data/' + old_f)
    FMAX = int(os.environ.get('FMAX', 26)); keys = sorted(combos); flist, kf, groups = [], {}, {}
    for k in keys: groups.setdefault((k.split('|')[0], 'on' if k.endswith('|theft') else 'off', grp(k)), []).append(k)
    for (dep, th, g), ks in sorted(groups.items()):
        ks.sort(key=lambda k: (k.split('|')[2], k.split('|')[1]))   # a policy's security variants sit together
        for a in range(0, len(ks), FMAX):
            fn = f'data/mc_{dep}_{th}_{g}_{a // FMAX + 1}.json'; part = {k: combos[k] for k in ks[a:a + FMAX]}
            txt = json.dumps(part, separators=(',', ':')); assert len(txt) < 15.5e6, (fn, len(txt))
            open(WDIR + '/' + fn, 'w').write(txt); flist.append(fn)
            for k in part: kf[k] = len(flist) - 1
            print('spread data', fn, len(part), 'runs', len(txt) // 1024, 'KB')
    mc = dict(levels=LV, n=N, combos={}, keys=keys, kf=[kf[k] for k in keys], flist=flist, filt=filt, nt=NT, lv=lv_rel, cs=CS, cens=CENS, cut=CUT_SHOW,
              eci=dict(k=[round(float(v), 2) for v in KE], ppp=[round(float(v), 3) for v in PPP]))
from observed_lead import observed_leads
obs26 = float(np.mean([o['lead'] for o in observed_leads([2026.0, 2026.25, 2026.5, 2026.75])]))
out = dict(pub_off=vg.FIXED['deploy_lag'] * 12, obs26=obs26, mc=mc, cap=cap, t=D['t'], axes=axes, meta=D['meta'], hard=D['hard'], hist=hist, us=us_tab, cn=cn_tab, runs=runs)
s = json.dumps(out, separators=(',', ':'))
tpl = open('widget_template.html').read()
page = tpl.replace('/*__DATA__*/null', s)
open(WDIR + '/uschina_lead_explorer.html', 'w').write(page)
lw = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n' + page.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '') + '\n</html>'
open(WDIR + '/uschina_lead_explorer_LW.html', 'w').write(lw)
print('runs', len(runs), 'unique US', len(us_tab), 'unique CN', len(cn_tab), 'data KB', len(s) // 1024, 'page KB', len(page) // 1024)
