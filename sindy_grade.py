# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Grade the prospective 2026 El Nino forecast of Beron-Vera (2026), "Predictability of El Nino from
Delayed Observations", arXiv:2608.24428 (v1, 25 Aug 2026), against NOAA CPC's monthly Nino-3.4 index.

The paper publishes its refit SINDy map explicitly (its Eq. 7, fitted on data through July 2026):

    N(t+1) = 0.004667 + 1.082946 N(t) - 0.060292 N(t-1) - 0.027001 N(t-3) - 0.103965 N(t-4)

and iterates it in closed loop for three months (Aug-Oct 2026), feeding predictions back into the
delayed state. It states the hindcast RMSEs of this recursion at horizons 1-3 months over 20 past El
Nino events: 0.318, 0.489, 0.650 C. We re-run the recursion from the CPC index (the file the paper
links: detrend.nino34.ascii.txt, ANOM column), compare with the observed Aug-Oct 2026 values, and score
it against the paper's own hindcast errors and against persistence and climatology.

Standard library only. `python sindy_grade.py` rewrites results/sindy_2608.24428.json.
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "nino34_detrend_snapshot_2026-11-29.csv")
OUT = os.path.join(HERE, "results", "sindy_2608.24428.json")

# Beron-Vera (2026), arXiv:2608.24428, Eq. 7 (lags in months; no t-2 term).
INTERCEPT = 0.004667
COEFS = {0: 1.082946, 1: -0.060292, 3: -0.027001, 4: -0.103965}
HINDCAST_RMSE = [0.318, 0.489, 0.650]  # paper, recursive horizons 1, 2, 3 months
INIT = (2026, 7)  # last observation used by the paper
HORIZON = 3


def load(path=DATA):
    series = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            series[(int(row["year"]), int(row["month"]))] = float(row["anom"])
    return series


def shift(ym, k):
    y, m = ym
    i = y * 12 + (m - 1) + k
    return (i // 12, i % 12 + 1)


def label(ym):
    return "%04d-%02d" % ym


def step(state, t):
    """One-month map: state is a dict {(y, m): value}; returns the prediction for t+1."""
    return INTERCEPT + sum(c * state[shift(t, -lag)] for lag, c in COEFS.items())


def closed_loop(series, init=INIT, horizon=HORIZON):
    state = {k: v for k, v in series.items() if k <= init}
    out, t = [], init
    for _ in range(horizon):
        nxt = shift(t, 1)
        state[nxt] = step(state, t)  # prediction replaces the unavailable observation
        out.append((nxt, state[nxt]))
        t = nxt
    return out


def rmse(errors):
    return math.sqrt(sum(e * e for e in errors) / len(errors))


def r4(x):
    return round(x, 4)


def compute(series=None):
    s = load() if series is None else series
    fc = closed_loop(s)
    months = [m for m, _ in fc]
    f = [v for _, v in fc]
    obs = [s[m] for m in months]
    last = s[INIT]
    err = [o - p for o, p in zip(obs, f)]
    err_persist = [o - last for o in obs]
    z = [e / h for e, h in zip(err, HINDCAST_RMSE)]
    rm_sindy, rm_persist = rmse(err), rmse(err_persist)
    shape = {
        "aug_sep_within_0.1_of_july": all(abs(v - last) <= 0.1 for v in f[:2]),
        "october_below_september": f[2] < f[1],
    }
    return {
        "forecast_source": "Beron-Vera 2026, arXiv:2608.24428v1, Eq. 7, closed loop from July 2026",
        "data": "NOAA CPC detrend.nino34.ascii.txt (the file the paper links), ANOM column, read 2026-11-29",
        "init_month": label(INIT),
        "init_value": last,
        "inputs_used": {label(shift(INIT, -lag)): s[shift(INIT, -lag)] for lag in sorted(COEFS)},
        "months": [label(m) for m in months],
        "forecast": [r4(v) for v in f],
        "observed": obs,
        "error_obs_minus_forecast": [r4(e) for e in err],
        "error_in_paper_hindcast_rmse": [r4(v) for v in z],
        "one_sided_p_october": r4(0.5 * math.erfc(z[2] / math.sqrt(2))),
        "change_jul_to_oct": {"forecast": r4(f[2] - last), "observed": r4(obs[2] - last)},
        "rmse_3_months": {
            "sindy": r4(rm_sindy),
            "persistence": r4(rm_persist),
            "climatology": r4(rmse(obs)),
            "paper_hindcast_combined": r4(rmse(HINDCAST_RMSE)),
        },
        "positive_control_shape_matches_paper_text": shape,
        "grades": {
            "direction": "MISSED" if (f[2] - last) * (obs[2] - last) < 0 else "HIT",
            "all_errors_exceed_hindcast_rmse": all(abs(v) > 1 for v in z),
            "skill_vs_persistence": "NO_BETTER_THAN_PERSISTENCE" if rm_sindy >= rm_persist else "BETTER",
        },
    }


def main():
    res = compute()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
