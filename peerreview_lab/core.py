"""Exact toy models around the headline numbers of arXiv:2612.42500.

Only the abstract was read. Nothing here reproduces the paper's data
linkage, rating model, Spearman-Brown fit or weakness matching; every
extra assumption is labelled a toy scenario. Rates are exact Fractions.
"""
import math
from fractions import Fraction as F

# --- Headline numbers from the abstract -------------------------------
N_SUBMISSIONS = 8915            # ICLR 2020-2022 submissions
N_CITATIONS = 409596            # citations over the following 3 years
CITE_YEARS = 3
TOP_CITE = F(1, 10)             # top 10% by citations
TOP_RATING = F(1, 5)            # top 20% by reviewer rating
MISS_RATING_LO = F(447, 1000)   # 44.7% of top-cited outside top-20% rating
MISS_RATING_HI = F(477, 1000)   # 47.7%
MISS_UNLIMITED_LO = F(301, 1000)  # 30.1% missed, unlimited reviewers (S-B)
MISS_UNLIMITED_HI = F(336, 1000)  # 33.6%
MISS_DECISION = F(214, 1000)    # 21.4% missed by actual decisions
MISS_MEAN = F(262, 1000)        # 26.2% missed by mean ratings, same quota
WEAKNESS_MISSED = F(608, 1000)  # 60.8% of methodological weaknesses not raised


def citations_per_submission():
    return F(N_CITATIONS, N_SUBMISSIONS)


def top_cited_count():
    """Exact (fractional) size of the top-10% cited group."""
    return N_SUBMISSIONS * TOP_CITE


def missed_count_range():
    """Fractional missed counts implied by the 44.7-47.7% range."""
    n = top_cited_count()
    return (n * MISS_RATING_LO, n * MISS_RATING_HI)


def capture(miss):
    return 1 - miss


def chance_miss(quota=TOP_RATING):
    """Miss rate of a random selection of the same quota."""
    return 1 - quota


def capture_lift(miss, quota=TOP_RATING):
    """Capture rate relative to random selection at the same quota."""
    return capture(miss) / quota


def precision(miss, quota=TOP_RATING, prevalence=TOP_CITE):
    """P(top-cited | selected) implied by a miss rate at a given quota."""
    return capture(miss) * prevalence / quota


def odds(p):
    return p / (1 - p)


def odds_ratio(p, q):
    return odds(p) / odds(q)


def rounding_interval(rate, decimals=3):
    """Interval of true rates that round to `rate` (given as a Fraction
    with denominator 10**decimals)."""
    half = F(1, 2 * 10 ** decimals)
    return (rate - half, rate + half)


def unlimited_gain_bounds():
    """Miss-rate reduction from unlimited reviewers, unpaired bounds:
    smallest pairing (44.7 -> 33.6) and largest (47.7 -> 30.1)."""
    return (MISS_RATING_LO - MISS_UNLIMITED_HI,
            MISS_RATING_HI - MISS_UNLIMITED_LO)


def toy_miss_curve(k, miss_now, miss_floor, k_now=3):
    """Toy diminishing-returns curve miss(k) = floor + b/k, anchored at
    miss(k_now) = miss_now. The abstract mentions a fourth reviewer, so
    k_now=3 is the toy baseline; the paper's own model is Spearman-Brown."""
    b = k_now * (miss_now - miss_floor)
    return miss_floor + b / k


def reviewers_within(eps, miss_now, miss_floor, k_now=3):
    """Smallest k with toy miss(k) within eps of the floor."""
    b = k_now * (miss_now - miss_floor)
    return math.ceil(b / eps)


def weakness_raised():
    return 1 - WEAKNESS_MISSED


def weakness_union_toy(k, model="independent", k_now=3):
    """Toy union detection of methodological weaknesses with k reviewers,
    anchored at weakness_raised() for k_now reviewers.
    independent: each reviewer spots each weakness w.p. p, union anchored.
    disjoint: reviewers never overlap (singleton-spotting extreme).
    overlap: perfect overlap, extra reviewers add nothing."""
    raised = weakness_raised()
    if model == "overlap":
        return raised
    if model == "disjoint":
        return min(F(1), raised * k / k_now)
    if model == "independent":
        p_miss_one = float(WEAKNESS_MISSED) ** (1.0 / k_now)
        return 1.0 - p_miss_one ** k
    raise ValueError(model)


def wilson(p, n, z=1.959964):
    p = float(p)
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (centre - half, centre + half)


def sample_size_two_proportions(p1, p2, z_alpha=1.959964, z_beta=0.841621):
    """Per-group n for 80% power, two-sided 5%, normal approximation."""
    p1, p2 = float(p1), float(p2)
    pbar = (p1 + p2) / 2
    num = (z_alpha * math.sqrt(2 * pbar * (1 - pbar))
           + z_beta * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return num / (p1 - p2) ** 2


def quota_census(miss, quotas=(F(1, 5), F(1, 4), F(3, 10), F(8, 25), F(2, 5))):
    """Precision at toy acceptance quotas for a given miss rate; the
    abstract does not state the acceptance quota behind 21.4%/26.2%."""
    return {q: precision(miss, quota=q) for q in quotas}


# --- v0.2: binormal signal, Spearman-Brown inversion, quota floors ---
from statistics import NormalDist as _ND

_NORM = _ND()


def false_positive_rate(miss, quota=TOP_RATING, prevalence=TOP_CITE):
    """Exact FPR implied by a miss rate at a given quota: the selected
    quota is prevalence*capture true positives plus the rest false."""
    return (quota - prevalence * capture(miss)) / (1 - prevalence)


def binormal_dprime(miss, quota=TOP_RATING, prevalence=TOP_CITE):
    """Toy equal-variance binormal signal strength d' of the rating
    score (top-cited vs rest) implied by one (miss, quota) point."""
    fpr = float(false_positive_rate(miss, quota, prevalence))
    return _NORM.inv_cdf(1 - fpr) - _NORM.inv_cdf(float(miss))


def binormal_auroc(miss, quota=TOP_RATING, prevalence=TOP_CITE):
    return _NORM.cdf(binormal_dprime(miss, quota, prevalence) / math.sqrt(2))


def miss_at_dprime(d, quota=TOP_RATING, prevalence=TOP_CITE):
    """Inverse of binormal_dprime: miss rate at fixed quota for signal
    strength d (fixed point on capture)."""
    cap = 0.5
    for _ in range(100):
        fpr = (float(quota) - float(prevalence) * cap) / (1 - float(prevalence))
        t = _NORM.inv_cdf(1 - fpr)
        cap = 1 - _NORM.cdf(t - d)
    return 1 - cap


def spearman_brown(k, r):
    """Reliability of the mean of k reviewers with single-reviewer
    reliability r."""
    return k * r / (1 + (k - 1) * r)


def implied_single_reviewer_r(miss_now, miss_floor, k_now=3):
    """Toy inversion: if d' grows like sqrt(reliability) and the floor
    is the k->infinity limit, the two miss rates imply R(k_now) and
    hence the single-reviewer reliability r."""
    ratio = binormal_dprime(miss_now) / binormal_dprime(miss_floor)
    rel = ratio * ratio
    return rel / (k_now - (k_now - 1) * rel)


def sb_miss_curve(k, miss_now, miss_floor, k_now=3):
    """Toy miss(k) under Spearman-Brown signal growth anchored at
    miss(k_now)=miss_now and miss(inf)=miss_floor."""
    r = implied_single_reviewer_r(miss_now, miss_floor, k_now)
    d_inf = binormal_dprime(miss_floor)
    return miss_at_dprime(d_inf * math.sqrt(spearman_brown(k, r)))


def min_quota_for_miss(miss, prevalence=TOP_CITE):
    """Exact smallest selection quota that can achieve this miss rate:
    captured top-cited papers alone fill prevalence*capture of all
    submissions, so any smaller quota makes the miss rate impossible."""
    return prevalence * capture(miss)


def max_capture_at_quota(quota, prevalence=TOP_CITE):
    return min(F(1), quota / prevalence)


def pareto_top_share(alpha, p=TOP_CITE):
    """Toy Pareto citation concentration: share of all citations held
    by the top-p fraction if citations ~ Pareto(alpha). The abstract
    gives only the mean, so this is a scenario table, not a fit."""
    return float(p) ** ((alpha - 1) / alpha)


def weakness_singleton_share_independent(k_now=3):
    """Under the independent-spotting toy anchored at 39.2% raised,
    the share of raised weaknesses seen by exactly one reviewer.
    Most-singleton is already predicted by independence."""
    p = 1 - float(WEAKNESS_MISSED) ** (1.0 / k_now)
    return k_now * p * (1 - p) ** (k_now - 1) / float(weakness_raised())


def reviews_per_extra_top_paper(gain_pp):
    """Toy workload: one extra reviewer on every submission costs
    N_SUBMISSIONS reviews; at a miss reduction of gain_pp (Fraction of
    the top-cited group) it captures gain_pp*top_cited_count extra
    top-cited papers."""
    return F(N_SUBMISSIONS) / (gain_pp * top_cited_count())
