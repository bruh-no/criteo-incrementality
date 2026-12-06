import numpy as np
from scipy import stats

def required_sample_size(p_c, rel_lift, treat_share = 0.5, alpha = 0.05, power = 0.8):
    """Total users needed to detect a relative lift in a 0/1 metric.

    p_c: control (baseline) rate
    rel_lift: relative lift to detect, e.g. 0.05 for +5%
    treat_share: share of users in treatment (k)
    """
    p_t = p_c * (1 + rel_lift)
    diff = p_t - p_c
    z = stats.norm.ppf(1 - alpha/2) + stats.norm.ppf(power)

    N = z**2 * (p_t*(1-p_t)/treat_share + p_c*(1-p_c)/(1 -treat_share)) / (diff**2)
    
    return int(np.ceil(N))

def mde(se, alpha = 0.05, power = 0.8):
    """Minimum detectable effect (absolute) for an estimate with 
    standard error se, at the given alpha and power."""

    z = stats.norm.ppf(1 - alpha/2) + stats.norm.ppf(power)
    ans = z * se
    return ans