
### pause 2027.0

| world | variant | k (mo) | lead before | lead at pause end | lead 12 mo after resume | China lag @TED-AI (mo) | gap @US TED-AI (prog-yrs) | China ever ahead |
|---|---|---|---|---|---|---|---|---|
| A instant algos (f=.4, boost) | no pause | 0 | 7 | — | — | 2 | 1.3 | no |
| | training pause, overhang | 6 | 7 | 1 | 6 | 2 | 1.3 | no |
| | training pause, overhang | 12 | 7 | -5 | 5 | 2 | 1.3 | yes |
| | training pause, overhang | 24 | 7 | -17 | 3 | 2 | 1.3 | yes |
| | training pause, no overhang | 6 | 7 | 1 | 4 | 1 | 1.0 | yes |
| | training pause, no overhang | 12 | 7 | -5 | 3 | 1 | 0.5 | yes |
| | training pause, no overhang | 24 | 7 | -17 | -3 | -3 | -4.1 | yes |
| | full stop (research too), overhang | 6 | 7 | 2 | 4 | 2 | 1.3 | no |
| | full stop (research too), overhang | 12 | 7 | -3 | 3 | 2 | 1.3 | yes |
| | full stop (research too), overhang | 24 | 7 | -15 | 3 | 1 | 1.3 | yes |
| B slow algos (f=.4, 6-mo lag) | no pause | 0 | 7 | — | — | 6 | 2.1 | no |
| | training pause, overhang | 6 | 7 | 2 | 7 | 6 | 2.1 | no |
| | training pause, overhang | 12 | 7 | -4 | 7 | 6 | 2.1 | yes |
| | training pause, overhang | 24 | 7 | -16 | 6 | 6 | 2.0 | yes |
| | training pause, no overhang | 6 | 7 | 2 | 5 | 4 | 1.6 | no |
| | training pause, no overhang | 12 | 7 | -4 | 3 | 3 | 1.2 | yes |
| | training pause, no overhang | 24 | 7 | -16 | -2 | 1 | 0.3 | yes |
| | full stop (research too), overhang | 6 | 7 | 2 | 6 | 6 | 2.0 | no |
| | full stop (research too), overhang | 12 | 7 | -4 | 5 | 6 | 2.0 | yes |
| | full stop (research too), overhang | 24 | 7 | -16 | 3 | 5 | 2.0 | yes |
| C PlanA f=.67, no boost | no pause | 0 | 6 | — | — | 2 | 1.3 | no |
| | training pause, overhang | 6 | 6 | 0 | 5 | 2 | 1.3 | yes |
| | training pause, overhang | 12 | 6 | -6 | 5 | 2 | 1.3 | yes |
| | training pause, overhang | 24 | 6 | -18 | 4 | 2 | 1.4 | yes |
| | training pause, no overhang | 6 | 6 | 0 | 3 | 2 | 1.3 | no |
| | training pause, no overhang | 12 | 6 | -6 | 3 | 2 | 1.1 | yes |
| | training pause, no overhang | 24 | 6 | -18 | -0 | 1 | 0.6 | yes |
| | full stop (research too), overhang | 6 | 6 | 1 | 4 | 2 | 1.3 | no |
| | full stop (research too), overhang | 12 | 6 | -4 | 3 | 2 | 1.3 | yes |
| | full stop (research too), overhang | 24 | 6 | -16 | 3 | 1 | 1.2 | yes |
| D distill-led (f=.2, δ=1) | no pause | 0 | 4 | — | — | 4 | 2.0 | no |
| | training pause, overhang | 6 | 4 | -1 | 6 | 4 | 2.0 | yes |
| | training pause, overhang | 12 | 4 | -7 | 6 | 4 | 2.0 | yes |
| | training pause, overhang | 24 | 4 | -19 | 6 | 3 | 2.0 | yes |
| | training pause, no overhang | 6 | 4 | -1 | 3 | 3 | 1.6 | yes |
| | training pause, no overhang | 12 | 4 | -7 | 3 | 3 | 1.2 | yes |
| | training pause, no overhang | 24 | 4 | -19 | 3 | 3 | 1.2 | yes |
| | full stop (research too), overhang | 6 | 4 | -0 | 4 | 4 | 1.9 | yes |
| | full stop (research too), overhang | 12 | 4 | -6 | 3 | 3 | 1.9 | yes |
| | full stop (research too), overhang | 24 | 4 | -18 | 3 | 3 | 1.8 | yes |

### pause 2027.0 + weights stolen at pause start (helpers + teacher)

| world | variant | k (mo) | lead before | lead at pause end | lead 12 mo after resume | China lag @TED-AI (mo) | gap @US TED-AI (prog-yrs) | China ever ahead |
|---|---|---|---|---|---|---|---|---|
| A instant algos (f=.4, boost) | no pause | 0 | 7 | — | — | 2 | 1.3 | no |
| | training pause, overhang | 6 | 7 | 0 | 6 | 2 | 1.3 | no |
| | training pause, overhang | 12 | 7 | -12 | 5 | 2 | 1.3 | yes |
| | training pause, overhang | 24 | 7 | -24 | 3 | 2 | 1.3 | yes |
| | training pause, no overhang | 6 | 7 | 0 | 4 | 1 | 1.0 | yes |
| | training pause, no overhang | 12 | 7 | -12 | 3 | 1 | 0.5 | yes |
| | training pause, no overhang | 24 | 7 | -24 | -3 | -3 | -4.1 | yes |
| | full stop (research too), overhang | 6 | 7 | 0 | 4 | 2 | 1.3 | no |
| | full stop (research too), overhang | 12 | 7 | -12 | 3 | 2 | 1.3 | yes |
| | full stop (research too), overhang | 24 | 7 | -24 | 3 | 1 | 1.3 | yes |
| B slow algos (f=.4, 6-mo lag) | no pause | 0 | 7 | — | — | 6 | 2.1 | no |
| | training pause, overhang | 6 | 7 | 0 | 7 | 6 | 2.1 | no |
| | training pause, overhang | 12 | 7 | -12 | 7 | 6 | 2.1 | yes |
| | training pause, overhang | 24 | 7 | -24 | 6 | 6 | 2.0 | yes |
| | training pause, no overhang | 6 | 7 | 0 | 5 | 4 | 1.6 | no |
| | training pause, no overhang | 12 | 7 | -12 | 3 | 3 | 1.2 | yes |
| | training pause, no overhang | 24 | 7 | -24 | -2 | 1 | 0.3 | yes |
| | full stop (research too), overhang | 6 | 7 | 0 | 6 | 6 | 2.0 | no |
| | full stop (research too), overhang | 12 | 7 | -12 | 4 | 6 | 2.0 | yes |
| | full stop (research too), overhang | 24 | 7 | -24 | 3 | 5 | 2.0 | yes |
| C PlanA f=.67, no boost | no pause | 0 | 6 | — | — | 2 | 1.3 | no |
| | training pause, overhang | 6 | 6 | 0 | 5 | 2 | 1.3 | yes |
| | training pause, overhang | 12 | 6 | -12 | 5 | 2 | 1.3 | yes |
| | training pause, overhang | 24 | 6 | -24 | 4 | 2 | 1.4 | yes |
| | training pause, no overhang | 6 | 6 | 0 | 3 | 2 | 1.3 | yes |
| | training pause, no overhang | 12 | 6 | -12 | 3 | 2 | 1.1 | yes |
| | training pause, no overhang | 24 | 6 | -24 | -0 | 1 | 0.6 | yes |
| | full stop (research too), overhang | 6 | 6 | 0 | 4 | 2 | 1.3 | no |
| | full stop (research too), overhang | 12 | 6 | -12 | 3 | 2 | 1.3 | yes |
| | full stop (research too), overhang | 24 | 6 | -24 | 3 | 1 | 1.2 | yes |
| D distill-led (f=.2, δ=1) | no pause | 0 | 4 | — | — | 4 | 2.0 | no |
| | training pause, overhang | 6 | 4 | -6 | 6 | 4 | 2.0 | yes |
| | training pause, overhang | 12 | 4 | -12 | 6 | 4 | 2.0 | yes |
| | training pause, overhang | 24 | 4 | -24 | 6 | 3 | 1.9 | yes |
| | training pause, no overhang | 6 | 4 | -6 | 3 | 3 | 1.5 | yes |
| | training pause, no overhang | 12 | 4 | -12 | 3 | 3 | 1.2 | yes |
| | training pause, no overhang | 24 | 4 | -24 | 3 | 3 | 1.2 | yes |
| | full stop (research too), overhang | 6 | 4 | -6 | 4 | 4 | 1.9 | yes |
| | full stop (research too), overhang | 12 | 4 | -12 | 3 | 3 | 1.9 | yes |
| | full stop (research too), overhang | 24 | 4 | -24 | 3 | 3 | 1.8 | yes |

### pause at US AC

| world | variant | k (mo) | lead before | lead at pause end | lead 12 mo after resume | China lag @TED-AI (mo) | gap @US TED-AI (prog-yrs) | China ever ahead |
|---|---|---|---|---|---|---|---|---|
| A instant algos (f=.4, boost) | no pause | 0 | 5 | — | — | 2 | 1.3 | no |
| | training pause, overhang | 6 | 5 | -1 | 0 | 2 | 1.3 | yes |
| | training pause, overhang | 12 | 5 | -7 | -0 | 1 | 0.6 | yes |
| | training pause, overhang | 24 | 5 | -19 | -6 | -7 | -10.7 | yes |
| | training pause, no overhang | 6 | 5 | -0 | -0 | 1 | 1.0 | yes |
| | training pause, no overhang | 12 | 5 | -6 | -1 | -0 | -0.3 | yes |
| | training pause, no overhang | 24 | 5 | -18 | -9 | -9 | -12.9 | yes |
| | full stop (research too), overhang | 6 | 5 | 0 | 0 | 1 | 1.1 | no |
| | full stop (research too), overhang | 12 | 5 | -5 | -0 | 0 | 0.4 | yes |
| | full stop (research too), overhang | 24 | 5 | -17 | -2 | -4 | -5.1 | yes |
| B slow algos (f=.4, 6-mo lag) | no pause | 0 | 8 | — | — | 6 | 2.1 | no |
| | training pause, overhang | 6 | 8 | 2 | 5 | 5 | 1.8 | no |
| | training pause, overhang | 12 | 8 | -4 | 4 | 4 | 1.6 | yes |
| | training pause, overhang | 24 | 8 | -16 | -3 | -5 | -5.5 | yes |
| | training pause, no overhang | 6 | 8 | 2 | 4 | 4 | 1.6 | no |
| | training pause, no overhang | 12 | 8 | -4 | 3 | 3 | 1.2 | yes |
| | training pause, no overhang | 24 | 8 | -16 | -6 | -7 | -9.3 | yes |
| | full stop (research too), overhang | 6 | 8 | 2 | 5 | 5 | 1.7 | no |
| | full stop (research too), overhang | 12 | 8 | -4 | 4 | 4 | 1.5 | yes |
| | full stop (research too), overhang | 24 | 8 | -16 | -1 | -3 | -1.8 | yes |
| C PlanA f=.67, no boost | no pause | 0 | 5 | — | — | 2 | 1.3 | no |
| | training pause, overhang | 6 | 5 | 0 | 1 | 2 | 1.4 | no |
| | training pause, overhang | 12 | 5 | -5 | 1 | 2 | 1.4 | yes |
| | training pause, overhang | 24 | 5 | -17 | 1 | 1 | 0.9 | yes |
| | training pause, no overhang | 6 | 5 | 0 | 1 | 2 | 1.2 | no |
| | training pause, no overhang | 12 | 5 | -5 | 1 | 2 | 1.2 | yes |
| | training pause, no overhang | 24 | 5 | -17 | 1 | 1 | 0.5 | yes |
| | full stop (research too), overhang | 6 | 5 | 2 | 1 | 2 | 1.4 | no |
| | full stop (research too), overhang | 12 | 5 | -1 | 1 | 2 | 1.3 | yes |
| | full stop (research too), overhang | 24 | 5 | -13 | 1 | 1 | 0.9 | yes |
| D distill-led (f=.2, δ=1) | no pause | 0 | 7 | — | — | 4 | 2.0 | no |
| | training pause, overhang | 6 | 7 | 2 | 3 | 3 | 1.9 | no |
| | training pause, overhang | 12 | 7 | -3 | 2 | 3 | 1.8 | yes |
| | training pause, overhang | 24 | 7 | -15 | 2 | 2 | 1.2 | yes |
| | training pause, no overhang | 6 | 7 | 2 | 3 | 3 | 1.6 | no |
| | training pause, no overhang | 12 | 7 | -3 | 2 | 3 | 1.3 | yes |
| | training pause, no overhang | 24 | 7 | -15 | 1 | 2 | 0.7 | yes |
| | full stop (research too), overhang | 6 | 7 | 3 | 3 | 3 | 1.6 | no |
| | full stop (research too), overhang | 12 | 7 | -2 | 2 | 3 | 1.5 | yes |
| | full stop (research too), overhang | 24 | 7 | -14 | 2 | 2 | 1.2 | yes |

### pause at US AC + weights stolen at pause start (helpers + teacher)

| world | variant | k (mo) | lead before | lead at pause end | lead 12 mo after resume | China lag @TED-AI (mo) | gap @US TED-AI (prog-yrs) | China ever ahead |
|---|---|---|---|---|---|---|---|---|
| A instant algos (f=.4, boost) | no pause | 0 | 5 | — | — | 2 | 1.2 | no |
| | training pause, overhang | 6 | 5 | -6 | 0 | 1 | 1.2 | yes |
| | training pause, overhang | 12 | 5 | -12 | -0 | 0 | 0.4 | yes |
| | training pause, overhang | 24 | 5 | -24 | -6 | -8 | -11.3 | yes |
| | training pause, no overhang | 6 | 5 | -6 | -0 | 1 | 0.9 | yes |
| | training pause, no overhang | 12 | 5 | -12 | -1 | -1 | -0.6 | yes |
| | training pause, no overhang | 24 | 5 | -24 | -9 | -10 | -13.3 | yes |
| | full stop (research too), overhang | 6 | 5 | -6 | 0 | 1 | 1.0 | yes |
| | full stop (research too), overhang | 12 | 5 | -12 | -0 | 0 | 0.2 | yes |
| | full stop (research too), overhang | 24 | 5 | -24 | -3 | -5 | -6.1 | yes |
| B slow algos (f=.4, 6-mo lag) | no pause | 0 | 8 | — | — | 5 | 1.9 | no |
| | training pause, overhang | 6 | 8 | 0 | 4 | 5 | 1.7 | no |
| | training pause, overhang | 12 | 8 | -12 | 3 | 3 | 1.4 | yes |
| | training pause, overhang | 24 | 8 | -24 | -4 | -6 | -7.2 | yes |
| | training pause, no overhang | 6 | 8 | 0 | 3 | 4 | 1.4 | no |
| | training pause, no overhang | 12 | 8 | -12 | 2 | 3 | 0.9 | yes |
| | training pause, no overhang | 24 | 8 | -24 | -7 | -8 | -10.5 | yes |
| | full stop (research too), overhang | 6 | 8 | 0 | 4 | 4 | 1.6 | no |
| | full stop (research too), overhang | 12 | 8 | -12 | 3 | 3 | 1.3 | yes |
| | full stop (research too), overhang | 24 | 8 | -24 | -2 | -4 | -3.1 | yes |
| C PlanA f=.67, no boost | no pause | 0 | 5 | — | — | 2 | 1.3 | no |
| | training pause, overhang | 6 | 5 | 0 | 1 | 2 | 1.4 | no |
| | training pause, overhang | 12 | 5 | -12 | 1 | 2 | 1.4 | yes |
| | training pause, overhang | 24 | 5 | -24 | 1 | 1 | 0.8 | yes |
| | training pause, no overhang | 6 | 5 | 0 | 1 | 2 | 1.2 | no |
| | training pause, no overhang | 12 | 5 | -12 | 1 | 2 | 1.2 | yes |
| | training pause, no overhang | 24 | 5 | -24 | 1 | 1 | 0.4 | yes |
| | full stop (research too), overhang | 6 | 5 | 0 | 1 | 2 | 1.4 | no |
| | full stop (research too), overhang | 12 | 5 | -12 | 1 | 1 | 1.2 | yes |
| | full stop (research too), overhang | 24 | 5 | -24 | 1 | 1 | 0.8 | yes |
| D distill-led (f=.2, δ=1) | no pause | 0 | 7 | — | — | 3 | 1.8 | no |
| | training pause, overhang | 6 | 7 | 0 | 3 | 3 | 1.7 | no |
| | training pause, overhang | 12 | 7 | -12 | 2 | 3 | 1.8 | yes |
| | training pause, overhang | 24 | 7 | -24 | 2 | 2 | 1.0 | yes |
| | training pause, no overhang | 6 | 7 | 0 | 2 | 3 | 1.5 | no |
| | training pause, no overhang | 12 | 7 | -12 | 2 | 3 | 1.2 | yes |
| | training pause, no overhang | 24 | 7 | -24 | 1 | 1 | 0.5 | yes |
| | full stop (research too), overhang | 6 | 7 | 0 | 3 | 3 | 1.5 | no |
| | full stop (research too), overhang | 12 | 7 | -12 | 2 | 3 | 1.5 | yes |
| | full stop (research too), overhang | 24 | 7 | -24 | 1 | 2 | 1.0 | yes |

Lead = months of US active time (pause excluded); "CN" = China ahead at that moment. "Held" capability (includes stolen model).
