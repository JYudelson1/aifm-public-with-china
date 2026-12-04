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
# ---- uncertainty cloud from viz_mc.json
import os
mc = None
if os.path.exists('viz_mc.json.gz'):
    import gzip
    M = json.load(gzip.open('viz_mc.json.gz', 'rt')); SS = M['samples']; N = len(SS)
    LV = [2.5, 5, 10, 25, 50, 75, 90, 95, 97.5]
    def encQ(a):
        q = np.array([(-32768 if (v is None or not np.isfinite(v)) else int(np.clip(round(v * 10), -32767, 32767))) for v in a], dtype='<i2')
        return base64.b64encode(q.tobytes()).decode()
    rng = np.random.default_rng(5); pick = rng.permutation(N)[:12]
    # Per-world ECI conversion. The AIFM's ECI is linear in progress (ac_anchor.fit_eci_trend): ECI = k + ppp * (E - E_TED).
    # Anchor k with the world's own no-policy US ECI at 2026.0 (eci_backtest prediction) and its US capability then.
    _S3 = [x for x in json.load(open('mc3.json'))['samples'] if 'err' not in x]
    _EW = json.load(open('eci_weights.json')); _ci = [o[0] for o in _EW['obs']].index(2026.0)
    PPP = np.array([x['ppp'] for x in _S3], float)
    KE = np.array([_EW['pred'][str(x['i'])][_ci] - x['ppp'] * SS[j]['public|none|none']['cu'][0] for j, x in enumerate(_S3)], float)
    def build_combos(SS, combos_in, suffix=''):
        combos = {}
        for j in range(N):
            for cb in combos_in:
                r = SS[j][cb]; r['eu'] = [None if v is None else KE[j] + PPP[j] * v for v in r['cu']]; r['ec'] = [None if v is None else KE[j] + PPP[j] * v for v in r['cc']]
        for cb in combos_in:
            ent = {}
            for u in ('mo', 'py', 'cu', 'cc', 'eu', 'ec'):
                mat = [[(np.nan if v is None else v) for v in SS[j][cb][u]] for j in range(N)]
                mat = np.array(mat, float)
                okc = np.sum(np.isfinite(mat), axis=0) >= 0.5 * N
                qs = []
                for l in LV:
                    with np.errstate(all='ignore'):
                        col = np.nanpercentile(mat, l, axis=0)
                    qs.append(encQ([float(c) if k else None for c, k in zip(col, okc)]))
                ent[u] = qs
            ent['paths'] = {u: [encQ(SS[j][cb][u]) for j in pick] for u in ('mo', 'py')}
            lag = np.array([((SS[j][cb]['ted_cn'] or 2040.0) - SS[j][cb]['ted_us']) * 12 for j in range(N) if SS[j][cb]['ted_us'] is not None])
            ent['summary'] = dict(pfirst=float(np.mean(lag < 0)), lag=[float(x) for x in np.percentile(lag, [10, 50, 90])], n=int(len(lag)))
            combos[cb + suffix] = ent
        return combos
    combos = build_combos(SS, M['combos'])
    if os.path.exists('viz_mc_theft.json.gz'):   # every security level that was run gets a theft-on twin
        Mt = json.load(gzip.open('viz_mc_theft.json.gz', 'rt')); SSt = Mt['samples']; assert len(SSt) == N
        cbt = list(Mt['combos'])
        combos.update(build_combos(SSt, cbt, '|theft'))
    else:
        SSt, cbt = None, []
    # ---- per-world data so the spread view can filter worlds by setting (bands computed in the page)
    S3 = [x for x in json.load(open('mc3.json'))['samples'] if 'err' not in x]
    assert len(S3) == N, (len(S3), N)
    attr = dict(speed=[x['ted'] for x in S3], f=[x['leak']['algo_frac'] for x in S3],
                S0=[x['leak']['S0'] for x in S3], cn=[x['leak']['cn_comp_2026'] for x in S3])
    NB = dict(speed=4, f=3, S0=2, cn=2)
    FIXED_EDGES = dict(speed=[2028.0, 2029.0, 2031.0])   # finer at the fast end (Joey); others are quantiles
    filt = {}
    for k, v in attr.items():
        v = np.asarray(v, float)
        edges = np.array([v.min()] + FIXED_EDGES[k] + [v.max()]) if k in FIXED_EDGES else np.quantile(v, np.linspace(0, 1, NB[k] + 1))
        code = np.clip(np.searchsorted(edges[1:-1], v, side='right'), 0, NB[k] - 1)
        filt[k] = dict(edges=[float(e) for e in edges], code=''.join(str(int(c)) for c in code))
    def enc8(rows):
        q = np.array([[(-128 if (v is None or not np.isfinite(v)) else int(np.clip(round(v), -127, 127))) for v in r] for r in rows], dtype='i1')
        return base64.b64encode(q.tobytes()).decode()
    def encT(vals):
        q = np.array([(-32768 if v is None else int(round((v - 2020.0) * 100))) for v in vals], dtype='<i2')
        return base64.b64encode(q.tobytes()).decode()
    for src, cbs, suf in ((SS, M['combos'], ''), (SSt, cbt, '|theft')):
        for cb in cbs:
            k = cb + suf
            combos[k]['w'] = enc8([src[j][cb]['mo'] for j in range(N)])
            combos[k]['tu'] = encT([src[j][cb]['ted_us'] for j in range(N)])
            combos[k]['tc'] = encT([src[j][cb]['ted_cn'] for j in range(N)])
            # capability per world, yearly (every 4th quarter), OOM vs the world's TED-AI level in fifths (int8 range ±25 OOM): US row then China row
            combos[k]['wc'] = enc8([[None if v is None else v * 5 for v in src[j][cb][u][::4]] for j in range(N) for u in ('cu', 'cc')])
    LVa = np.array([SS[j]['_lv']['ac'] for j in range(N)], float)
    LVs = np.array([np.nan if SS[j]['_lv']['asi'] is None else SS[j]['_lv']['asi'] for j in range(N)], float)
    lv_rel = dict(ac=enc8([[v * 5 for v in LVa]]), asi=enc8([[None if not np.isfinite(v) else v * 5 for v in LVs]]))
    # Split the spread-view runs into one file per deployment × theft × security group (each under the 16 MB artifact
    # file limit); the page fetches them on first use (widget_template.html fgroup() mirrors grp()).
    def grp(k):
        hd = k.split('|')[1]
        return 'pause' if '_pause' in hd else ('x4' if hd.endswith('_x4') else 'now')
    os.makedirs('widget/data', exist_ok=True)
    for old_f in os.listdir('widget/data'):
        if old_f.startswith('mc_') and old_f.endswith('.json'): os.remove('widget/data/' + old_f)
    files = {}
    for dep in sorted({k.split('|')[0] for k in combos}):
        for th in ('off', 'on'):
            for g in ('now', 'x4', 'pause'):
                part = {k: v for k, v in combos.items() if k.split('|')[0] == dep and (k.endswith('|theft') == (th == 'on')) and grp(k) == g}
                if not part: continue
                fn = f'data/mc_{dep}_{th}_{g}.json'; txt = json.dumps(part, separators=(',', ':'))
                assert len(txt) < 15.5e6, (fn, len(txt))
                open('widget/' + fn, 'w').write(txt); files[f'{dep}|{th}|{g}'] = fn
                print('spread data', fn, len(part), 'combos', len(txt) // 1024, 'KB')
    mc = dict(levels=LV, n=N, combos={}, keys=sorted(combos), files=files, filt=filt, nt=len(M['t']), lv=lv_rel, eci=dict(k=[round(float(v), 2) for v in KE], ppp=[round(float(v), 3) for v in PPP]))
from observed_lead import observed_leads
obs26 = float(np.mean([o['lead'] for o in observed_leads([2026.0, 2026.25, 2026.5, 2026.75])]))
out = dict(pub_off=vg.FIXED['deploy_lag'] * 12, obs26=obs26, mc=mc, cap=cap, t=D['t'], axes=axes, meta=D['meta'], hard=D['hard'], hist=hist, us=us_tab, cn=cn_tab, runs=runs)
s = json.dumps(out, separators=(',', ':'))
tpl = open('widget_template.html').read()
page = tpl.replace('/*__DATA__*/null', s)
open('widget/uschina_lead_explorer.html', 'w').write(page)
lw = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n' + page.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '') + '\n</html>'
open('widget/uschina_lead_explorer_LW.html', 'w').write(lw)
print('runs', len(runs), 'unique US', len(us_tab), 'unique CN', len(cn_tab), 'data KB', len(s) // 1024, 'page KB', len(page) // 1024)
