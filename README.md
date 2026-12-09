# Ad Incrementality Analysis: Criteo Uplift Dataset

Does online advertising cause users to visit a site, and for which people? An end-to-end analysis of a 13.9M-user randomized ad experiment, in SQL (DuckDB) and Python.

**[Read the one-page summary →](reports/memo.md)**

## Findings so far

**Phase 1: Is the experiment trustworthy?**
Confirmed that there is no leakage into the control data (confirmed by 02_sanity_checks.sql). The split ratio is 85% treatment and 15% control (treatment being able to be exposed to ads and control being not exposed to ads). Additionally, likely because of that, the SMD for all 12 of these features are not exactly balanced and are out of range from random chance, with the max at around 0.049. Practically, their averages are very close, but due to the extremely large sample size, they fall outside of chance range. Due to these circumstances, I performed the statistical analyses with both unadjusted and feature-adjusted effects to check whether this imbalance is significant. Only about 3.6% of treated users in this data were actually shown an ad. The effects on EXPOSED users are calculated differently.


![Covariate balance](reports/balance.png)

**Phase 2: The Main Effects of Ad Eligibility**
Compared to the control group, visits increased by 27.1% (95% CI: 26.2%–28.0%) and conversions increased by 59.4% (95% CI: 54.3%-64.6%) . I confirmed the legitimacy of these numbers by computing the intervals with the Delta method and checking them with a bootstrap. However, these numbers are from unadjusted estimates and the next phase of this project investigates the impact of adjusting the imbalance of user features on these estimates.

![Main Effects](reports/main_effect.png)

**Phase 3: Data Adjustment Findings**

| Outcome | Method | Absolute lift (95% CI) | Relative lift |
|---|---|---|---|
| Visits | Unadjusted | 0.0103 (0.0101–0.0106) | 27.1% |
| Visits | Linear adjustment | 0.0070 (0.0067–0.0072) | 18.3% |
| Visits | **CUPAC** | **0.0063 (0.0061–0.0066)** | **16.6%** |
| Conversions | Unadjusted | 0.00115 (0.00109–0.00122) | 59.4% |
| Conversions | Linear adjustment | 0.00092 (0.00085–0.00098) | 47.3% |
| Conversions | **CUPAC** | **0.00090 (0.00084–0.00096)** | **46.5%** |

In this phase, I ran linear adjustment and CUPAC (cross fitted lightGBM prediction) on visits and conversions in order to investigate how the estimates would change as I accounted for other variables in the data. These findings actually had substantial change, lowering the relative lift from about 27.1% to 16.6% for the visits and from 59.4% to 46.5% for conversions (CUPAC). The reason is that the original findings in Phase 2 did not take other features into account and in this phase it was discovered that treated users had more of features that predict visiting and conversion, meaning part of the original lift was not caused by the ads. However, while these findings did yield substantial results, this adjustment only corrects imbalance in the features in the dataset, so bias could still remain. Also relative lifts are approximate and not exact.

**Phase 4 Wald Estimator**
Previously, phases 2 and 3 adjusted the lift by looking at user eligibilitys effect on visits and conversions. However, only 3.6% of users that were eligible were ever shown an ad, so we investigate the ad's effect per exposed user. In using the Wald Estimator, dividing the original estimated coefficient by the share of treated and exposed users rate, I found that the probability of visiting increased by 17.6 percentage points (16.9-18.3) and conversion by about 2.5 (2.3-2.7) percentage points (CUPAC). I did not simply compare exposed users versus control users since that comparison suffers from selection bias. Naively, that gap would be about 37.6 percentage points, significantly greater than the real effect. Additionally, treated users who were never shown the ad visited less than control (3.49% vs 3.82%), further showing that the exposure goes disproportionately to heavier browsers.

![Phase 4 Bias](reports/phase4_bias.png)

**Phase 5 Minimum Detectable Effect**
In this phase, I investigated both the minimum detectable effect and required sample size for all of our methods in phase 3. In our findings displayed below for sample size, we found that conversions needed about 20 times more (12.8M vs 624k) samples in order confidently find a 5% effect tested at both an 85/15 and 50/50 split for control and treatment, while visits needed a substantially smaller amount. This makes sense, being that the base rate for conversions was much smaller, meaning that we would have to have a lot of data in order to accurately assess the rare event. Additionally, in this case it makes sense for a company such as Criteo to utilize the 85/15 split, being that an advertisement company might not want to split advertisements 50/50 as they would lose out on a large amount of revenue, so even though 50/50 is more efficient statistically speaking, it is a trade off for revenue from a business standpoint.

As for the MDE, I found that all methods utilized for visits could reliably detect a 1% effect at minimum and conversions could reliably detect an effect of 5% at minimum. The 17% and 46% effect findings for visits and conversions, respectively, rise well above these thresholds, cementing their reliability. Furthermore, we can see that CUPAC lowered the MDE the most for both visits and conversions, meaning that smaller sample sizes are needed for the same effect, reducing sample size by 30% for visits, useful for future experiments if needed.

*Users needed to detect a 5% relative lift (80% power, α = 0.05)*
| metric     |    n_85_15 |   n_50_50 |   ratio |
|:-----------|-----------:|----------:|--------:|
| visit      |    624,422 |   323,758 |    1.93 |
| conversion | 12,778,863 | 6,630,194 |    1.93 |


*Minimum detectable effect of this experiment (relative, 80% power)*
| outcome    | method     | rel_mde   |
|:-----------|:-----------|:----------|
| visit      | Unadjusted | 1.07%     |
| visit      | Linear     | 0.93%     |
| visit      | CUPAC      | 0.89%     |
| conversion | Unadjusted | 4.97%     |
| conversion | Linear     | 4.67%     |
| conversion | CUPAC      | 4.65%     |

**Phase 6 T-Learner Ranking**
In this phase, my goal was to properly investigate if certain groups of users were more likely to respond than others, allowing for more accurate targeting of treatment for Criteo. To do this, I used the T-learner method, building two models total. One of these models was trained only on the treated users and the other was trained only on control users from the training data. After these models were trained, I then used the testing data and calculated each user's predicted increase in visitation probability by subtracting the control models prediction from the treatment models prediction. I then split the data into 10 deciles based on the models overall prediction. The T-learner model ranked users very well, with average predictions relatively equal to the actual average uplifts. Additionally, compared to the heavy visitor rule baseline using only the control model, I found that by only using 30% of the highest ranked users on both metrics about 83-85% of all extra visits were accounted for. Additionally, it appears that within the first 5% ranked users the T-learner performed better, catching 41% of all extra visits compared to only 26% with the baseline control model. However, the T-learner ranking loses to the heavy visitor rule when targeting broadly, capturing 89% compared to the heavy visitor rule's 96% of extra visits when targeting 50% of users. This is because the T-learner, for heavy visitors, has both models predicting large values, so their difference swings widely. This is evident in decile 0's 9.9% control visit rate.

![Qini curve](reports/phase6_qini.png)

**Phase 7 Validation tests**
In this phase I added tests on simulated data where the true effect is known to make sure statistical methods used throughout were working as intended: false positive rate (~5%), coverage of absolute and relative CI (~95%), power of the sample size formula (~80%), and agreement of regression and two proportion estimators.
Run these tests with `uv run pytest`

## Data
Criteo Uplift Prediction Dataset v2.1 ([Hugging Face](https://huggingface.co/datasets/criteo/criteo-uplift)),
licensed CC BY-NC-SA 4.0. The data is not included in this repo.

Diemert, E., Betlei, A., Renaudin, C., & Amini, M.-R. (2018). *A Large Scale Benchmark for
Uplift Modeling.* AdKDD Workshop, KDD 2018.

## How to reproduce
```bash
uv sync
uv run python scripts/01_download.py
uv run python scripts/02_load.py
uv run python scripts/03_sanity.py
```

## Project structure
- `sql/`: all data aggregation queries
- `src/criteo_incrementality/`: Python helpers and estimators
- `analysis/`: notebooks that produce the figures
- `reports/`: figures and the final memo