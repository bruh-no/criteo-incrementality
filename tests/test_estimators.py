import numpy as np
import pandas as pd
from criteo_incrementality.estimators import adjusted_lift
from criteo_incrementality.estimators import diff_in_proportions

# Simulated experiment size: realistic 85/15 split, small enough to run fast
N_T, N_C = 85_000, 15_000
N_SIMS = 1_000


def test_false_positive_rate():
    """With no true effect, about 5% of experiments should come out significant."""
    rng = np.random.default_rng(0)       # fixed seed, so the test gives the same answer every run
    p = 0.04                             # SAME visit rate in both groups, so the true effect is zero

    significant = 0
    for _ in range(N_SIMS):
        x_t = rng.binomial(N_T, p)       # simulated visits among treated users
        x_c = rng.binomial(N_C, p)       # simulated visits among control users
        res = diff_in_proportions(x_t, N_T, x_c, N_C)
        if res["ci_high"] < 0 or res["ci_low"] > 0:         # when is the result significant? (use the CI)
            significant += 1

    rate = significant / N_SIMS
    assert 0.035 < rate < 0.065, rate   # check that rate is between 0.035 and 0.065

def test_ci_coverage():
    """95% CIs should contain the true effect about 95% of the time."""
    rng = np.random.default_rng(1)
    p_c, p_t = 0.04, 0.05
    true_lift = p_t - p_c          # the true absolute lift
    true_rel = (p_t - p_c) / p_c          # the true relative lift

    covered_abs = 0
    covered_rel = 0
    for _ in range(N_SIMS):
        x_t = rng.binomial(N_T, p_t)
        x_c = rng.binomial(N_C, p_c)
        res = diff_in_proportions(x_t, N_T, x_c, N_C)
        if res["ci_low"] < true_lift and res["ci_high"] > true_lift:              # does the absolute CI contain true_lift?
            covered_abs += 1
        if res["rel_ci_low"] < true_rel and res["rel_ci_high"] > true_rel:              # does the relative CI contain true_rel?
            covered_rel += 1

    assert 0.935 < covered_abs / N_SIMS < 0.965, covered_abs / N_SIMS
    assert 0.935 < covered_rel / N_SIMS < 0.965, covered_rel / N_SIMS

def test_regression_matches_diff_in_proportions():
    """An unadjusted regression should give the same lift and SE as the two-proportion test."""
    rng = np.random.default_rng(3)
    n = 20_000
    treatment = (rng.random(n) < 0.85).astype(int)                            # ~85% treated
    visit = (rng.random(n) < np.where(treatment == 1, 0.05, 0.04)).astype(int)
    df = pd.DataFrame({"treatment": treatment, "visit": visit})

    reg = adjusted_lift(df, "visit ~ treatment")

    t = df[df.treatment == 1]
    c = df[df.treatment == 0]
    dp = diff_in_proportions(x_t=t["visit"].sum(), n_t=len(t),
                             x_c=c["visit"].sum(), n_c=len(c))

    assert np.isclose(reg["coef"], dp["lift"])
    assert np.isclose(reg["se"], dp["se"], rtol=1e-3)