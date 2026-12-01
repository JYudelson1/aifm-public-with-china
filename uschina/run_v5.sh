#!/bin/bash
# Full rerun after the review fixes: boost off, weights theft, history-matched calibration from 2024, ECI weights,
# security decomposition, fast simulator.
set -e
PY=${PY:-../.venv/bin/python}
f() { grep -v "^INFO\|WARN" ; }
$PY mc3.py 200 2>&1 | f > logs/mc3.log
$PY eci_backtest.py mc3.json 2>&1 | f > logs/eci.log
$PY backcast.py 2>&1 | f > docs/results/backcast.md
$PY mc4.py 2>&1 | f > logs/mc4.log
$PY mc_security.py 2>&1 | f > logs/mc_security.log
$PY mc_redteam.py 2>&1 | f > docs/results/mc_redteam.md
$PY mc_rt_decomp.py 2>&1 | f > docs/results/mc_rt_decomp.md
$PY viz_grid.py 2>&1 | f > logs/viz_grid.log
$PY viz_mc.py 2>&1 | f > logs/viz_mc.log
$PY build_widget.py 2>&1 | f > logs/build_widget.log
echo PIPELINE DONE
