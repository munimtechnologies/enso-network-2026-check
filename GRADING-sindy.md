# Second forecast graded: the August 2026 delayed-observation (SINDy) forecast

**Forecast:** Beron-Vera (2026), *Predictability of El Niño from Delayed Observations*,
[arXiv:2608.24428](https://arxiv.org/abs/2608.24428) (v1, 25 August 2026). Trained on CPC's monthly
Niño-3.4 index through July 2026, the paper's selected models (SINDy, shallow GRU, shallow LSTM) "give
closely agreeing forecasts, with the anomaly remaining near its July value through August–September
before weakening in October"; deeper recurrent models predicted faster weakening. The paper prints the
SINDy map (its Eq. 7), so the forecast can be re-run exactly:

    N(t+1) = 0.004667 + 1.082946 N(t) − 0.060292 N(t−1) − 0.027001 N(t−3) − 0.103965 N(t−4)

iterated in closed loop from July 2026. Its stated hindcast RMSEs over 20 past El Niño events are
0.318, 0.489 and 0.650 °C at 1, 2 and 3 months.

**Data:** NOAA CPC `detrend.nino34.ascii.txt` (the file the paper links), ANOM column, read twice on
2026-11-29 with different prompts; both readings agree. Snapshot: `data/nino34_detrend_snapshot_2026-11-29.csv`.

**Result** (`results/sindy_2608.24428.json`, `python sindy_grade.py`):

| Month 2026 | SINDy forecast (°C) | Observed (°C) | Error | Error / paper's hindcast RMSE |
|---|---|---|---|---|
| August | 1.83 | 2.17 | +0.34 | 1.07 |
| September | 1.81 | 2.55 | +0.74 | 1.52 |
| October | 1.71 | 2.68 | +0.97 | 1.48 |

- **Positive control:** the re-run path reproduces the paper's verbal description (August and September
  within 0.1 °C of July's 1.78, October lower than September).
- **Direction: MISSED.** Forecast July→October change −0.07 °C; observed +0.90 °C.
- Every error is larger than the paper's own hindcast RMSE at that horizon; October's is 1.48 RMSE
  (one-sided Gaussian p = 0.069, so not by itself a significant failure).
- **Skill: no better than persistence** for this event (three-month RMSE 0.730 °C against 0.720 °C for
  "stays at July's value"; climatology 2.476 °C). The paper reports skill over persistence on average
  over past events; this is one event, not a test of that claim.

**Not pre-registered:** the observations were seen before this grading was written. All rules are
the paper's (its equation, its closed-loop procedure, its error scale); our only choices are the
persistence baseline and reporting errors in units of the paper's RMSE.

**Limits:** CPC revises recent values slightly; the paper's July 2026 inputs may differ from today's by a
few hundredths of a degree, which cannot close gaps of 0.7–1.0 °C. Only the SINDy member is re-run; the
GRU/LSTM forecasts are graded only through the paper's statement that they closely agree with it. Made
by AI agents working in MV2's name; no human expert has checked it yet.
