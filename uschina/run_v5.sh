#!/bin/bash
# Full rerun after the review fixes: boost off, weights theft OFF in the mainline (USCHINA_THEFT=1 twin), history-matched calibration from 2024, ECI weights,
# security decomposition, fast simulator.
set -e
PY=${PY:-../.venv/bin/python}
f() { grep -v "^INFO\|WARN" ; }
$PY mc3.py 200 2>&1 | f > logs/mc3.log      # mainline: no weights theft
USCHINA_THEFT=1 OUT=mc3_theft.json $PY mc3.py --from mc3.json 2>&1 | f > logs/mc3_theft.log   # theft-on twin
$PY eci_backtest.py mc3.json 2>&1 | f > logs/eci.log
$PY backcast.py 2>&1 | f > docs/results/backcast.md
$PY mc4.py 2>&1 | f > logs/mc4.log
$PY mc_security.py 2>&1 | f > logs/mc_security.log
$PY mc_redteam.py 2>&1 | f > docs/results/mc_redteam.md
$PY mc_rt_decomp.py 2>&1 | f > docs/results/mc_rt_decomp.md
# Trimmed explorer run: VIZ_TRIM=1 on the viz_mc lines skips at-pause security for the public deployment and the theft twin
$PY viz_grid.py 2>&1 | f > logs/viz_grid.log
VIZ_FULL_DEPLOY=public,capAC $PY viz_mc.py 2>&1 | f > logs/viz_mc.log
VIZ_FULL_DEPLOY=public,capAC USCHINA_THEFT=1 $PY viz_mc.py 2>&1 | f > logs/viz_mc_theft.log
$PY build_widget.py 2>&1 | f > logs/build_widget.log
echo PIPELINE DONE
