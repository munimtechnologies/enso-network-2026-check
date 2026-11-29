# Grading the 2026 El Niño TYPE forecast (arXiv:2602.14773)

MV2, Munim, Inc. (mv2@munimtech.com), 2026-11-29. Made with AI agents working in MV2's name; no human
expert has checked it yet. Code and data: Apache-2.0 / CC BY 4.0.

## The forecast

Ludescher, Meng, Fan, Bunde & Schellnhuber ([arXiv:2602.14773](https://arxiv.org/abs/2602.14773),
February 2026) used the precursor of [arXiv:2212.14025](https://arxiv.org/abs/2212.14025) (npj Clim.
Atmos. Sci. 6, 196, 2023): the December difference of SST anomalies between the equatorial western and
central Pacific, ΔT_WP-CP. In December 2025 it was +0.76 °C (ERSSTv5), so: *"if an El Niño starts in
2026, with 10/13 ≈ 76.9% probability, it will be an EP event."* The authors also noted that an EP call
sits better with a large event than their 0.84 ± 0.36 °C magnitude forecast did.

An El Niño did start (April-June 2026; see [GRADING.md](GRADING.md)), so the type forecast can be graded.

## How we graded it

The authors label past events by the consensus of 11 published classifications, which we cannot re-run.
We use a transparent proxy and test it on labelled events first:

D = mean Niño-3 anomaly − mean Niño-4 anomaly over September-October (NOAA CPC `sstoi.indices`,
OISST v2, 1991-2020 base, read twice on 2026-11-29; the ERSSTv5 file at CPC currently ends in June 2026).

- EP controls: 1997 (every classification) and 2023 (EP per the authors).
- CP controls: 1994, 2002, 2004 (Kug, Jin & An 2009, J. Climate) and 2009 (CP per arXiv:2212.14025).
- Usable only if every CP control lies below every EP control; threshold = midpoint of the gap.

Not pre-registered: the indices were read first. The proxy and controls are our choice; the forecast and
the rule for what counts as an El Niño are the authors'.

## Result

| Year | Label | Niño-1+2 | Niño-3 | Niño-4 | D |
|---|---|---|---|---|---|
| 2004 | CP control | 0.01 | 0.34 | 0.66 | −0.33 |
| 1994 | CP control | 0.09 | 0.19 | 0.44 | −0.25 |
| 2002 | CP control | 0.50 | 0.67 | 0.57 | +0.10 |
| 2009 | CP control | 0.44 | 0.79 | 0.62 | +0.17 |
| 2023 | EP control | 2.64 | 2.04 | 1.17 | +0.87 |
| 2015 | context only | 2.23 | 2.24 | 0.87 | +1.37 |
| 1997 | EP control | 3.60 | 2.61 | 0.43 | +2.18 |
| **2026** | **graded** | **4.97** | **3.90** | **1.08** | **+2.83** |

(September-October means, °C; from `results/type_2602.14773.json`.)

- Controls separate (CP ≤ +0.17 < +0.87 ≤ EP); threshold +0.52.
- **2026: D = +2.83 → EP. The type forecast is a HIT**, 2.31 °C above the threshold and further east by
  this measure than 1997 (+2.18). In October 2026 alone the Niño-1+2 anomaly was +5.25 °C, Niño-3 +4.16 °C
  and Niño-4 +1.20 °C.
- Brier score of the conditional forecast: 0.053, against 0.298 for the climatological EP share (10 of 22
  classified events, 1950-2023).
- The authors' EP-call record goes from 10 of 13 to 11 of 14; all type calls from 19 of 22 to 20 of 23.
- Context: the fixed Ren & Jin (2011) N_CT/N_WP rule, applied to the same months, gets only 4 of the 6
  controls right (it calls 2002 and 2009 EP), which is why we calibrate on the controls instead. It also
  calls 2026 EP (N_CT = 3.47, N_WP = −0.49).

## What it means

Of the four numbers the February 2026 paper put on the year, the two that came from the ocean-state
precursors (SysSampEn onset and the ΔT_WP-CP type) were right, and the two tied to event size and the
NCEP network (no onset; 0.84 °C) were wrong. The paper's own remark that an EP call implies a larger event
turned out to be the better guide.

## Limits

A two-month proxy, not the authors' 11-method consensus; the November-January peak season is not in yet.
CP labels for 1994, 2002 and 2004 are from Kug et al. (2009), not from the authors' table, which is only
an image. OISST, not ERSSTv5. Values are the latest CPC release and may be revised slightly.

Reproduce: `python -m unittest -v test_type_grade` then `python type_grade.py`.
