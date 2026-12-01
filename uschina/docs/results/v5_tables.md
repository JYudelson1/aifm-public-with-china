# v5 results tables

All probabilities: unweighted, with a Wilson 90% interval, then ECI-backtest-weighted, with a bootstrap 90% interval. Intervals are Monte Carlo sampling error only.

## Calibration (history matching, 2024.0 → 2026.9)

- Draws: 3000; accepted: **2068**; rejected: {'calibration rejected': 91, 'AC out of range': 632, 'aifm': 209}. Median tries per accepted world: 12.
- Observed public-vs-public lead (Epoch ECI, Nov 2026 data): window 1 (2024.5–2025.75) mean **5.0 mo**; window 2 (2026.0–2026.9) mean **7.4 mo**; tolerance ±1.5 mo each.
- Per checkpoint, observed vs accepted worlds (median [10, 90]):

| checkpoint | observed | model (public basis) |
|---|---|---|
| 2024.50 | 5.2 | 5.2 [4.3, 6.3] |
| 2024.75 | 4.9 | 5.7 [4.8, 6.3] |
| 2025.00 | 4.3 | 5.9 [5.1, 6.4] |
| 2025.25 | 3.5 | 6.1 [5.3, 6.6] |
| 2025.50 | 6.5 | 6.2 [5.6, 6.8] |
| 2025.75 | 5.6 | 6.4 [5.8, 7.2] |
| 2026.00 | 8.5 | 6.6 [5.9, 7.6] |
| 2026.25 | 7.8 | 6.7 [6.0, 7.9] |
| 2026.50 | 6.7 | 6.9 [6.1, 8.1] |
| 2026.75 | 6.9 | 6.9 [6.1, 8.4] |
| 2026.90 | 7.1 | 6.9 [6.0, 8.4] |

- No-policy public lead going forward (NOT constrained; months, median [10, 90]): 2026.9: 6.9 [6.0, 8.4]; 2027.5: 6.9 [4.2, 8.8]; 2028.0: 6.9 [1.9, 9.3]; 2029.0: 6.8 [0.8, 10.4]

**Prior → posterior** (10/50/90):

| parameter | prior | posterior |
|---|---|---|
| distillation share S0 | [0.329, 0.448, 0.568] | [0.351, 0.484, 0.58] |
| algorithm leak f | [0.096, 0.505, 0.902] | [0.131, 0.471, 0.835] |
| algorithm lag (yr) | [0.199, 0.333, 0.467] | [0.201, 0.336, 0.47] |
| distillation access lag (yr) | [0.099, 0.168, 0.233] | [0.1, 0.165, 0.232] |
| US deploy lag (yr) | [0.026, 0.127, 0.223] | [0.029, 0.14, 0.227] |
| China compute share 2026 | [0.024, 0.059, 0.146] | [0.044, 0.099, 0.192] |
| China share trend (OOM/yr) | [-0.109, -0.061, -0.012] | [-0.111, -0.069, -0.016] |
| gap in 2024.0 (mo) | [2.964, 6.915, 10.933] | [2.251, 3.523, 6.048] |
| capacity-gap scale G | 30% ∞ | 46% ∞ |

ECI-backtest weights over these worlds: effective sample size 1746 of 2068.

## Policies, everything publicly deployed (mc3)

| policy | P(China first to TED-AI) | weighted | Δ vs no policy (paired) | China lag at TED-AI, mo [10, 90] | US TED-AI |
|---|---|---|---|---|---|
| no policy | 0% [-0%, 0%] | 0% [0%, 0%] | — | 5 [2, 14] | 2030.5 [2028.2, 2038.7] |
| pause 6 mo in 2027 | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 5 [2, 14] | 2030.5 [2028.2, 2038.7] |
| pause 12 mo in 2027 | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 5 [2, 14] | 2030.6 [2028.4, 2038.7] |
| pause 24 mo in 2027 | 3% [2%, 3%] | 3% [2%, 4%] | +3% [+2%, +3%] | 5 [1, 14] | 2030.7 [2029.1, 2038.7] |
| pause 12 mo in 2027, no overhang | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 5 [2, 12] | 2031.4 [2028.9, 2039.3] |
| pause 6 mo at US AC | 1% [1%, 1%] | 1% [1%, 1%] | +1% [+1%, +1%] | 5 [1, 14] | 2030.7 [2028.5, 2038.8] |
| pause 12 mo at US AC | 7% [6%, 8%] | 8% [7%, 9%] | +7% [+6%, +8%] | 4 [0, 13] | 2031.0 [2028.9, 2038.9] |
| pause 24 mo at US AC | 26% [25%, 28%] | 28% [26%, 29%] | +26% [+25%, +28%] | 4 [-10, 12] | 2031.7 [2029.8, 2039.3] |
| pause 12 mo at US AC, no overhang | 7% [7%, 8%] | 8% [7%, 9%] | +7% [+7%, +8%] | 4 [0, 12] | 2031.3 [2029.0, 2039.2] |
| R&D ≤ 25% | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 5 [2, 12] | 2031.5 [2028.6, 2039.7] |
| R&D ≤ 10% | 6% [6%, 7%] | 7% [6%, 8%] | +6% [+6%, +7%] | 4 [0, 9] | 2032.6 [2029.2, 2040.8] |
| counter-distillation (90% data cut) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 5 [2, 16] | 2030.5 [2028.2, 2038.7] |
| restricted deployment (+6 mo) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 7 [2, 17] | 2030.5 [2028.2, 2038.7] |
| algo leak closed (f=0) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6 [2, 24] | 2030.5 [2028.2, 2038.7] |
| full security (f=0, 90% cut, +6 mo) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 23 [10, 74] | 2030.5 [2028.2, 2038.7] |
| full security + pause 24 mo at AC | 4% [3%, 5%] | 4% [3%, 5%] | +4% [+3%, +5%] | 16 [6, 66] | 2031.7 [2029.8, 2039.3] |
| full security + R&D ≤ 10% | 1% [1%, 2%] | 1% [1%, 2%] | +1% [+1%, +2%] | 14 [9, 44] | 2032.6 [2029.2, 2040.8] |

## China's ECI slope: last year vs a 12-month US pause in 2027

Model ECI uses the AIFM's own mapping (15 ECI points/yr for the US at mid-2026, old Epoch method). Median [10, 90] across worlds.

| | China ECI pts/yr | US ECI pts/yr | China ÷ US (same worlds) |
|---|---|---|---|
| model, last year (2025.9→2026.9; in-sample) | 14.1 [13.1, 14.9] | 14.9 [14.8, 15.0] | 0.95 [0.88, 1.00] (vs US 2026) |
| model, 2027 with no US policy | 14.8 [13.6, 23.6] | 15.5 [14.5, 27.0] | 0.99 [0.91, 1.59] (vs US 2026) |
| model, 2027 during a 12-month US training pause | 10.5 [8.6, 13.4] | 0.2 [0.2, 0.2] | 0.71 [0.57, 0.90] (vs US 2026) |
| model, 2027 during a 12-month pause, no chip overhang | 10.4 [8.4, 13.3] | 0.2 [0.2, 0.2] | 0.70 [0.57, 0.89] (vs US 2026) |
| model, 2028 (year after that pause ends) | 18.3 [14.8, 33.6] | 29.9 [26.9, 75.5] | 1.23 [0.99, 2.29] (vs US 2026) |
| model, 2028 with no US policy | 14.3 [10.6, 31.8] | 15.7 [13.3, 49.5] | 0.96 [0.72, 2.14] (vs US 2026) |

China's 2027 slope during the pause as a share of its no-policy 2027 slope (paired): 0.67 [0.49, 0.81].

## Mainline levers, nothing above AC deployed (mc4)

| scenario | P(China first) | weighted | Δ vs A (paired) | China lag at TED-AI, mo [10, 90] | US TED-AI | China TED-AI |
|---|---|---|---|---|---|---|
| A mainline (deploy cap AC), no policy | 0% [-0%, 0%] | 0% [0%, 0%] | — | 7 [2, 24] | 2030.5 [2028.2, 2038.7] | 2031.2 [2028.6, 2039.4] |
| B harden from 2027 | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 19 [6, 60] | 2030.6 [2028.2, 2038.8] | 2032.1 [2029.0, 2040.5] |
| C harden + training pause during ramp | 3% [2%, 4%] | 3% [3%, 4%] | +3% [+2%, +4%] | 18 [4, 58] | 2030.8 [2029.1, 2038.8] | 2032.2 [2029.7, 2040.6] |
| D harden + full R&D pause during ramp | 3% [2%, 4%] | 3% [3%, 4%] | +3% [+2%, +4%] | 17 [5, 58] | 2031.2 [2029.3, 2038.9] | 2032.5 [2030.0, 2040.6] |
| E lead-burn pause at AC (no hardening) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6 [2, 22] | 2030.9 [2028.4, 2039.0] | 2031.5 [2028.8, 2039.6] |
| F harden + lead-burn pause at AC | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 16 [5, 54] | 2031.6 [2028.6, 2039.6] | 2032.8 [2029.3, 2040.7] |
| G harden + training pause + lead-burn at AC | 3% [3%, 4%] | 3% [3%, 4%] | +3% [+2%, +4%] | 16 [4, 55] | 2031.6 [2029.1, 2039.6] | 2032.8 [2029.8, 2040.7] |
| H harden + full pause + lead-burn at AC | 3% [2%, 4%] | 3% [3%, 4%] | +3% [+2%, +4%] | 15 [4, 53] | 2031.8 [2029.4, 2039.7] | 2032.9 [2030.1, 2040.8] |
| F6 harden + lead-burn at AC, keep 6 mo | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 17 [6, 55] | 2031.3 [2028.3, 2039.5] | 2032.5 [2029.1, 2040.7] |
| F0 harden + lead-burn at AC, keep 0 mo | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 14 [3, 54] | 2031.9 [2028.9, 2039.6] | 2033.0 [2029.4, 2040.7] |

## Which part of security does the work? (one component at a time, same worlds)

Each row switches on ONE part of the hardening package (others neutral), using each world's own draws. "China TED-AI delay" and "US TED-AI delay" are paired medians vs no security, in months.


**Nothing above AC deployed (mainline)**

| variant | P(China first) | weighted | Δ vs no security (paired) | China TED-AI delay, mo [10, 90] | US TED-AI delay, mo | mean thefts |
|---|---|---|---|---|---|---|
| no security | 0% [-0%, 0%] | 0% [0%, 0%] | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 2.46 |
| full package | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 10.6 [0.0, 42.6] | 0.5 [0.0, 1.7] | 0.90 |
| algorithm-leak cut only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 8.3] | 0.0 [0.0, 0.0] | 2.55 |
| extra implementation delay only | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 6.7] | 0.0 [0.0, 0.0] | 2.54 |
| distillation quality only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] | 2.46 |
| harvested-data cut only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] | 2.46 |
| weights protection only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 24.5] | 0.0 [0.0, 0.0] | 0.81 |
| cost only (no benefits) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 1.2] | 0.5 [0.0, 1.7] | 2.47 |
| full package minus algorithm-leak cut | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6.8 [0.0, 26.0] | 0.5 [0.0, 1.7] | 0.84 |
| full package without its cost | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 10.0 [0.0, 42.4] | 0.0 [0.0, 0.0] | 0.90 |

**Frontier publicly deployed**

| variant | P(China first) | weighted | Δ vs no security (paired) | China TED-AI delay, mo [10, 90] | US TED-AI delay, mo | mean thefts |
|---|---|---|---|---|---|---|
| no security | 0% [-0%, 0%] | 0% [0%, 0%] | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 2.31 |
| full package | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 5.9 [0.1, 29.4] | 0.5 [0.0, 1.7] | 0.80 |
| algorithm-leak cut only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 2.6] | 0.0 [0.0, 0.0] | 2.34 |
| extra implementation delay only | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 2.0] | 0.0 [0.0, 0.0] | 2.33 |
| distillation quality only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.1 [0.0, 2.4] | 0.0 [0.0, 0.0] | 2.34 |
| harvested-data cut only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 1.3] | 0.0 [0.0, 0.0] | 2.33 |
| weights protection only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 11.4] | 0.0 [0.0, 0.0] | 0.72 |
| cost only (no benefits) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.1 [0.0, 1.8] | 0.5 [0.0, 1.7] | 2.33 |
| full package minus algorithm-leak cut | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 4.4 [0.1, 19.3] | 0.5 [0.0, 1.7] | 0.77 |
| full package without its cost | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 5.3 [0.0, 28.3] | 0.0 [0.0, 0.0] | 0.80 |
