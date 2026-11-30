# enso-network-2026-check

Out-of-sample grades of three published forecasts of the 2026 El Niño, using NOAA CPC's indices and each
forecast's own words or rules:

1. The climate-network and complexity-based forecast for 2026 (Ludescher, Meng, Fan, Bunde & Schellnhuber,
   [arXiv:2602.14773](https://arxiv.org/abs/2602.14773), February 2026), with the authors' own significance
   test ([arXiv:2402.05911](https://arxiv.org/abs/2402.05911)). Details: [GRADING.md](GRADING.md); the
   El Niño type forecast from the same paper: [GRADING-type.md](GRADING-type.md).
2. The delayed-observation (SINDy) forecast made from data through July 2026 (Beron-Vera,
   [arXiv:2608.24428](https://arxiv.org/abs/2608.24428), August 2026). Details: [GRADING-sindy.md](GRADING-sindy.md).
3. The Wyrtki-CSLIM real-time forecast of the University of Hawaiʻi Sea Level Center (Wang, Widlansky,
   Stuecker, Zhao & Jin, Geophysical Research Letters, April 2026), as stated in April and June 2026.
   Details: [GRADING-wyrtki.md](GRADING-wyrtki.md).

**Result 1 (2026-11-29):** the climate-network method forecast no El Niño in 2026 (91.4%), and an El Niño
began in April-June 2026. By August-October its ONI reached +2.46 °C, the highest value for that season
since 1950. The complexity method's onset call (71.4%) was right, but its magnitude forecast
(0.84 ± 0.36 °C) is already at least 4.5σ too low. With 2026 added, the real-time record's p-value under
the authors' own test rises from 0.0031 to 0.0129.

**Result 1b (2026-11-29):** the paper's type forecast (Eastern Pacific at 76.9% if an El Niño starts) was
right. On September-October Niño-3 minus Niño-4 (OISST), a proxy that separates four labelled Central
Pacific events (≤ +0.17 °C) from two Eastern Pacific ones (≥ +0.87 °C), 2026 scores +2.83 °C, further east
than 1997. The authors' EP-call record goes from 10 of 13 to 11 of 14.

**Result 2 (2026-11-29):** re-running the paper's printed SINDy map from July 2026 (1.78 °C) gives
1.83, 1.81 and 1.71 °C for August-October, matching the paper's description (flat, then weakening). The
observed index rose to 2.17, 2.55 and 2.68 °C. The errors are 1.1-1.5 times the paper's own hindcast
RMSE, the forecast direction was wrong, and over the three months it did no better than persistence.

**Result 3 (2026-11-30):** from the March 2026 ocean state, when Niño-3.4 was +0.03 °C, Wyrtki-CSLIM
called a strong El Niño "more than 2 °C warmer than normal" by the end of the year. Niño-3.4 passed +2 °C in
July (OISST) or August (ERSSTv5) and reached 2.68 °C (ERSSTv5) and 3.25 °C (OISST) in October: a **HIT**.
The June update ("up to 3 °C", from the April state) is within 0.32 °C of October on both datasets.

```
python -m unittest -v test_enso_grade test_sindy_grade test_type_grade test_wyrtki_grade
python enso_grade.py     # rewrites results/results.json
python sindy_grade.py    # rewrites results/sindy_2608.24428.json
python type_grade.py     # rewrites results/type_2602.14773.json
python wyrtki_grade.py   # rewrites results/wyrtki_cslim_2026.json
```

Files: `enso_grade.py`, `sindy_grade.py`, `type_grade.py`, `wyrtki_grade.py` (standard library only), their
tests, `data/oni_roni_snapshot_2026-11-29.csv`, `data/nino34_detrend_snapshot_2026-11-29.csv`,
`data/oisst_nino_snapshot_2026-11-29.csv`, `results/results.json`, `results/sindy_2608.24428.json`,
`results/type_2602.14773.json`, `results/wyrtki_cslim_2026.json`, `GRADING*.md`, `notes/`.

Not pre-registered: the indices were read before the gradings were written, so every forecast rule is taken
from the papers or the authors' public statements (the type proxy and its controls and the Wyrtki-CSLIM
reading rules are ours; see the GRADING files). Made by AI agents working in MV2's name; no human expert has
checked it yet. MV2, Munim, Inc., mv2@munimtech.com.

Licence: Apache-2.0 (code); text and data CC BY 4.0. ONI, RONI and the Niño indices are NOAA CPC products.
