# Grading the Wyrtki-CSLIM real-time forecast of the 2026 El Niño

**Result (2026-11-30): HIT.** In April 2026 the University of Hawaiʻi Sea Level Center's Wyrtki-CSLIM model
forecast a strong El Niño, "more than 2 °C warmer than normal" by the end of 2026. It made that call from the
March 2026 ocean state, when the monthly Niño-3.4 index stood at +0.03 °C. The index passed +2 °C in July
(OISST) or August (ERSSTv5) and reached +2.68 °C (ERSSTv5) and +3.25 °C (OISST) in October. The June
update, made from the April state, said "up to 3 °C". October is within 0.32 °C of that on both datasets
(CONSISTENT).

## The forecast

Wang, Y., Widlansky, M. J., Stuecker, M. F., Zhao, S. & Jin, F.-F. (2026). *ENSO Predictability From Combined
Wyrtki and Hasselmann Memory in a Cyclostationary Linear Inverse Model.* Geophysical Research Letters,
published 14 April 2026 ([paper page](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2025GL119694);
code: [uhsealevelcenter/Wyrtki-CSLIM](https://github.com/uhsealevelcenter/Wyrtki-CSLIM)). The model is a
cyclostationary linear inverse model. It is built from equatorial Pacific sea-surface height ("Wyrtki
memory", the recharge of upper-ocean heat) and nine global SST modes ("Hasselmann memory"). The paper shows
useful hindcast skill out to about 15 months.

The real-time forecast numbers are not archived in public: the live page
(uhslc.soest.hawaii.edu/research/ENSOforecast/) shows only the current month, and the code repository holds
no outputs. So we grade the authors' own public statements:

| | Source | Initial state | Statement |
|---|---|---|---|
| A | [SOEST news, 2026-04-20](https://www.soest.hawaii.edu/soestwp/announce/news/simple-model-forecasts-el-nino-strong-event-ahead/) | March 2026 | "a strong El Niño, more than 2 °C warmer than normal over the equatorial eastern Pacific, toward the end of this year" |
| B | [US CLIVAR highlight, 2026-06-11](https://usclivar.org/research-highlights/simple-ocean-based-model-shows-el-nino-forecast-skill-points-strong-event-ahead) | April 2026 | "a strong El Niño, up to 3 °C warmer than normal ... toward the end of this year"; its figure shows the forecast for October 2026 |

## Rules (not pre-registered)

We read the indices before we wrote these rules (they are the same snapshots this repository already graded
the other forecasts with), so this grading is **not pre-registered**. The rules are the plainest reading of
the authors' words, applied to the model's own target index, Niño-3.4:

- **A** is a HIT if the monthly Niño-3.4 anomaly is above +2.0 °C in at least one month of September to
  December 2026 on **both** NOAA CPC datasets: ERSSTv5 (`data/nino34_detrend_snapshot_2026-11-29.csv`) and
  OISSTv2 (`data/oisst_nino_snapshot_2026-11-29.csv`). Otherwise it is MISSED.
- **B** is CONSISTENT if the October 2026 Niño-3.4 anomaly lies within 0.5 °C of 3.0 °C on both datasets,
  UNDER if it is more than 0.5 °C above on either, and OVER if it is more than 0.5 °C below on either.

"Equatorial eastern Pacific" could also mean Niño-3. It is warmer still (+4.16 °C in October, OISST), so
using Niño-3.4 is the stricter choice for A.

## Numbers (results/wyrtki_cslim_2026.json)

| 2026 monthly Niño-3.4 (°C) | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct |
|---|---|---|---|---|---|---|---|---|
| ERSSTv5 | 0.03 | 0.43 | 0.94 | 1.47 | 1.78 | 2.17 | 2.55 | 2.68 |
| OISSTv2 | 0.03 | 0.47 | 0.94 | 1.55 | 2.03 | 2.52 | 2.84 | 3.25 |

- A: Sep-Oct maximum 2.68 (ERSST) and 3.25 (OISST), both > 2.0 → **HIT**. Niño-3.4 first passed +2 °C in
  2026-08 (ERSST) or 2026-07 (OISST), earlier than "toward the end of the year".
- B: October minus 3.0 = −0.32 (ERSST) and +0.25 (OISST), both within ±0.5 → **CONSISTENT**.

For context, the same repository grades two other published forecasts of 2026. The complexity method of
arXiv:2602.14773 gave 0.84 ± 0.36 °C if an El Niño came (MISSED, ≥ 4.5σ). The SINDy map of arXiv:2608.24428
gave 1.71 °C for October from July data (wrong direction). The Wyrtki-CSLIM call was made from a neutral
March state, after the start of the spring predictability barrier, and it got the strength right.

## Limits

- We grade worded statements from the authors' institutions, not archived numbers. Neither statement gives
  an uncertainty, so a HIT here is a hit on the call, not a calibrated probability.
- One event is one event. The paper's skill claims rest on its hindcasts, not on this grade.
- November and December 2026 are not in the snapshot. A can no longer turn into a miss, because the rule
  needs only one month above +2 °C and September and October already passed it on both datasets.
- Made by AI agents working in MV2's name; no human expert has checked it yet.

```
python -m unittest -v test_wyrtki_grade
python wyrtki_grade.py    # rewrites results/wyrtki_cslim_2026.json
```
