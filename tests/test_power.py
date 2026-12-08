import numpy as np

from criteo_incrementality.estimators import diff_in_proportions
from criteo_incrementality.power import required_sample_size

N_SIMS = 1_000

def test_power_matches_sample_size():
    """At the recommended sample size, about 80% of experiments should detect the effect."""
    rng = np.random.default_rng(2)
    p_c, rel_lift, k = 0.04, 0.10, 0.85
    p_t = p_c * (1 + rel_lift)

    n = required_sample_size(p_c, rel_lift, treat_share=k)
    n_t = round(k * n)          # split the total into treatment and control
    n_c = n - n_t

    significant = 0
    for _ in range(N_SIMS):
        x_t = rng.binomial(n_t, p_t)
        x_c = rng.binomial(n_c, p_c)
        res = diff_in_proportions(x_t, n_t, x_c, n_c)
        if res["ci_low"] > 0 or res["ci_high"] < 0:
            significant += 1

    rate = significant / N_SIMS
    assert 0.765 < rate < 0.835, rate