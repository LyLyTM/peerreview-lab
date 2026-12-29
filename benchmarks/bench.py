"""Print the headline tables. Run: python3 -m benchmarks.bench"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from peerreview_lab.core import (
    MISS_RATING_LO, MISS_RATING_HI, MISS_UNLIMITED_LO, MISS_UNLIMITED_HI,
    MISS_DECISION, MISS_MEAN, citations_per_submission, top_cited_count,
    missed_count_range, capture, capture_lift, precision, odds_ratio,
    unlimited_gain_bounds, toy_miss_curve, reviewers_within,
    weakness_raised, weakness_union_toy, wilson,
    sample_size_two_proportions, quota_census, false_positive_rate,
    binormal_dprime, binormal_auroc, spearman_brown,
    implied_single_reviewer_r, sb_miss_curve, min_quota_for_miss,
    max_capture_at_quota, pareto_top_share,
    weakness_singleton_share_independent, reviews_per_extra_top_paper,
)


def pct(x):
    return f"{float(x) * 100:.2f}%"


print("== 1. Corpus ==")
print(f"citations/submission {float(citations_per_submission()):.2f}, "
      f"top-10% cited = {float(top_cited_count()):.1f} papers")
lo, hi = missed_count_range()
print(f"missed by top-20% rating: {float(lo):.1f}-{float(hi):.1f} papers")

print("\n== 2. Capture vs chance (quota 20%, chance miss 80%) ==")
for name, m in [("rating miss lo", MISS_RATING_LO), ("rating miss hi", MISS_RATING_HI),
                ("unlimited lo", MISS_UNLIMITED_LO), ("unlimited hi", MISS_UNLIMITED_HI)]:
    print(f"{name}: miss {pct(m)} capture {pct(capture(m))} "
          f"lift x{float(capture_lift(m)):.3f} precision {pct(precision(m))}")

print("\n== 3. Unlimited reviewers ==")
g = unlimited_gain_bounds()
print(f"miss reduction bounds {pct(g[0])} .. {pct(g[1])} (unpaired)")
for now, floor in [(MISS_RATING_LO, MISS_UNLIMITED_LO),
                   (MISS_RATING_HI, MISS_UNLIMITED_HI)]:
    row = " ".join(f"k={k}:{pct(toy_miss_curve(k, now, floor))}"
                   for k in (3, 4, 6, 10))
    print(f"toy curve {pct(now)}->{pct(floor)}: {row}; "
          f"within 1pp of floor k>={reviewers_within(F(1,100), now, floor)}, "
          f"within 5pp k>={reviewers_within(F(5,100), now, floor)}")

print("\n== 4. Decisions vs mean ratings (same quota, quota unstated) ==")
print(f"miss {pct(MISS_DECISION)} vs {pct(MISS_MEAN)}, gap {pct(MISS_MEAN-MISS_DECISION)}, "
      f"relative {pct((MISS_MEAN-MISS_DECISION)/MISS_MEAN)}, "
      f"capture OR {float(odds_ratio(capture(MISS_DECISION), capture(MISS_MEAN))):.3f}")
for q, p in quota_census(MISS_DECISION).items():
    print(f"  toy quota {pct(q)}: precision decision {pct(p)} "
          f"vs mean {pct(precision(MISS_MEAN, quota=q))}")
print(f"toy n/group to distinguish: "
      f"{sample_size_two_proportions(MISS_DECISION, MISS_MEAN):.0f}")

print("\n== 5. Methodological weaknesses ==")
print(f"raised {pct(weakness_raised())}, missed {pct(1-weakness_raised())}")
for model in ("overlap", "independent", "disjoint"):
    row = " ".join(f"k={k}:{pct(weakness_union_toy(k, model))}"
                   for k in (3, 4, 5, 6))
    print(f"  {model}: {row}")

print("\n== 6. Wilson toy intervals (n=892 top-cited) ==")
for name, m in [("rating lo", MISS_RATING_LO), ("rating hi", MISS_RATING_HI),
                ("decision", MISS_DECISION), ("mean", MISS_MEAN)]:
    a, b = wilson(m, 892)
    print(f"{name}: [{a*100:.2f}%, {b*100:.2f}%]")


print("\n== 7. Binormal signal toy (quota 20%) ==")
for name, m in [("rating lo", MISS_RATING_LO), ("rating hi", MISS_RATING_HI),
                ("unlimited lo", MISS_UNLIMITED_LO), ("unlimited hi", MISS_UNLIMITED_HI)]:
    print(f"{name}: FPR {pct(false_positive_rate(m))} d' {binormal_dprime(m):.4f} "
          f"AUROC {binormal_auroc(m):.4f}")

print("\n== 8. Spearman-Brown inversion toy (d' ~ sqrt(reliability)) ==")
for now, floor in [(MISS_RATING_LO, MISS_UNLIMITED_LO),
                   (MISS_RATING_HI, MISS_UNLIMITED_HI)]:
    r = implied_single_reviewer_r(now, floor)
    row = " ".join(f"k={k}:{sb_miss_curve(k, now, floor)*100:.2f}%"
                   for k in (1, 2, 3, 4, 6, 10))
    print(f"{pct(now)}->{pct(floor)}: implied r1 {r:.4f}, R3 {spearman_brown(3, r):.4f}; {row}")

print("\n== 9. Quota floors (exact) ==")
for name, m in [("rating lo", MISS_RATING_LO), ("decision", MISS_DECISION),
                ("mean", MISS_MEAN)]:
    print(f"{name}: miss {pct(m)} needs quota >= {pct(min_quota_for_miss(m))}")
print(f"max capture at quota 5%: {pct(max_capture_at_quota(F(1,20)))}")

print("\n== 10. Pareto citation concentration toy (top-10% share) ==")
for a in (1.2, 1.5, 2.0, 2.5, 3.0):
    print(f"alpha {a}: top-10% hold {pareto_top_share(a)*100:.2f}% of citations")

print("\n== 11. Singleton weaknesses + workload ==")
print(f"independent toy singleton share of raised: "
      f"{weakness_singleton_share_independent()*100:.2f}% (disjoint extreme 100%)")
for now, floor in [(MISS_RATING_LO, MISS_UNLIMITED_LO),
                   (MISS_RATING_HI, MISS_UNLIMITED_HI)]:
    gain = float(now) - sb_miss_curve(4, now, floor)
    print(f"4th reviewer SB gain {gain*100:.2f}pp -> "
          f"{float(reviews_per_extra_top_paper(F(gain).limit_denominator(10**6))):.0f} "
          f"extra reviews per extra top-cited paper captured")
