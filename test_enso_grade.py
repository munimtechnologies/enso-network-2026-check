# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for enso_grade.py: the authors' published p-values are reproduced (positive controls), the
episode rule behaves as defined, and the committed results/results.json is exactly what the code
computes from the committed data snapshot."""
import json
import os
import unittest
from fractions import Fraction

import enso_grade as G

HERE = os.path.dirname(os.path.abspath(__file__))


def same(a, b, path="$"):
    """Raise AssertionError with the path of the first difference (floats to 0.2% or 1e-6)."""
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


def seq(values, start=(2000, 0)):
    out, (y, s) = [], start
    for v in values:
        out.append(((y, s), v))
        s += 1
        if s == 12:
            y, s = y + 1, 0
    return out


class TestControls(unittest.TestCase):
    def setUp(self):
        self.res = G.compute()

    def test_published_pvalues_reproduced(self):
        rec = self.res["realtime_record"]
        for k, published in rec["published"].items():
            self.assertEqual(round(rec[k]["p"], 4), published, k)

    def test_perfect_record_formula(self):
        q = Fraction(12, 43)
        r = G.realtime_pvalue(list(range(2012, 2024)), {2014, 2018, 2023}, {2014, 2018, 2023}, q)
        self.assertAlmostEqual(r["p"], float(q) ** 3 * (1 - float(q)) ** 9, places=12)
        self.assertEqual(r["configurations"], [[3, 0]])

    def test_2023_event_found(self):
        self.assertTrue(self.res["oni_2023_control"]["onset_2023"])
        self.assertEqual(self.res["magnitude_2023"]["peak_oni"], 1.99)


class TestRules(unittest.TestCase):
    def test_four_seasons_is_not_an_episode(self):
        e = G.episodes(seq([0.1, 0.6, 0.7, 0.8, 0.9, 0.2]))
        self.assertEqual(len(e), 1)
        self.assertFalse(e[0]["meets_definition"])

    def test_threshold_inclusive_and_five_seasons(self):
        e = G.episodes(seq([0.0, 0.5, 0.5, 0.5, 0.5, 0.5, 0.4]))
        self.assertTrue(e[0]["meets_definition"])
        self.assertFalse(e[0]["still_running"])
        self.assertEqual(e[0]["start"], "JFM 2000")

    def test_running_episode_and_year_boundary(self):
        e = G.episodes(seq([0.1, 0.6, 0.7, 0.8, 0.9, 1.0], start=(1999, 9)))
        self.assertTrue(e[0]["meets_definition"] and e[0]["still_running"])
        self.assertEqual(e[0]["start"], "OND 1999")
        self.assertEqual(e[0]["end"], "FMA 2000")

    def test_missing_season_raises(self):
        with self.assertRaises(ValueError):
            G.block({(2000, 0): 1.0, (2000, 2): 1.0}, (2000, 0), (2000, 2))

    def test_miss_lowers_predictive_power(self):
        r = G.realtime_pvalue([1, 2, 3, 4], {1, 2}, {1}, Fraction(1, 2))
        self.assertEqual(r["misses"], 1)
        self.assertAlmostEqual(r["predictive_power"], 0.5)


class TestCommittedResults(unittest.TestCase):
    def test_results_json_matches_code(self):
        with open(os.path.join(HERE, "results", "results.json"), encoding="utf-8") as f:
            stored = json.load(f)
        same(stored, json.loads(json.dumps(G.compute())))

    def test_headline(self):
        r = G.compute()
        self.assertTrue(r["oni_2026"]["onset_2026"])
        self.assertEqual(r["onset_2026"]["network_ncep"]["grade"], "MISSED")
        self.assertEqual(r["magnitude_2026"]["grade"], "MISSED")
        self.assertGreater(r["realtime_record"]["updated_2012_2026"]["p"],
                           3 * r["realtime_record"]["control_2012_2025"]["p"])


if __name__ == "__main__":
    unittest.main()
