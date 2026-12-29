import os
import sys
import unittest
from fractions import Fraction as F

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from peerreview_lab.core import (
    N_SUBMISSIONS, N_CITATIONS, MISS_RATING_LO, MISS_RATING_HI,
    MISS_UNLIMITED_LO, MISS_UNLIMITED_HI, MISS_DECISION, MISS_MEAN,
    WEAKNESS_MISSED, citations_per_submission, top_cited_count,
    missed_count_range, capture, chance_miss, capture_lift, precision,
    odds_ratio, rounding_interval, unlimited_gain_bounds, toy_miss_curve,
    reviewers_within, weakness_raised, weakness_union_toy, wilson,
    sample_size_two_proportions, quota_census,
)


class TestHeadline(unittest.TestCase):
    def test_citations_per_submission(self):
        self.assertEqual(citations_per_submission(), F(409596, 8915))
        self.assertAlmostEqual(float(citations_per_submission()), 45.94, places=2)

    def test_top_cited_fractional(self):
        # 8915 is odd: top 10% is 891.5 papers, so counts are fractional.
        self.assertEqual(top_cited_count(), F(1783, 2))

    def test_missed_count_range(self):
        lo, hi = missed_count_range()
        self.assertAlmostEqual(float(lo), 398.50, places=2)
        self.assertAlmostEqual(float(hi), 425.25, places=2)

    def test_chance_miss(self):
        self.assertEqual(chance_miss(), F(4, 5))

    def test_capture_lift(self):
        self.assertEqual(capture_lift(MISS_RATING_LO), F(553, 200))
        self.assertEqual(capture_lift(MISS_RATING_HI), F(523, 200))
        self.assertEqual(capture_lift(MISS_UNLIMITED_LO), F(699, 200))

    def test_precision_top20(self):
        self.assertEqual(precision(MISS_RATING_LO), F(553, 2000))
        self.assertEqual(precision(MISS_RATING_HI), F(523, 2000))

    def test_rounding_interval(self):
        lo, hi = rounding_interval(MISS_RATING_LO)
        self.assertEqual((lo, hi), (F(893, 2000), F(179, 400)))
        self.assertLess(hi - lo, F(1, 1000) + F(1, 10 ** 9))


class TestUnlimited(unittest.TestCase):
    def test_gain_bounds(self):
        self.assertEqual(unlimited_gain_bounds(), (F(111, 1000), F(22, 125)))

    def test_floor_still_misses_a_third(self):
        self.assertGreater(MISS_UNLIMITED_LO, F(3, 10))
        self.assertLess(capture(MISS_UNLIMITED_LO), F(7, 10))

    def test_toy_curve_anchors(self):
        self.assertEqual(toy_miss_curve(3, MISS_RATING_LO, MISS_UNLIMITED_LO),
                         MISS_RATING_LO)
        self.assertEqual(toy_miss_curve(4, MISS_RATING_LO, MISS_UNLIMITED_LO),
                         F(821, 2000))
        self.assertEqual(toy_miss_curve(4, MISS_RATING_HI, MISS_UNLIMITED_HI),
                         F(1767, 4000))

    def test_toy_curve_diminishing(self):
        vals = [toy_miss_curve(k, MISS_RATING_LO, MISS_UNLIMITED_LO)
                for k in (3, 4, 6, 10, 100)]
        self.assertEqual(vals, sorted(vals, reverse=True))
        self.assertGreater(vals[-1], MISS_UNLIMITED_LO)

    def test_reviewers_within(self):
        self.assertEqual(reviewers_within(F(1, 100), MISS_RATING_LO,
                                          MISS_UNLIMITED_LO), 44)
        self.assertEqual(reviewers_within(F(5, 100), MISS_RATING_LO,
                                          MISS_UNLIMITED_LO), 9)


class TestDecisionVsMean(unittest.TestCase):
    def test_gap(self):
        self.assertEqual(MISS_MEAN - MISS_DECISION, F(6, 125))
        self.assertEqual((MISS_MEAN - MISS_DECISION) / MISS_MEAN, F(24, 131))

    def test_capture_odds_ratio(self):
        self.assertEqual(odds_ratio(capture(MISS_DECISION), capture(MISS_MEAN)),
                         F(17161, 13161))

    def test_more_than_one_fifth(self):
        self.assertGreater(MISS_DECISION, F(1, 5))

    def test_quota_census(self):
        census = quota_census(MISS_DECISION)
        self.assertEqual(census[F(1, 5)], F(393, 1000))
        self.assertEqual(census[F(8, 25)], F(393, 1600))
        vals = list(census.values())
        self.assertEqual(vals, sorted(vals, reverse=True))

    def test_sample_size(self):
        n = sample_size_two_proportions(MISS_DECISION, MISS_MEAN)
        self.assertTrue(1200 < n < 1300)


class TestWeakness(unittest.TestCase):
    def test_raised(self):
        self.assertEqual(weakness_raised(), F(49, 125))
        self.assertEqual(WEAKNESS_MISSED / weakness_raised(), F(76, 49))

    def test_union_models_at_three(self):
        for model in ("overlap", "disjoint"):
            self.assertEqual(weakness_union_toy(3, model), F(49, 125))
        self.assertAlmostEqual(weakness_union_toy(3, "independent"), 0.392)

    def test_fourth_reviewer_bounds(self):
        self.assertEqual(weakness_union_toy(4, "overlap"), F(49, 125))
        self.assertEqual(weakness_union_toy(4, "disjoint"), F(196, 375))
        indep = weakness_union_toy(4, "independent")
        self.assertTrue(0.392 < indep < float(F(196, 375)))

    def test_disjoint_saturates(self):
        self.assertEqual(weakness_union_toy(8, "disjoint"), F(1))


class TestWilson(unittest.TestCase):
    def test_miss_intervals_overlap(self):
        lo = wilson(MISS_RATING_LO, 892)
        hi = wilson(MISS_RATING_HI, 892)
        self.assertLess(lo[0], hi[0])
        self.assertGreater(lo[1], hi[0])  # year range within sampling noise

    def test_decision_interval(self):
        lo, hi = wilson(MISS_DECISION, 892)
        self.assertTrue(0.18 < lo < 0.20)
        self.assertTrue(0.23 < hi < 0.25)


if __name__ == "__main__":
    unittest.main()
