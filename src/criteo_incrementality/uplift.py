import numpy as np

def qini_curve(df, score):
    """Cumulative extra visits when targeting users in order of `score`, highest first."""
    d = df.sort_values(score, ascending=False)
    treated = (d["treatment"] == 1).to_numpy()
    visit = d["visit"].to_numpy()

    n_t = np.cumsum(treated)                     # treated users so far
    n_c = np.cumsum(~treated)                    # control users so far
    y_t = np.cumsum(visit * treated)             # visits among treated so far
    y_c = np.cumsum(visit * ~treated)            # visits among control so far

    scale = np.divide(n_t, n_c, out=np.zeros(len(d)), where=n_c > 0)   # avoid dividing by 0 at the start
    extra = y_t - y_c * scale
    frac = np.arange(1, len(d) + 1) / len(d)     # share of users targeted so far
    return frac, extra