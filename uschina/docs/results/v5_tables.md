# v5 results tables

All probabilities: unweighted, with a Wilson 90% interval, then ECI-backtest-weighted, with a bootstrap 90% interval. Intervals are Monte Carlo sampling error only.

## Calibration (history matching, 2024.0 → 2026.9)

- Draws: 200; accepted: **139**; rejected: {'calibration rejected': 8, 'AC out of range': 41, 'aifm': 12}. Median tries per accepted world: 13.
- Observed public-vs-public lead (Epoch ECI, Nov 2026 data): window 1 (2024.5–2025.75) mean **5.0 mo**; window 2 (2026.0–2026.9) mean **7.4 mo**; tolerance ±1.5 mo each.
- Per checkpoint, observed vs accepted worlds (median [10, 90]):

| checkpoint | observed | model (public basis) |
|---|---|---|
| 2024.50 | 5.2 | 5.2 [4.3, 6.1] |
| 2024.75 | 4.9 | 5.7 [4.8, 6.2] |
| 2025.00 | 4.3 | 5.8 [5.2, 6.4] |
| 2025.25 | 3.5 | 6.0 [5.4, 6.6] |
| 2025.50 | 6.5 | 6.2 [5.7, 6.8] |
| 2025.75 | 5.6 | 6.4 [5.9, 7.1] |
| 2026.00 | 8.5 | 6.7 [6.1, 7.4] |
| 2026.25 | 7.8 | 6.8 [6.1, 7.7] |
| 2026.50 | 6.7 | 6.9 [6.1, 7.9] |
| 2026.75 | 6.9 | 7.0 [6.1, 8.1] |
| 2026.90 | 7.1 | 7.0 [6.1, 8.1] |

- No-policy public lead going forward (NOT constrained; months, median [10, 90]): 2026.9: 7.0 [6.1, 8.1]; 2027.5: 7.0 [1.9, 8.6]; 2028.0: 6.6 [1.3, 9.2]; 2029.0: 6.0 [-0.0, 10.4]

**Prior → posterior** (10/50/90):

| parameter | prior | posterior |
|---|---|---|
| distillation share S0 | [0.329, 0.448, 0.568] | [0.353, 0.495, 0.585] |
| algorithm leak f | [0.096, 0.505, 0.902] | [0.107, 0.456, 0.849] |
| algorithm lag (yr) | [0.199, 0.333, 0.467] | [0.197, 0.322, 0.462] |
| distillation access lag (yr) | [0.099, 0.168, 0.233] | [0.099, 0.144, 0.221] |
| US deploy lag (yr) | [0.026, 0.127, 0.223] | [0.024, 0.125, 0.226] |
| China compute share 2026 | [0.024, 0.059, 0.146] | [0.044, 0.097, 0.19] |
| China share trend (OOM/yr) | [-0.109, -0.061, -0.012] | [-0.109, -0.064, -0.017] |
| gap in 2024.0 (mo) | [2.964, 6.915, 10.933] | [2.22, 3.51, 5.701] |
| capacity-gap scale G | 30% ∞ | 44% ∞ |

ECI-backtest weights over these worlds: effective sample size 118 of 139.

## Policies, everything publicly deployed (mc3)

| policy | P(China first to TED-AI) | weighted | Δ vs no policy (paired) | China lag at TED-AI, mo [10, 90] | US TED-AI |
|---|---|---|---|---|---|
| no policy | 0% [-0%, 2%] | 0% [0%, 0%] | — | 5 [1, 12] | 2030.2 [2028.1, 2038.6] |
| pause 6 mo in 2027 | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 5 [1, 12] | 2030.3 [2028.2, 2038.6] |
| pause 12 mo in 2027 | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 5 [2, 12] | 2030.3 [2028.4, 2038.6] |
| pause 24 mo in 2027 | 4% [2%, 7%] | 5% [2%, 9%] | +4% [+1%, +6%] | 5 [1, 12] | 2030.6 [2029.1, 2038.6] |
| pause 12 mo in 2027, no overhang | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 5 [2, 13] | 2031.2 [2028.8, 2039.0] |
| pause 6 mo at US AC | 3% [1%, 6%] | 3% [1%, 6%] | +3% [+1%, +6%] | 5 [1, 12] | 2030.5 [2028.4, 2038.6] |
| pause 12 mo at US AC | 10% [7%, 15%] | 10% [5%, 15%] | +10% [+6%, +14%] | 4 [0, 12] | 2030.7 [2028.8, 2038.6] |
| pause 24 mo at US AC | 29% [24%, 36%] | 31% [24%, 38%] | +29% [+23%, +36%] | 3 [-12, 11] | 2031.5 [2029.8, 2038.8] |
| pause 12 mo at US AC, no overhang | 9% [6%, 14%] | 9% [5%, 14%] | +9% [+6%, +14%] | 5 [0, 14] | 2031.1 [2028.9, 2039.0] |
| R&D ≤ 25% | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 5 [1, 13] | 2031.3 [2028.5, 2039.4] |
| R&D ≤ 10% | 6% [4%, 11%] | 6% [3%, 10%] | +6% [+4%, +10%] | 4 [0, 9] | 2032.6 [2029.1, 2041.0] |
| counter-distillation (90% data cut) | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 5 [1, 14] | 2030.2 [2028.1, 2038.6] |
| restricted deployment (+6 mo) | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6 [1, 15] | 2030.2 [2028.1, 2038.6] |
| algo leak closed (f=0) | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6 [1, 27] | 2030.2 [2028.1, 2038.6] |
| full security (f=0, 90% cut, +6 mo) | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 25 [10, 73] | 2030.2 [2028.1, 2038.6] |
| full security + pause 24 mo at AC | 1% [0%, 4%] | 1% [0%, 3%] | +1% [+0%, +4%] | 17 [6, 70] | 2031.5 [2029.8, 2038.8] |
| full security + R&D ≤ 10% | 1% [0%, 3%] | 1% [0%, 2%] | +1% [+0%, +2%] | 16 [9, 46] | 2032.6 [2029.1, 2041.0] |

## China's ECI slope: last year vs a 12-month US pause in 2027

Model ECI uses the AIFM's own mapping (15 ECI points/yr for the US at mid-2026, old Epoch method). Median [10, 90] across worlds.

| | China ECI pts/yr | US ECI pts/yr | China ÷ US (same worlds) |
|---|---|---|---|
| model, last year (2025.9→2026.9; in-sample) | 14.1 [13.0, 15.0] | 14.9 [14.7, 15.0] | 0.94 [0.89, 1.00] (vs US 2026) |
| model, 2027 with no US policy | 15.1 [13.6, 24.9] | 15.8 [14.5, 28.7] | 1.02 [0.91, 1.66] (vs US 2026) |
| model, 2027 during a 12-month US training pause | 10.9 [8.5, 13.8] | 0.2 [0.2, 0.2] | 0.73 [0.58, 0.93] (vs US 2026) |
| model, 2027 during a 12-month pause, no chip overhang | 10.6 [8.5, 13.7] | 0.2 [0.2, 0.2] | 0.72 [0.58, 0.92] (vs US 2026) |
| model, 2028 (year after that pause ends) | 17.9 [14.9, 35.9] | 30.1 [27.0, 71.0] | 1.20 [1.01, 2.42] (vs US 2026) |
| model, 2028 with no US policy | 14.1 [10.3, 39.4] | 15.8 [13.5, 43.5] | 0.95 [0.69, 2.68] (vs US 2026) |

China's 2027 slope during the pause as a share of its no-policy 2027 slope (paired): 0.68 [0.47, 0.82].

## Mainline levers, nothing above AC deployed (mc4)

| scenario | P(China first) | weighted | Δ vs A (paired) | China lag at TED-AI, mo [10, 90] | US TED-AI | China TED-AI |
|---|---|---|---|---|---|---|
| A mainline (deploy cap AC), no policy | 0% [-0%, 2%] | 0% [0%, 0%] | — | 6 [1, 19] | 2030.2 [2028.1, 2038.6] | 2030.9 [2028.6, 2038.5] |
| B harden from 2027 | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 18 [6, 60] | 2030.3 [2028.1, 2038.6] | 2031.6 [2028.9, 2040.6] |
| C harden + training pause during ramp | 3% [1%, 6%] | 4% [1%, 8%] | +3% [+1%, +6%] | 17 [5, 59] | 2030.7 [2029.0, 2038.7] | 2031.8 [2029.6, 2040.6] |
| D harden + full R&D pause during ramp | 4% [2%, 7%] | 4% [1%, 8%] | +4% [+1%, +6%] | 15 [5, 57] | 2031.0 [2029.2, 2038.7] | 2032.1 [2029.9, 2040.6] |
| E lead-burn pause at AC (no hardening) | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6 [1, 17] | 2030.7 [2028.3, 2038.6] | 2031.0 [2028.7, 2038.4] |
| F harden + lead-burn pause at AC | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 14 [4, 56] | 2031.4 [2028.5, 2038.9] | 2032.3 [2029.0, 2040.6] |
| G harden + training pause + lead-burn at AC | 3% [1%, 6%] | 4% [1%, 8%] | +3% [+1%, +5%] | 14 [4, 55] | 2031.1 [2029.0, 2039.0] | 2032.3 [2029.6, 2040.6] |
| H harden + full pause + lead-burn at AC | 4% [2%, 7%] | 4% [1%, 8%] | +4% [+1%, +6%] | 14 [4, 54] | 2031.3 [2029.3, 2038.9] | 2032.4 [2029.9, 2040.7] |
| F6 harden + lead-burn at AC, keep 6 mo | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 16 [4, 56] | 2031.0 [2028.3, 2038.9] | 2032.0 [2028.9, 2040.6] |
| F0 harden + lead-burn at AC, keep 0 mo | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 11 [2, 56] | 2031.7 [2028.7, 2039.0] | 2032.5 [2029.0, 2040.6] |

## Which part of security does the work? (one component at a time, same worlds)

Each row switches on ONE part of the hardening package (others neutral), using each world's own draws. "China TED-AI delay" and "US TED-AI delay" are paired medians vs no security, in months.


**Nothing above AC deployed (mainline)**

| variant | P(China first) | weighted | Δ vs no security (paired) | China TED-AI delay, mo [10, 90] | US TED-AI delay, mo | mean thefts |
|---|---|---|---|---|---|---|
| no security | 0% [-0%, 2%] | 0% [0%, 0%] | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 2.59 |
| full package | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 10.4 [0.0, 38.7] | 0.5 [0.1, 1.6] | 1.07 |
| algorithm-leak cut only | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 8.9] | 0.0 [0.0, 0.0] | 2.66 |
| extra implementation delay only | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 6.0] | 0.0 [0.0, 0.0] | 2.66 |
| distillation quality only | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 0.1] | 0.0 [0.0, 0.0] | 2.59 |
| harvested-data cut only | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 2.59 |
| weights protection only | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 29.0] | 0.0 [0.0, 0.0] | 0.96 |
| cost only (no benefits) | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 1.0] | 0.5 [0.1, 1.6] | 2.60 |
| full package minus algorithm-leak cut | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6.2 [0.0, 30.7] | 0.5 [0.1, 1.6] | 1.01 |
| full package without its cost | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 10.4 [0.0, 38.7] | 0.0 [0.0, 0.0] | 1.07 |

**Frontier publicly deployed**

| variant | P(China first) | weighted | Δ vs no security (paired) | China TED-AI delay, mo [10, 90] | US TED-AI delay, mo | mean thefts |
|---|---|---|---|---|---|---|
| no security | 0% [-0%, 2%] | 0% [0%, 0%] | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 2.48 |
| full package | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6.6 [0.0, 31.0] | 0.5 [0.1, 1.6] | 0.93 |
| algorithm-leak cut only | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 3.3] | 0.0 [0.0, 0.0] | 2.50 |
| extra implementation delay only | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 1.8] | 0.0 [0.0, 0.0] | 2.51 |
| distillation quality only | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.1 [0.0, 1.9] | 0.0 [0.0, 0.0] | 2.51 |
| harvested-data cut only | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 1.0] | 0.0 [0.0, 0.0] | 2.50 |
| weights protection only | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 11.4] | 0.0 [0.0, 0.0] | 0.86 |
| cost only (no benefits) | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.1 [0.0, 1.6] | 0.5 [0.1, 1.6] | 2.50 |
| full package minus algorithm-leak cut | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 4.2 [0.0, 19.2] | 0.5 [0.1, 1.6] | 0.90 |
| full package without its cost | 0% [-0%, 2%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6.2 [0.0, 29.8] | 0.0 [0.0, 0.0] | 0.91 |
