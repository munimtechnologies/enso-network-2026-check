#!/usr/bin/env python3
# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Grade the climate-network and complexity-based El Nino forecast for 2026 (Ludescher, Meng, Fan,
Bunde & Schellnhuber, arXiv:2602.14773) against NOAA CPC's Oceanic Nino Index, and update the
real-time significance of the climate-network method with the authors' own test
(Bunde, Ludescher & Schellnhuber, arXiv:2402.05911).

Standard library only. Usage:
    python enso_grade.py [--data data/oni_roni_snapshot_2026-11-29.csv] [--out results/results.json]

Every rule here is the authors' own, except the 2-sigma reading of the magnitude forecast, which is
ours (the paper states none; the 2026 miss is beyond any reasonable tolerance).
"""
import argparse
import csv
import json
import os
from fractions import Fraction
from math import comb

VERSION = "0.1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "oni_roni_snapshot_2026-11-29.csv")
SEASONS = ("DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ")

# Episode definition used by the authors (arXiv:2402.05911, from NOAA CPC): ONI >= +0.5 C for at
# least five consecutive overlapping 3-month seasons; a new episode is separated from the previous
# one by at least one value below +0.5 C. The forecasts use the traditional ONI, not RONI.
THRESHOLD = 0.5
MIN_SEASONS = 5

# The 2026 forecast (arXiv:2602.14773, submitted 2026-02-16, data to the end of 2025).
FORECAST_2026 = {
    "network_ncep": {"p_onset": Fraction(3, 35),
                     "quote": "absence of an El Nino in 2026 with 32/35 = 91.4% probability (NCEP Reanalysis 1, "
                              "the original method of the real-time record)"},
    "network_era5_liberal": {"p_onset": Fraction(13, 16),
                             "quote": "ERA5 variant, partial threshold crossing, liberal reading 13/16 = 81.25% onset "
                                      "(new in 2026, not part of the real-time record)"},
    "syssampen": {"p_onset": Fraction(10, 14),
                  "quote": "complexity (SysSampEn) method: onset with 71.4% probability (10 of 14 analogous cases)"},
    "combined": {"p_onset": Fraction(3, 8),
                 "quote": "combined forecast: El Nino 37.5%, neutral 44.3%, La Nina 18.2% (NDJ 2026/27)"},
}
MAGNITUDE_2026 = {"forecast": 0.84, "sigma": 0.36,
                  "quote": "if an El Nino develops in 2026 ... a weaker event with a magnitude of 0.84+-0.36 C"}
MAGNITUDE_2023 = {"forecast": 1.49, "sigma": 0.37,
                  "quote": "2023 forecast 1.49+-0.37 C; the authors report the observed magnitude as 2.0 C"}
CLIMATOLOGY_Q_2025 = Fraction(12, 45)  # the authors' base rate, 12 onsets in 1981-2025

# Real-time record of the climate-network method (NCEP version), by target year. Forecasts are made
# in the year before. Source: arXiv:2402.05911 table (2012-2023) and arXiv:2602.14773 (2024, 2025,
# "13 of 14 correct for 2012-2025"). 2026 is graded below from the ONI.
REALTIME_YEARS_2025 = list(range(2012, 2026))
OBSERVED_ONSETS_2025 = {2014, 2018, 2023}
PREDICTED_ONSETS = {2014, 2018, 2020, 2023}  # 2020 was the one false alarm
PREDICTED_ONSETS_IMPROVED = {2014, 2018, 2023}  # the two-step algorithm of arXiv:2402.05911
ONSETS_1981_2023 = 12  # q = 12/43 in arXiv:2402.05911
ONSETS_1981_2025 = 12  # q = 12/45, which reproduces the 2026 paper's p = 3.1e-3
MAGNITUDE_SIGMA_RULE = 2.0  # ours: a magnitude forecast is CONSISTENT if the peak is within 2 sigma


def load(path=DATA):
    series = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            series.setdefault(r["index"], {})[(int(r["year"]), SEASONS.index(r["season"]))] = float(r["anom"])
    return series


def label(key):
    return "%s %d" % (SEASONS[key[1]], key[0])


def block(values, start, end):
    """Chronological [(key, value)] from start to end inclusive; ValueError if a season is missing."""
    y, s = start
    out = []
    while (y, s) <= end:
        if (y, s) not in values:
            raise ValueError("missing season %s" % label((y, s)))
        out.append(((y, s), values[(y, s)]))
        s += 1
        if s == 12:
            y, s = y + 1, 0
    return out


def episodes(vals, thr=THRESHOLD, min_len=MIN_SEASONS):
    runs, cur = [], []
    for key, v in vals:
        if v >= thr - 1e-9:
            cur.append((key, v))
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    last = vals[-1][0]
    return [{"start": label(r[0][0]), "start_year": r[0][0][0], "end": label(r[-1][0]), "length": len(r),
             "peak": max(v for _, v in r), "meets_definition": len(r) >= min_len,
             "still_running": r[-1][0] == last} for r in runs]


def onset_in(eps, year):
    return any(e["start_year"] == year and e["meets_definition"] for e in eps)


def realtime_pvalue(years, observed, predicted, q):
    """The authors' test: probability that random guessing (onset with probability q each year)
    reaches at least the observed predictive power P = alpha_plus + alpha_minus - 1."""
    ev = [y for y in years if y in observed]
    ne = [y for y in years if y not in observed]
    hits = sum(1 for y in ev if y in predicted)
    cn = sum(1 for y in ne if y not in predicted)
    p_obs = Fraction(hits, len(ev)) + Fraction(cn, len(ne)) - 1
    n, qf = len(years), float(q)
    total, configs = 0.0, []
    for nc in range(len(ev) + 1):
        for nf in range(len(ne) + 1):
            if Fraction(nc, len(ev)) - Fraction(nf, len(ne)) >= p_obs:
                total += comb(len(ev), nc) * comb(len(ne), nf) * qf ** (nc + nf) * (1 - qf) ** (n - nc - nf)
                configs.append([nc, nf])
    return {"years": "%d-%d" % (years[0], years[-1]), "n_years": n, "events": len(ev), "non_events": len(ne),
            "hits": hits, "misses": len(ev) - hits, "false_alarms": len(ne) - cn, "correct": hits + cn,
            "predictive_power": round(float(p_obs), 6), "q": "%d/%d" % (q.numerator, q.denominator),
            "configurations": configs, "p": total}


def brier(p, outcome):
    return round(float((p - outcome) ** 2), 6)


def compute(path=DATA):
    s = load(path)
    oni, roni = s["ONI"], s["RONI"]
    oni26 = episodes(block(oni, (2025, 0), (2026, 8)))
    roni26 = episodes(block(roni, (2025, 0), (2026, 8)))
    oni23 = episodes(block(oni, (2022, 0), (2024, 11)))
    onset26 = onset_in(oni26, 2026)
    peak_oni = max([e["peak"] for e in oni26 if e["start_year"] == 2026], default=None)
    peak_roni = max([e["peak"] for e in roni26 if e["start_year"] == 2026], default=None)
    peak23 = max(e["peak"] for e in oni23 if e["start_year"] == 2023)

    y = 1 if onset26 else 0
    grades = {}
    for k, f in FORECAST_2026.items():
        call = 1 if f["p_onset"] > Fraction(1, 2) else 0
        grades[k] = {"p_onset": round(float(f["p_onset"]), 6), "categorical_call": "El Nino" if call else "no El Nino",
                     "grade": "HIT" if call == y else "MISSED", "brier": brier(f["p_onset"], y), "quote": f["quote"]}
    grades["climatology"] = {"p_onset": round(float(CLIMATOLOGY_Q_2025), 6), "brier": brier(CLIMATOLOGY_Q_2025, y)}

    def zmin(peak, m):
        return round((peak - m["forecast"]) / m["sigma"], 4)

    mag = {"forecast": MAGNITUDE_2026["forecast"], "sigma": MAGNITUDE_2026["sigma"], "quote": MAGNITUDE_2026["quote"],
           "peak_oni_so_far": peak_oni, "peak_roni_so_far": peak_roni,
           "z_min_oni": zmin(peak_oni, MAGNITUDE_2026), "z_min_roni": zmin(peak_roni, MAGNITUDE_2026),
           "rule": "CONSISTENT if the observed peak is within %.0f sigma of the forecast (our reading)" % MAGNITUDE_SIGMA_RULE}
    mag["grade"] = "MISSED" if mag["z_min_oni"] > MAGNITUDE_SIGMA_RULE else "OPEN"
    mag["grade_roni"] = "MISSED" if mag["z_min_roni"] > MAGNITUDE_SIGMA_RULE else "OPEN"
    mag23 = {"forecast": MAGNITUDE_2023["forecast"], "sigma": MAGNITUDE_2023["sigma"], "quote": MAGNITUDE_2023["quote"],
             "peak_oni": peak23, "z": zmin(peak23, MAGNITUDE_2023)}

    years26 = REALTIME_YEARS_2025 + [2026]
    obs26 = OBSERVED_ONSETS_2025 | ({2026} if onset26 else set())
    q26 = Fraction(ONSETS_1981_2025 + (1 if onset26 else 0), 46)
    record = {
        "control_2012_2023": realtime_pvalue(list(range(2012, 2024)), OBSERVED_ONSETS_2025, PREDICTED_ONSETS,
                                             Fraction(ONSETS_1981_2023, 43)),
        "control_2012_2023_improved": realtime_pvalue(list(range(2012, 2024)), OBSERVED_ONSETS_2025,
                                                      PREDICTED_ONSETS_IMPROVED, Fraction(ONSETS_1981_2023, 43)),
        "control_2012_2025": realtime_pvalue(REALTIME_YEARS_2025, OBSERVED_ONSETS_2025, PREDICTED_ONSETS,
                                             Fraction(ONSETS_1981_2025, 45)),
        "updated_2012_2026": realtime_pvalue(years26, obs26, PREDICTED_ONSETS, q26),
        "updated_2012_2026_q_unchanged": realtime_pvalue(years26, obs26, PREDICTED_ONSETS,
                                                         Fraction(ONSETS_1981_2025, 45)),
        "published": {"control_2012_2023": 5.1e-3, "control_2012_2023_improved": 1.1e-3, "control_2012_2025": 3.1e-3},
    }
    context = {str(yr): oni[(yr, 8)] for yr in (1965, 1972, 1982, 1997, 2015, 2023, 2026)}
    return {
        "project": "enso-network-2026-check", "version": VERSION, "data_snapshot": "2026-11-29",
        "data_source": "NOAA CPC oni.ascii.txt (ONI v5, ERSSTv5) and RONI.ascii.txt, read 2026-11-29",
        "oni_2026": {"episodes": oni26, "onset_2026": onset26, "last_season": label((2026, 8))},
        "roni_2026": {"episodes": roni26, "onset_2026_meets_definition_yet": onset_in(roni26, 2026),
                      "note": "RONI needs SON 2026 (due early December 2026) for a fifth season"},
        "oni_2023_control": {"episodes": oni23, "onset_2023": onset_in(oni23, 2023)},
        "onset_2026": grades,
        "magnitude_2026": mag,
        "magnitude_2023": mag23,
        "realtime_record": record,
        "context_aso_oni": context,
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=DATA)
    ap.add_argument("--out", default=os.path.join(HERE, "results", "results.json"))
    a = ap.parse_args(argv)
    res = compute(a.data)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    r = res["realtime_record"]["updated_2012_2026"]
    print("2026 onset (ONI): %s; network NCEP: %s; magnitude z_min %.2f; real-time p %.4f -> %.4f"
          % (res["oni_2026"]["onset_2026"], res["onset_2026"]["network_ncep"]["grade"],
             res["magnitude_2026"]["z_min_oni"], res["realtime_record"]["control_2012_2025"]["p"], r["p"]))
    return res


if __name__ == "__main__":
    main()
