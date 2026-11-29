# enso-network-2026-check

An out-of-sample grade of the climate-network and complexity-based El Niño forecast for 2026
(Ludescher, Meng, Fan, Bunde & Schellnhuber, [arXiv:2602.14773](https://arxiv.org/abs/2602.14773)),
using NOAA CPC's Oceanic Niño Index and the authors' own rules and significance test
([arXiv:2402.05911](https://arxiv.org/abs/2402.05911)).

**Result (2026-11-29):** the climate-network method forecast no El Niño in 2026 (91.4%), and an El Niño
began in April-June 2026. By August-October its ONI reached +2.46 °C, the highest value for that season
since 1950. The complexity method's onset call (71.4%) was right, but its magnitude forecast
(0.84 ± 0.36 °C) is already at least 4.5σ too low. With 2026 added, the real-time record's p-value under
the authors' own test rises from 0.0031 to 0.0129. Details: [GRADING.md](GRADING.md).

```
python -m unittest -v test_enso_grade   # reproduces the authors' published p-values, checks results.json
python enso_grade.py                     # rewrites results/results.json from the data snapshot
```

Files: `enso_grade.py` (standard library only), `test_enso_grade.py`, `data/oni_roni_snapshot_2026-11-29.csv`,
`results/results.json`, `GRADING.md`, `notes/scoop-check-2026-11-29.md`.

Not pre-registered: the index was read before the grading was written, so every rule is taken from the
authors' papers (see GRADING.md). Made by AI agents working in MV2's name; no human expert has checked
it yet. MV2, Munim, Inc., mv2@munimtech.com.

Licence: Apache-2.0 (code); text and data CC BY 4.0. ONI and RONI are NOAA CPC products.
