import numpy as np
from scipy import stats
from sklearn.base import clone
import statsmodels.formula.api as smf


def diff_in_proportions(x_t, n_t, x_c, n_c, alpha=0.05):
    """Absolute lift (p_t - p_c) with a normal-approximation confidence interval.

    x_t, x_c: number of successes (e.g. visits) in treatment and control
    n_t, n_c: number of users in treatment and control
    """

    p_t = x_t / n_t
    p_c = x_c / n_c

    lift = p_t - p_c

    var_t = p_t * (1 - p_t) / n_t
    var_c = p_c * (1 - p_c) / n_c

    se = np.sqrt(var_t + var_c)

    z_crit = stats.norm.ppf(1 - alpha / 2)    # 1.96 when alpha = 0.05
    ci_low, ci_high = lift - z_crit * se, lift + z_crit * se

    z = lift / se

    rel_lift = lift / p_c

    se_rel = np.sqrt((var_t/ p_c**2) + (p_t**2 * var_c / p_c**4))
    rel_ci_low, rel_ci_high = (rel_lift - z_crit * se_rel, rel_lift + z_crit * se_rel)

    return {
        "lift": lift, "se": float(se), "z": z, "ci_low": ci_low, "ci_high": ci_high, 
        "rel_lift": rel_lift, "se_rel": se_rel, "rel_ci_low": rel_ci_low, 
        "rel_ci_high": rel_ci_high
    }


def bootstrap_rel_lift(x_t, n_t, x_c, n_c, n_boot=10_000, alpha=0.05, seed=42):
    """Percentile bootstrap CI for relative lift, using binomial resampling of each group."""

    rng = np.random.default_rng(seed)
    p_t, p_c = x_t / n_t, x_c / n_c

    x_t_boot = rng.binomial(n_t, p_t, size=n_boot)   # 10,000 simulated treated visit counts
    x_c_boot = rng.binomial(n_c, p_c, size=n_boot)

    rate_t = x_t_boot / n_t
    rate_c = x_c_boot / n_c
    rel_boot = (rate_t - rate_c) / rate_c

    ci_low, ci_high = np.percentile(rel_boot, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return {"rel_ci_low": float(ci_low), "rel_ci_high": float(ci_high)}

def cross_fit_predictions(df, features, target, fold, model):
    preds = np.full(len(df), np.nan)
    for k in np.unique(fold):
        train = df[fold != k]
        m = clone(model)
        m.fit(train[features], train[target])
        preds[fold == k] = m.predict_proba(df.loc[fold == k, features])[:, 1]
    return preds

def adjusted_lift(df, formula, alpha = 0.05):
    reg = smf.ols(formula, data = df).fit(cov_type = "HC1")
    coef = reg.params["treatment"]
    se = reg.bse["treatment"]

    z_crit = stats.norm.ppf(1 - alpha / 2)

    ci_low, ci_high = coef - z_crit * se, coef + z_crit * se

    return {"coef": float(coef), "se": float(se),
            "ci_low": float(ci_low), "ci_high": float(ci_high)}
