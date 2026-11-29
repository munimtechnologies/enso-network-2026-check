# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Grade the El Nino TYPE forecast for 2026 in Ludescher, Meng, Fan, Bunde & Schellnhuber
(arXiv:2602.14773): "if an El Nino starts in 2026, with 10/13 ~ 76.9% probability, it will be an
Eastern Pacific (EP) event" (December 2025 Delta T_WP-CP = +0.76 C > 0, the rule of arXiv:2212.14025).

The authors label observed events by the consensus of 11 published classifications, which we cannot
re-run. We use a transparent proxy and check it on labelled events first:

    D = mean(Nino3 anomaly) - mean(Nino4 anomaly) over September-October (NOAA CPC sstoi.indices,
        OISST v2, 1991-2020 base), the latest two months available for 2026.

Controls: EP = 1997 (every classification; Kug et al. 2009) and 2023 (EP per arXiv:2602.14773);
CP = 1994, 2002, 2004 (Kug, Jin & An 2009, J. Climate) and 2009 (CP per arXiv:2212.14025).
The rule is usable only if every CP control lies below every EP control; the threshold is the
midpoint of that gap. 2015 is shown for context only (its type is disputed).
Standard library only. Usage: python type_grade.py   (rewrites results/type_2602.14773.json)
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "oisst_nino_snapshot_2026-11-29.csv")
OUT = os.path.join(HERE, "results", "type_2602.14773.json")

WINDOW = (9, 10)  # September and October
TARGET = 2026
EP_CONTROLS = {1997: "EP (Kug, Jin & An 2009; all classifications)",
               2023: "EP (Ludescher et al. 2026, arXiv:2602.14773)"}
CP_CONTROLS = {1994: "CP (Kug, Jin & An 2009)",
               2002: "CP (Kug, Jin & An 2009)",
               2004: "CP (Kug, Jin & An 2009)",
               2009: "CP (Ludescher et al. 2023, arXiv:2212.14025)"}
CONTEXT = {2015: "disputed (EP or mixed in different classifications)"}

# The published forecast and record (arXiv:2602.14773; arXiv:2212.14025).
P_EP = 10.0 / 13.0          # conditional probability of EP given an El Nino
EP_CALLS_BEFORE = (10, 13)  # correct EP forecasts / EP forecasts through 2023
ALL_CALLS_BEFORE = (19, 22) # 18/21 in arXiv:2212.14025 plus the correct 2023 EP call
EP_EVENTS_BEFORE = (10, 22) # 9 EP of 21 classified events (1950-2022) plus 2023 (EP)


def load(path=DATA):
    rows = {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[(int(r["year"]), int(r["month"]))] = {
                "n12": float(r["nino12_anom"]), "n3": float(r["nino3_anom"]),
                "n4": float(r["nino4_anom"]), "n34": float(r["nino34_anom"])}
    return rows


def window_means(rows, year):
    vals = [rows[(year, m)] for m in WINDOW]
    mean = lambda k: sum(v[k] for v in vals) / len(vals)
    n12, n3, n4 = mean("n12"), mean("n3"), mean("n4")
    alpha = 0.4 if n3 * n4 > 0 else 0.0  # Ren & Jin (2011) N_CT / N_WP, shown for context
    n_ct, n_wp = n3 - alpha * n4, n4 - alpha * n3
    return {"nino12": round(n12, 4), "nino3": round(n3, 4), "nino4": round(n4, 4),
            "D_nino3_minus_nino4": round(n3 - n4, 4),
            "ren_jin_N_CT": round(n_ct, 4), "ren_jin_N_WP": round(n_wp, 4),
            "ren_jin_type": "EP" if n_ct > n_wp else "CP"}


def compute(rows=None):
    rows = rows if rows is not None else load()
    years = {}
    for y, lab in list(EP_CONTROLS.items()) + list(CP_CONTROLS.items()) + list(CONTEXT.items()):
        years[str(y)] = dict(window_means(rows, y), label=lab)
    target = window_means(rows, TARGET)
    years[str(TARGET)] = dict(target, label="graded")

    ep_d = [years[str(y)]["D_nino3_minus_nino4"] for y in EP_CONTROLS]
    cp_d = [years[str(y)]["D_nino3_minus_nino4"] for y in CP_CONTROLS]
    separate = max(cp_d) < min(ep_d)
    threshold = round((max(cp_d) + min(ep_d)) / 2.0, 4)
    d = target["D_nino3_minus_nino4"]
    if not separate:
        grade = "UNGRADABLE"
    elif d > threshold:
        grade = "HIT"
    else:
        grade = "MISSED"

    rj_controls_right = sum(1 for y in EP_CONTROLS if years[str(y)]["ren_jin_type"] == "EP") + \
        sum(1 for y in CP_CONTROLS if years[str(y)]["ren_jin_type"] == "CP")

    observed_ep = 1.0 if grade == "HIT" else 0.0
    q = EP_EVENTS_BEFORE[0] / float(EP_EVENTS_BEFORE[1])
    hit = 1 if grade == "HIT" else 0
    oct_ = rows[(TARGET, 10)]
    return {
        "forecast": {"source": "arXiv:2602.14773", "statement": "EP if an El Nino starts in 2026",
                     "p_ep": round(P_EP, 6), "precursor_dec2025_dT_WP_CP": 0.76},
        "proxy": {"index": "D = Nino3 - Nino4 anomaly, mean of September-October",
                  "data": "NOAA CPC sstoi.indices (OISST v2, 1991-2020 base), read 2026-11-29",
                  "controls_separate": separate, "max_cp_control_D": round(max(cp_d), 4),
                  "min_ep_control_D": round(min(ep_d), 4), "threshold": threshold},
        "years": years,
        "october_2026": {"nino12": oct_["n12"], "nino3": oct_["n3"], "nino4": oct_["n4"],
                         "nino34": oct_["n34"]},
        "grade": grade,
        "margin_over_threshold": round(d - threshold, 4),
        "D_2026_minus_max_ep_control": round(d - max(ep_d), 4),
        "more_eastern_than_every_ep_control": d > max(ep_d),
        "ren_jin_controls_right": rj_controls_right,
        "ren_jin_controls_total": len(EP_CONTROLS) + len(CP_CONTROLS),
        "brier": {"forecast": round((observed_ep - P_EP) ** 2, 6),
                  "climatology_ep_rate": round(q, 6),
                  "climatology": round((observed_ep - q) ** 2, 6)},
        "record": {"ep_calls_before": list(EP_CALLS_BEFORE),
                   "ep_calls_after": [EP_CALLS_BEFORE[0] + hit, EP_CALLS_BEFORE[1] + 1],
                   "all_calls_before": list(ALL_CALLS_BEFORE),
                   "all_calls_after": [ALL_CALLS_BEFORE[0] + hit, ALL_CALLS_BEFORE[1] + 1]},
    }


def main():
    r = compute()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(r, f, indent=1, sort_keys=True)
        f.write("\n")
    print("grade", r["grade"], "D_2026", r["years"][str(TARGET)]["D_nino3_minus_nino4"],
          "threshold", r["proxy"]["threshold"])


if __name__ == "__main__":
    main()
