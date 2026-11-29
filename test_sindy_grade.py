# Copyright 2026 Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
# MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name.
"""Tests for sindy_grade.py: the recursion is the paper's Eq. 7, its three-month path reproduces the
shape the paper describes in words (positive control), and the committed results file is exactly what
the code computes from the committed data snapshot."""
import json
import os
import unittest

import sindy_grade as S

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


class TestRecursion(unittest.TestCase):
    def test_first_step_by_hand(self):
        # Eq. 7 with Jul 1.78, Jun 1.47, Apr 0.43, Mar 0.03 (May has no term).
        s = S.load()
        hand = 0.004667 + 1.082946 * 1.78 - 0.060292 * 1.47 - 0.027001 * 0.43 - 0.103965 * 0.03
        self.assertAlmostEqual(S.closed_loop(s)[0][1], hand, places=10)

    def test_closed_loop_feeds_predictions_back(self):
        s = S.load()
        fc = S.closed_loop(s)
        aug = fc[0][1]
        sep = 0.004667 + 1.082946 * aug - 0.060292 * 1.78 - 0.027001 * 0.94 - 0.103965 * 0.43
        self.assertAlmostEqual(fc[1][1], sep, places=10)
        oct_ = 0.004667 + 1.082946 * sep - 0.060292 * aug - 0.027001 * 1.47 - 0.103965 * 0.94
        self.assertAlmostEqual(fc[2][1], oct_, places=10)

    def test_no_future_observation_used(self):
        s = S.load()
        poisoned = dict(s)
        for m in [(2026, 8), (2026, 9), (2026, 10)]:
            poisoned[m] = 99.0
        self.assertEqual([v for _, v in S.closed_loop(s)], [v for _, v in S.closed_loop(poisoned)])

    def test_month_shift_across_year(self):
        self.assertEqual(S.shift((2026, 1), -4), (2025, 9))
        self.assertEqual(S.shift((2025, 12), 1), (2026, 1))


class TestControlAndResults(unittest.TestCase):
    def test_positive_control_paper_description(self):
        # Paper: "remaining near its July value through August-September before weakening in October".
        shape = S.compute()["positive_control_shape_matches_paper_text"]
        self.assertTrue(all(shape.values()), shape)

    def test_results_file_matches_code(self):
        with open(os.path.join(HERE, "results", "sindy_2608.24428.json"), encoding="utf-8") as f:
            stored = json.load(f)
        same(stored, json.loads(json.dumps(S.compute())))

    def test_headline(self):
        r = S.compute()
        self.assertEqual(r["grades"]["direction"], "MISSED")
        self.assertEqual(r["grades"]["skill_vs_persistence"], "NO_BETTER_THAN_PERSISTENCE")
        self.assertGreater(r["change_jul_to_oct"]["observed"], 0.8)
        self.assertLess(r["change_jul_to_oct"]["forecast"], 0)


if __name__ == "__main__":
    unittest.main()
