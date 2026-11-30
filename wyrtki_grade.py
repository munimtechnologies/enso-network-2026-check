# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Grade the real-time Wyrtki-CSLIM forecast of the 2026 El Nino (Wang, Widlansky, Stuecker, Zhao & Jin,
"ENSO Predictability From Combined Wyrtki and Hasselmann Memory in a Cyclostationary Linear Inverse Model",
Geophysical Research Letters, published 14 April 2026), as the authors stated it in public:

  A. University of Hawaii SOEST news, 20 April 2026, from the March 2026 ocean state: the model "currently
     predicts the development of a strong El Nino, more than 2 C warmer than normal over the equatorial
     eastern Pacific, toward the end of this year".
  B. US CLIVAR research highlight, 11 June 2026, from the April 2026 ocean state (its figure shows the
     six-month forecast for October 2026): "a strong El Nino, up to 3 C warmer than normal over the
     equatorial eastern Pacific, toward the end of this year".

The per-model numbers are not public (the live page at uhslc.soest.hawaii.edu/research/ENSOforecast/ keeps
no archive), so we grade the statements' words. Rules (written after the indices were read, so NOT
pre-registered; they are the plainest reading of the authors' words):

  A is a HIT if the monthly Nino3.4 anomaly, the model's own target index, exceeds +2.0 C in at least one
    month of September-December 2026 ("toward the end of this year") on BOTH NOAA CPC datasets:
    ERSSTv5 (detrend.nino34.ascii.txt) and OISSTv2 (sstoi.indices). Otherwise MISSED.
  B is CONSISTENT if the October 2026 Nino3.4 anomaly lies within 0.5 C of 3.0 C on both datasets,
    UNDER if it is more than 0.5 C above on either, OVER if more than 0.5 C below on either.

Standard library only. Usage: python wyrtki_grade.py   (rewrites results/wyrtki_cslim_2026.json)
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ERSST = os.path.join(HERE, "data", "nino34_detrend_snapshot_2026-11-29.csv")
OISST = os.path.join(HERE, "data", "oisst_nino_snapshot_2026-11-29.csv")
OUT = os.path.join(HERE, "results", "wyrtki_cslim_2026.json")

YEAR = 2026
A_THRESHOLD = 2.0
A_MONTHS = (9, 10, 11, 12)
B_TARGET = 3.0
B_TOLERANCE = 0.5
B_MONTH = 10

# Other published 2026 forecasts graded in this repository, for context only (their own results files).
CONTEXT = {
    "ludescher_2026_magnitude_C": 0.84,          # arXiv:2602.14773, complexity method, if an El Nino came
    "ludescher_2026_magnitude_sigma_C": 0.36,
    "beron_vera_2026_sindy_october_C": 1.7149,   # results/sindy_2608.24428.json, from July 2026 data
}


def load_ersst(path=ERSST):
    with open(path, encoding="utf-8") as f:
        return {(int(r["year"]), int(r["month"])): float(r["anom"]) for r in csv.DictReader(f)}


def load_oisst(path=OISST):
    rows = {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[(int(r["year"]), int(r["month"]))] = {"n3": float(r["nino3_anom"]),
                                                      "n34": float(r["nino34_anom"])}
    return rows


def first_month_above(series, year, threshold):
    for m in range(1, 13):
        v = series.get((year, m))
        if v is not None and v > threshold:
            return "%04d-%02d" % (year, m)
    return None


def compute(ersst=None, oisst=None):
    ersst = ersst if ersst is not None else load_ersst()
    oisst = oisst if oisst is not None else load_oisst()
    o34 = {k: v["n34"] for k, v in oisst.items()}
    o3 = {k: v["n3"] for k, v in oisst.items()}

    a_months_e = [m for m in A_MONTHS if (YEAR, m) in ersst]
    a_months_o = [m for m in A_MONTHS if (YEAR, m) in o34]
    max_e = max(ersst[(YEAR, m)] for m in a_months_e) if a_months_e else None
    max_o = max(o34[(YEAR, m)] for m in a_months_o) if a_months_o else None
    if max_e is None or max_o is None:
        grade_a = "UNGRADABLE"
    elif max_e > A_THRESHOLD and max_o > A_THRESHOLD:
        grade_a = "HIT"
    else:
        grade_a = "MISSED"

    oct_e = ersst.get((YEAR, B_MONTH))
    oct_o = o34.get((YEAR, B_MONTH))
    if oct_e is None or oct_o is None:
        grade_b = "UNGRADABLE"
    else:
        diffs = [oct_e - B_TARGET, oct_o - B_TARGET]
        if any(d > B_TOLERANCE for d in diffs):
            grade_b = "UNDER"
        elif any(d < -B_TOLERANCE for d in diffs):
            grade_b = "OVER"
        else:
            grade_b = "CONSISTENT"

    return {
        "paper": "Wang, Widlansky, Stuecker, Zhao & Jin 2026, Geophysical Research Letters (published 2026-04-14)",
        "statements": {
            "A": {"source": "https://www.soest.hawaii.edu/soestwp/announce/news/simple-model-forecasts-el-nino-strong-event-ahead/",
                  "published": "2026-04-20", "initial_state": "2026-03",
                  "text": "strong El Nino, more than 2 C warmer than normal over the equatorial eastern Pacific, toward the end of this year"},
            "B": {"source": "https://usclivar.org/research-highlights/simple-ocean-based-model-shows-el-nino-forecast-skill-points-strong-event-ahead",
                  "published": "2026-06-11", "initial_state": "2026-04",
                  "text": "strong El Nino, up to 3 C warmer than normal over the equatorial eastern Pacific, toward the end of this year (figure: forecast for October 2026)"},
        },
        "data": {"ersst": "NOAA CPC detrend.nino34.ascii.txt (ERSSTv5), read 2026-11-29",
                 "oisst": "NOAA CPC sstoi.indices (OISSTv2, 1991-2020 base), read 2026-11-29"},
        "nino34_at_initial_state": {"ersst_2026_03": ersst[(YEAR, 3)], "ersst_2026_04": ersst[(YEAR, 4)],
                                    "oisst_2026_03": o34[(YEAR, 3)], "oisst_2026_04": o34[(YEAR, 4)]},
        "nino34_2026": {"ersst": [[m, ersst[(YEAR, m)]] for m in range(1, 13) if (YEAR, m) in ersst],
                        "oisst": [[m, o34[(YEAR, m)]] for m in range(1, 13) if (YEAR, m) in o34]},
        "A": {"rule": "Nino3.4 > +2.0 C in some month of Sep-Dec 2026 on both ERSST and OISST",
              "months_available": a_months_e,
              "max_ersst": max_e, "max_oisst": max_o,
              "first_month_above_2_ersst": first_month_above(ersst, YEAR, A_THRESHOLD),
              "first_month_above_2_oisst": first_month_above(o34, YEAR, A_THRESHOLD),
              "first_month_above_2_oisst_nino3": first_month_above(o3, YEAR, A_THRESHOLD),
              "grade": grade_a},
        "B": {"rule": "October 2026 Nino3.4 within 0.5 C of 3.0 C on both datasets",
              "october_ersst": oct_e, "october_oisst": oct_o,
              "diff_ersst": None if oct_e is None else round(oct_e - B_TARGET, 4),
              "diff_oisst": None if oct_o is None else round(oct_o - B_TARGET, 4),
              "grade": grade_b},
        "context_other_forecasts": CONTEXT,
        "pre_registered": False,
    }


def main():
    r = compute()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(r, f, indent=1, sort_keys=True)
        f.write("\n")
    print("A", r["A"]["grade"], "max", r["A"]["max_ersst"], r["A"]["max_oisst"],
          "| B", r["B"]["grade"], r["B"]["october_ersst"], r["B"]["october_oisst"])


if __name__ == "__main__":
    main()
