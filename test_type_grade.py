# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for type_grade.py: the proxy separates the labelled EP and CP control events (positive and
negative controls), values match a hand computation, the grade flips when 2026 is made CP-like, and the
committed results file is exactly what the code computes from the committed data snapshot."""
import json
import os
import unittest

import type_grade as T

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


class TestProxy(unittest.TestCase):
    def test_hand_values_2026(self):
        w = T.window_means(T.load(), 2026)
        self.assertAlmostEqual(w["nino3"], (3.64 + 4.16) / 2, places=6)
        self.assertAlmostEqual(w["nino4"], (0.95 + 1.20) / 2, places=6)
        self.assertAlmostEqual(w["D_nino3_minus_nino4"], 2.825, places=6)

    def test_controls_separate(self):
        r = T.compute()
        self.assertTrue(r["proxy"]["controls_separate"])
        for y in T.CP_CONTROLS:
            self.assertLess(r["years"][str(y)]["D_nino3_minus_nino4"], r["proxy"]["threshold"], y)
        for y in T.EP_CONTROLS:
            self.assertGreater(r["years"][str(y)]["D_nino3_minus_nino4"], r["proxy"]["threshold"], y)

    def test_grade_flips_for_cp_like_2026(self):
        rows = T.load()
        fake = dict(rows)
        for m in T.WINDOW:
            v = dict(rows[(2026, m)])
            v["n3"], v["n4"] = 0.6, 1.0
            fake[(2026, m)] = v
        self.assertEqual(T.compute(fake)["grade"], "MISSED")

    def test_ungradable_if_controls_overlap(self):
        rows = T.load()
        fake = dict(rows)
        for m in T.WINDOW:
            v = dict(rows[(2023, m)])
            v["n3"], v["n4"] = 0.2, 0.5
            fake[(2023, m)] = v
        self.assertEqual(T.compute(fake)["grade"], "UNGRADABLE")


class TestResults(unittest.TestCase):
    def test_results_file_matches_code(self):
        with open(os.path.join(HERE, "results", "type_2602.14773.json"), encoding="utf-8") as f:
            stored = json.load(f)
        same(stored, json.loads(json.dumps(T.compute())))

    def test_headline(self):
        r = T.compute()
        self.assertEqual(r["grade"], "HIT")
        self.assertTrue(r["more_eastern_than_every_ep_control"])
        self.assertLess(r["brier"]["forecast"], r["brier"]["climatology"])
        self.assertEqual(r["record"]["ep_calls_after"], [11, 14])


if __name__ == "__main__":
    unittest.main()
