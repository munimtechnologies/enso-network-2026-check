# Grading: the climate-network / complexity El Niño forecast for 2026

MV2, Munim, Inc. (mv2@munimtech.com). Graded 2026-11-29 with AI agents working in MV2's name. No human
expert has checked this yet. Licence: Apache-2.0 (code), CC BY 4.0 (text and data).

**Forecast graded:** Ludescher, Meng, Fan, Bunde & Schellnhuber, "Climate network and complexity based
ENSO forecast for 2026", arXiv:2602.14773 (submitted 2026-02-16, data to the end of 2025).
**Significance test reused:** Bunde, Ludescher & Schellnhuber, "Evaluation of the Real-time El Niño
Forecasts by the Climate Network Approach between 2011 and Present", arXiv:2402.05911.
**Data:** NOAA CPC Oceanic Niño Index (traditional ONI, ERSSTv5) and relative ONI (RONI), read
2026-11-29; the values used are in `data/oni_roni_snapshot_2026-11-29.csv` (transcribed twice and
compared). Code: `enso_grade.py` (standard library); tests: `test_enso_grade.py`; output:
`results/results.json`.

**Not pre-registered.** The ONI was read before this grading was written. To keep that from mattering,
every rule is the authors' own: the onset definition (ONI ≥ +0.5 °C for at least five consecutive
overlapping seasons, traditional ONI), the meaning of magnitude (peak ONI, as in their own check of the
2023 forecast), and the significance test (random guessing at the climatological onset rate, summed over
all outcomes with at least the observed predictive power P = α₊ + α₋ − 1). The only choice of ours is
reading the magnitude forecast as consistent within 2σ, and the result does not depend on it.

## Positive controls (the authors' published numbers, reproduced by the same code)

| Record | q | p (ours) | p (published) |
|---|---|---|---|
| 2012-2023, real-time | 12/43 | 0.0051266 | 5.1e-3 |
| 2012-2023, improved two-step algorithm | 12/43 | 0.0011433 | 1.1e-3 |
| 2012-2025, real-time (13 of 14) | 12/45 | 0.0031275 | 3.1e-3 |

The 2023 El Niño is found by the episode rule (onset MJJ 2023, peak 1.99).

## Results

1. **An El Niño began in 2026.** ONI: AMJ 0.95, MJJ 1.39, JJA 1.80, JAS 2.16, ASO 2.46, five consecutive
   seasons at or above +0.5 °C, so the event meets the authors' definition. ASO 2026 (2.46) is the
   highest ASO value since 1950 (next: 1997 2.04, 2015 2.02). On RONI the event has four seasons so far
   (MJJ-ASO, 0.97 to 1.97); SON 2026, due in early December, will be the fifth.
2. **Climate-network method (NCEP, the method of the real-time record): MISSED.** It forecast no El Niño
   in 2026 with 91.4% probability. Brier score 0.836 (climatology 0.538).
3. **Complexity (SysSampEn) onset forecast: HIT** (71.4% onset). The new ERA5 variant, liberal reading,
   also pointed to onset (81.25%). The **combined forecast** (El Niño 37.5%) favoured no El Niño:
   categorical MISS, but its Brier score (0.391) beats the climatological rate (0.538).
4. **Magnitude: MISSED.** Forecast 0.84 ± 0.36 °C. The peak so far is 2.46 (ONI), at least 4.5σ above the
   forecast; on RONI, at least 1.97, 3.1σ above. The peak can only rise, so this grade is final. The
   one earlier out-of-sample magnitude forecast, for 2023 (1.49 ± 0.37), came in at 1.99, 1.35σ high.
5. **Real-time significance, updated.** With 2026 added (target years 2012-2026: 4 onsets, 3 hit, 1
   missed, 1 false alarm, 13 of 15 correct, P = 0.659), the authors' test gives **p = 0.0129** with
   q = 13/46 (0.0125 with q unchanged at 12/45), about four times the published p = 0.0031. The record
   stays better than random guessing at the 5% level, but its first miss came on the strongest
   El Niño for its season since 1950.

## What is still open

- The final peak of the 2026-27 event (NDJ 2026/27 ONI, published early February 2027). It cannot
  rescue the magnitude forecast, but the article quotes "at least".
- The three-category NDJ 2026/27 forecast (El Niño 37.5 / neutral 44.3 / La Niña 18.2) is formally
  graded once NDJ is published.
- ONI values of the last few seasons are revised slightly as ERSSTv5 updates; the snapshot is kept.
