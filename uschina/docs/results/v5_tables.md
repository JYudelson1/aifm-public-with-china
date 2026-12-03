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

- No-policy public lead going forward (NOT constrained; months, median [10, 90]): 2026.9: 6.9 [6.0, 8.4]; 2027.5: 7.1 [5.9, 8.9]; 2028.0: 7.4 [5.5, 9.5]; 2029.0: 7.8 [2.8, 10.9]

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
| no policy | 0% [-0%, 0%] | 0% [0%, 0%] | — | 7 [4, 32] | 2030.5 [2028.2, 2038.7] |
| pause 6 mo in 2027 | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 7 [4, 31] | 2030.5 [2028.2, 2038.7] |
| pause 12 mo in 2027 | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 7 [4, 31] | 2030.6 [2028.4, 2038.7] |
| pause 24 mo in 2027 | 3% [2%, 3%] | 3% [2%, 4%] | +3% [+2%, +3%] | 6 [3, 30] | 2030.7 [2029.1, 2038.7] |
| pause 12 mo in 2027, no overhang | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6 [3, 26] | 2031.4 [2028.9, 2039.3] |
| pause 6 mo at US AC | 0% [0%, 1%] | 0% [0%, 1%] | +0% [+0%, +1%] | 7 [3, 31] | 2030.7 [2028.5, 2038.8] |
| pause 12 mo at US AC | 5% [4%, 6%] | 5% [4%, 6%] | +5% [+4%, +6%] | 6 [2, 30] | 2031.0 [2028.9, 2038.9] |
| pause 24 mo at US AC | 23% [21%, 24%] | 24% [22%, 26%] | +23% [+21%, +24%] | 5 [-9, 28] | 2031.7 [2029.8, 2039.3] |
| pause 12 mo at US AC, no overhang | 5% [4%, 6%] | 5% [4%, 6%] | +5% [+4%, +6%] | 6 [2, 27] | 2031.3 [2029.0, 2039.2] |
| pause 6 mo from Jul 2027 | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 7 [4, 31] | 2030.6 [2028.3, 2038.7] |
| pause 12 mo from Jul 2027 | 1% [1%, 2%] | 1% [1%, 2%] | +1% [+1%, +2%] | 7 [3, 31] | 2030.6 [2028.6, 2038.7] |
| pause 24 mo from Jul 2027 | 7% [7%, 8%] | 8% [7%, 9%] | +7% [+6%, +8%] | 6 [2, 30] | 2030.8 [2029.5, 2038.7] |
| pause 6 mo from Jan 2028 | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 7 [4, 31] | 2030.6 [2028.5, 2038.7] |
| pause 12 mo from Jan 2028 | 2% [1%, 2%] | 2% [1%, 2%] | +2% [+1%, +2%] | 7 [3, 31] | 2030.7 [2029.0, 2038.7] |
| pause 24 mo from Jan 2028 | 8% [7%, 9%] | 9% [8%, 10%] | +8% [+7%, +9%] | 6 [2, 30] | 2031.0 [2030.0, 2038.7] |
| R&D ≤ 25% | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6 [3, 23] | 2031.5 [2028.6, 2039.7] |
| R&D ≤ 10% | 6% [5%, 7%] | 6% [5%, 7%] | +6% [+5%, +7%] | 5 [1, 16] | 2032.6 [2029.2, 2040.8] |
| counter-distillation (90% data cut) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 8 [4, 38] | 2030.5 [2028.2, 2038.7] |
| restricted deployment (+6 mo) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 11 [5, 34] | 2030.5 [2028.2, 2038.7] |
| algo leak closed (f=0) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 16 [4, 62] | 2030.5 [2028.2, 2038.7] |
| full security (f=0, 90% cut, +6 mo) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 23 [10, 74] | 2030.5 [2028.2, 2038.7] |
| full security + pause 24 mo at AC | 4% [3%, 5%] | 4% [3%, 5%] | +4% [+3%, +5%] | 16 [6, 66] | 2031.7 [2029.8, 2039.3] |
| full security + R&D ≤ 10% | 1% [1%, 2%] | 1% [1%, 2%] | +1% [+1%, +2%] | 14 [9, 44] | 2032.6 [2029.2, 2040.8] |

## China's ECI slope: last year vs a 12-month US pause in 2027

Model ECI uses the AIFM's own mapping (15 ECI points/yr for the US at mid-2026, old Epoch method). Median [10, 90] across worlds.

| | China ECI pts/yr | US ECI pts/yr | China ÷ US (same worlds) |
|---|---|---|---|
| model, last year (2025.9→2026.9; in-sample) | 14.1 [13.1, 14.9] | 14.9 [14.8, 15.0] | 0.95 [0.88, 1.00] (vs US 2026) |
| model, 2027 with no US policy | 14.5 [13.6, 17.8] | 15.5 [14.5, 27.5] | 0.97 [0.91, 1.20] (vs US 2026) |
| model, 2027 during a 12-month US training pause | 10.1 [8.4, 12.2] | 0.2 [0.2, 0.2] | 0.68 [0.56, 0.82] (vs US 2026) |
| model, 2027 during a 12-month pause, no chip overhang | 10.0 [8.3, 12.0] | 0.2 [0.2, 0.2] | 0.67 [0.56, 0.81] (vs US 2026) |
| model, 2028 (year after that pause ends) | 18.0 [15.4, 28.9] | 30.0 [26.9, 82.5] | 1.21 [1.03, 1.95] (vs US 2026) |
| model, 2028 with no US policy | 14.2 [12.6, 27.5] | 15.8 [13.3, 56.5] | 0.95 [0.85, 1.84] (vs US 2026) |

China's 2027 slope during the pause as a share of its no-policy 2027 slope (paired): 0.68 [0.53, 0.81].

## Mainline levers, nothing above AC deployed (mc4)

| scenario | P(China first) | weighted | Δ vs A (paired) | China lag at TED-AI, mo [10, 90] | US TED-AI | China TED-AI |
|---|---|---|---|---|---|---|
| A mainline (deploy cap AC), no policy | 0% [-0%, 0%] | 0% [0%, 0%] | — | 13 [5, 64] | 2030.5 [2028.2, 2038.7] | 2031.4 [2028.7, 2039.9] |
| B harden from 2027 | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 25 [12, 89] | 2030.6 [2028.2, 2038.8] | 2032.0 [2029.2, 2040.0] |
| C harden + training pause during ramp | 3% [2%, 4%] | 3% [2%, 4%] | +3% [+2%, +4%] | 23 [9, 89] | 2030.8 [2029.1, 2038.8] | 2032.2 [2029.8, 2040.0] |
| D harden + full R&D pause during ramp | 3% [2%, 3%] | 3% [2%, 4%] | +3% [+2%, +3%] | 22 [9, 88] | 2031.2 [2029.3, 2038.9] | 2032.4 [2030.1, 2040.1] |
| E lead-burn pause at AC (no hardening) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 10 [4, 58] | 2031.1 [2028.5, 2039.5] | 2031.8 [2028.9, 2040.2] |
| F harden + lead-burn pause at AC | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 19 [8, 80] | 2031.7 [2028.7, 2039.8] | 2032.7 [2029.5, 2040.5] |
| G harden + training pause + lead-burn at AC | 3% [2%, 4%] | 3% [3%, 4%] | +3% [+2%, +4%] | 19 [8, 79] | 2031.6 [2029.1, 2039.8] | 2032.6 [2029.8, 2040.5] |
| H harden + full pause + lead-burn at AC | 3% [2%, 4%] | 3% [2%, 4%] | +3% [+2%, +3%] | 18 [7, 79] | 2031.9 [2029.4, 2039.8] | 2032.8 [2030.1, 2040.5] |
| F6 harden + lead-burn at AC, keep 6 mo | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 21 [11, 81] | 2031.3 [2028.4, 2039.8] | 2032.4 [2029.3, 2040.5] |
| F0 harden + lead-burn at AC, keep 0 mo | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 17 [3, 78] | 2032.2 [2029.1, 2039.8] | 2032.9 [2029.6, 2040.5] |

## Which part of security does the work? (one component at a time, same worlds)

Each row switches on ONE part of the hardening package (others neutral), using each world's own draws. "China TED-AI delay" and "US TED-AI delay" are paired medians vs no security, in months.


**Nothing above AC deployed (mainline)**

| variant | P(China first) | weighted | Δ vs no security (paired) | China TED-AI delay, mo [10, 90] | US TED-AI delay, mo | mean thefts |
|---|---|---|---|---|---|---|
| no security | 0% [-0%, 0%] | 0% [0%, 0%] | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.00 |
| full package | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 9.0 [0.0, 35.9] | 0.5 [0.0, 1.7] | 0.00 |
| algorithm-leak cut only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 2.0 [0.0, 35.0] | 0.0 [0.0, 0.0] | 0.00 |
| extra implementation delay only | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 3.1 [-0.5, 8.6] | 0.0 [0.0, 0.0] | 0.00 |
| distillation quality only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 0.5] | 0.0 [0.0, 0.0] | 0.00 |
| harvested-data cut only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 0.2] | 0.0 [0.0, 0.0] | 0.00 |
| weights protection only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.00 |
| cost only (no benefits) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.2 [0.0, 1.1] | 0.5 [0.0, 1.7] | 0.00 |
| full package minus algorithm-leak cut | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 3.8 [0.0, 9.4] | 0.5 [0.0, 1.7] | 0.00 |
| full package without its cost | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 8.5 [0.0, 35.7] | 0.0 [0.0, 0.0] | 0.00 |

**Frontier publicly deployed**

| variant | P(China first) | weighted | Δ vs no security (paired) | China TED-AI delay, mo [10, 90] | US TED-AI delay, mo | mean thefts |
|---|---|---|---|---|---|---|
| no security | 0% [-0%, 0%] | 0% [0%, 0%] | — | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.00 |
| full package | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6.4 [0.4, 28.3] | 0.5 [0.0, 1.7] | 0.00 |
| algorithm-leak cut only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.5 [0.0, 12.5] | 0.0 [0.0, 0.0] | 0.00 |
| extra implementation delay only | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.4 [-0.2, 3.8] | 0.0 [0.0, 0.0] | 0.00 |
| distillation quality only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.6 [0.0, 6.7] | 0.0 [0.0, 0.0] | 0.00 |
| harvested-data cut only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.4 [0.0, 3.5] | 0.0 [0.0, 0.0] | 0.00 |
| weights protection only | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.00 |
| cost only (no benefits) | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 0.4 [0.0, 1.4] | 0.5 [0.0, 1.7] | 0.00 |
| full package minus algorithm-leak cut | 0% [0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 4.1 [0.4, 11.3] | 0.5 [0.0, 1.7] | 0.00 |
| full package without its cost | 0% [-0%, 0%] | 0% [0%, 0%] | +0% [+0%, +0%] | 6.0 [0.1, 28.0] | 0.0 [0.0, 0.0] | 0.00 |
