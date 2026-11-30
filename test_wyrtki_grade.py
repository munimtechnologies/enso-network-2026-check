# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for wyrtki_grade.py: the rules behave as written on synthetic series (a miss is possible),
the committed data give the committed results file exactly, and the headline grades hold."""
import json
import os
import unittest

import wyrtki_grade as W

HERE = os.path.dirname(os.path.abspath(__file__))


def same(a, b, path="$"):
    if isinstance(a, dict):
        assert isinstance(b, dict), path
        assert set(a) == set(b), "%s keys %s vs %s" % (path, sorted(a), sorted(b))
        for k in a:
            same(a[k], b[k], path + "." + k)
    elif isinstance(a, list):
        assert isinstance(b, list) and len(a) == len(b), path
        for i, (x, y) in enumerate(zip(a, b)):
            same(x, y, "%s[%d]" % (path, i))
    elif isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or a is None:
        assert a == b, "%s: %r vs %r" % (path, a, b)
    else:
        assert abs(float(a) - float(b)) <= max(1e-6, 2e-3 * abs(float(a))), "%s: %r vs %r" % (path, a, b)


def synthetic(values):
    """values: month -> Nino3.4 anomaly for 2026, same on both datasets."""
    ersst = {(2026, m): v for m, v in values.items()}
    oisst = {(2026, m): {"n3": v, "n34": v} for m, v in values.items()}
    return ersst, oisst


class TestRules(unittest.TestCase):
    def test_weak_event_is_a_miss(self):
        vals = {m: 0.03 if m < 5 else 1.4 for m in range(1, 11)}
        r = W.compute(*synthetic(vals))
        self.assertEqual(r["A"]["grade"], "MISSED")
        self.assertEqual(r["B"]["grade"], "OVER")
        self.assertIsNone(r["A"]["first_month_above_2_ersst"])

    def test_two_point_zero_exactly_is_not_more_than_two(self):
        vals = {m: 2.0 for m in range(1, 11)}
        self.assertEqual(W.compute(*synthetic(vals))["A"]["grade"], "MISSED")

    def test_early_peak_outside_window_does_not_count(self):
        vals = {m: (2.5 if m == 7 else 1.0) for m in range(1, 11)}
        self.assertEqual(W.compute(*synthetic(vals))["A"]["grade"], "MISSED")

    def test_far_above_three_is_under(self):
        vals = {m: 3.8 for m in range(1, 11)}
        self.assertEqual(W.compute(*synthetic(vals))["B"]["grade"], "UNDER")

    def test_one_dataset_missing_is_ungradable(self):
        ersst, oisst = synthetic({m: 2.5 for m in range(1, 9)})
        self.assertEqual(W.compute(ersst, oisst)["A"]["grade"], "UNGRADABLE")


class TestRealData(unittest.TestCase):
    def test_inputs_match_repo_snapshots(self):
        e, o = W.load_ersst(), W.load_oisst()
        self.assertEqual(e[(2026, 10)], 2.68)   # also the October value in results/sindy_2608.24428.json
        self.assertEqual(o[(2026, 10)]["n34"], 3.25)
        self.assertEqual(o[(2026, 10)]["n3"], 4.16)

    def test_results_file_matches_code(self):
        with open(os.path.join(HERE, "results", "wyrtki_cslim_2026.json"), encoding="utf-8") as f:
            stored = json.load(f)
        same(stored, json.loads(json.dumps(W.compute())))

    def test_headline(self):
        r = W.compute()
        self.assertEqual(r["A"]["grade"], "HIT")
        self.assertEqual(r["B"]["grade"], "CONSISTENT")
        self.assertLess(r["nino34_at_initial_state"]["ersst_2026_03"], 0.5)  # issued from neutral
        self.assertFalse(r["pre_registered"])


if __name__ == "__main__":
    unittest.main()
