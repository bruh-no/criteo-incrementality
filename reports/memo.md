# Do Criteo's Ads Matter? Who should see them?

## Question
Do Criteo's display ads actually cause users to visit and convert, by how much, and which users should be shown ads?

## Recommendation
Keep running the ads: they clearly cause more visits and conversions. After adjusting for
pre-existing differences between the groups, users who could be shown ads visited about 17% more and converted about 46% more than users who couldn't. The effect is concentrated in a small group of users, so targeting can capture most of the benefit at a fraction of the cost. With a small budget (about 5–10% of users), show ads to the users a predictive model expects the ads to influence most: the top 5% capture 41% of the extra visits. With a broad budget (50% or more), simply targeting the users who visit most often works better. Either rule should be tested in a new experiment before rollout.

## Key results

| What we measured | Result | 95% CI |
|---|---|---|
| Extra visits from being eligible for ads | +0.63 percentage points (+17%) | 0.61 – 0.66 pts |
| Extra conversions from being eligible for ads | +0.090 percentage points (+46%) | 0.084 – 0.096 pts |
| Effect of actually seeing an ad, on visits | +17.6 percentage points | 16.9 – 18.3 pts |
| Effect of actually seeing an ad, on conversions | +2.5 percentage points | 2.3 – 2.7 pts |
| Share of extra visits from the top 5% of users (uplift model) | 41% | — |
| Share of extra visits from the top 30% of users | 83–85% | — |

Only 3.6% of eligible users were actually shown an ad, which is why the effect per exposed
user is much larger than the effect of eligibility.

## Who to target

Since the effect is largely concentrated in the top 30% of users that already browse heavily, the company should target them based on budget. If the company wants to use a smaller budget, it is more efficient to target using the uplift model (a model that predicts which users will change the most) since the top 5% of users still capture 41% of extra visits (vs 26% using heavy browsing). However, if the company has a broader budget, it is more worth it to target users that are heavier browsers at around 50% of users needed, as they capture around 96% of extra visits (vs 89% using uplift).

## Caveats

- This data combines several experiments, leaving many of the groups differing slightly.  I adjusted for recorded characteristics to correct this, but small differences could still remain.
- The user features are anonymized so responsive users are hard to identify in practical terms.
- There is no cost data that comes along with the ad data, so profit cannot be predicted.
- The uplift model prediction for heavy visitors is extremely noisy, so it misranks some heavy browsers very low.

## Next Steps

- Roll out the new targeting rule in a live-experiment with less people to test out the effects. 
- Collect ad costs and the value of each conversion during that experiment, to calculate the return on ad spend
- The uplift models must be regularized in order to match heavier visitor data less noisily.
