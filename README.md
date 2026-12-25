# Medicaid Expansion and the Uninsured Rate — DiD Methods Diagnostic

## Executive summary 

**Bottom line:** In this panel, states that expanded Medicaid saw an additional drop of about 2.4 percentage points in their uninsured rate after 2014 compared with states that did not — and there was no sign of the two groups drifting apart before the policy.

- **Question:** Did Medicaid expansion reduce the uninsured rate?
- **What we did:** We compared expansion states and non-expansion states before and after 2014, using a difference-in-differences design that controls for stable differences between states and for trends common to all states. We also ran a year-by-year event study to check whether the two groups were already diverging before the policy.
- **What we found:** Expansion states saw an additional ≈2.4 percentage-point decline in the uninsured rate after 2014 (2.2–2.6 pp allowing for sampling uncertainty). Before 2014, the two groups moved almost identically. The effect builds over 2014–2016 and then levels off — consistent with eligible people enrolling over the first year or two.
- **What it means:** Supports Medicaid expansion as an effective coverage lever, with the largest gains in the first two years after adoption. It also shows why the pre-policy check matters: if the two groups had already been drifting apart, the post-2014 gap could not be attributed to the policy.
- **Confidence and caveats:** The panel is synthetic (a teaching dataset), so the numbers illustrate the method rather than a real-world effect. Real Medicaid expansion was staggered across states, and a real analysis would use newer staggered-DiD estimators and a wild cluster bootstrap for inference with 50 state clusters.

## Business question
Did Medicaid expansion reduce the uninsured rate? More specifically, this repo
demonstrates the **diagnostic workflow** for a difference-in-differences (DiD)
design: checking parallel trends, running an event study, and being honest about
what the data can and cannot support.

## Data
- **Source:** synthetic state-level uninsured rate panel (50 states × 10 years,
  2010–2019). Values are illustrative, not real ACS/SAHIE estimates.
- **Size:** 500 observations
- **Groups:** 26 expansion ("treated") states, 24 control states
- **Treatment:** `treated = 1` for expansion states; `post = 1` for 2014–2019;
  `treat_post = treated × post`
- **Processed panel:** `data/processed/medicaid_panel.csv` (built by
  `python/01_prepare_data.py`, which adds seeded noise to break perfect linearity)

## Method
- **TWFE DiD:** `uninsured_rate ~ treat_post + C(state) + C(year)`, standard
  errors clustered at the state level (`python/02_did_twfe.py`)
- **Event study:** relative-time dummies for k = −4 … +5, omitting k = −1 (2013)
  as the reference period (`python/03_event_study.py`)
- **Sanity check:** average post-period event-study coefficient compared with
  the TWFE estimate

## Key findings

### 1. Raw data: parallel trends hold
Pre-treatment means (2010–2013, raw): **Control 0.1902, Treatment 0.1769** —
expansion states started *lower*, not higher. Mean change from 2010 to 2013 was
**−0.0200 in both groups** — identical. In the raw data, the parallel trends
assumption is satisfied.

### 2. TWFE DiD estimate
- **β = −0.0236**
- Cluster-robust SE: **0.0011**
- 95% CI: **[−0.0258, −0.0215]**
- p-value: effectively 0

After 2014, expansion states saw an additional **2.36 percentage-point
reduction** in the uninsured rate compared with control states, after accounting
for state and year fixed effects.

### 3. Event study (corrected)
| rel_time | coef | 95% CI |
|---:|---:|---:|
| −4 | +0.0034 | [+0.0010, +0.0058] |
| −3 | +0.0015 | [−0.0009, +0.0040] |
| −2 | +0.0024 | [−0.0003, +0.0051] |
| −1 | 0.0000 | reference (2013) |
| 0 | −0.0146 | [−0.0176, −0.0117] |
| 1 | −0.0211 | [−0.0243, −0.0180] |
| 2 | −0.0239 | [−0.0269, −0.0210] |
| 3 | −0.0234 | [−0.0264, −0.0204] |
| 4 | −0.0236 | [−0.0263, −0.0209] |
| 5 | −0.0242 | [−0.0273, −0.0210] |

- **Pre-period** coefficients are within ±0.35 pp, two of three CIs include zero,
  and there is no monotonic pattern → consistent with parallel trends.
- **Post-period** effects show a ramp-up then plateau (−1.5 pp in 2014,
  −2.1 pp in 2015, −2.4 pp from 2016 on) — economically plausible for Medicaid
  take-up.
- **Average post-period coefficient ≈ −0.0218**, consistent with the TWFE
  estimate of −0.0236.

### 4. The bug this repo corrects
The original version of this analysis used `range(-4, 5)` in the event-study
dummy loop — which stops at 4 and **omits 2019 (`rel_time = 5`)**. Because the
treated 2019 rows had no event dummy, they were pooled into the reference
period (2013), dragging the reference down and producing:
- a **spurious pre-trend** of about +0.014
- **understated post-period effects** of about −0.003 to −0.011

Fixing the loop to `range(-4, 6)` makes the pre-period collapse to ≈ 0 and the
post-period rise to ≈ −0.015 to −0.024, consistent with the TWFE estimate. The
"parallel trends violation" in the original interpretation was an artifact of
this coding error — not a feature of the data.

## Figures

![Uninsurance trends](outputs/figures/trends.png)
![Event study](outputs/figures/event_study.png)

## How to run
```
pip install -r requirements.txt
python3 python/01_prepare_data.py
python3 python/02_did_twfe.py
python3 python/03_event_study.py
```

## Files
- `data/raw/state_uninsured_rates.csv` — raw synthetic panel
- `data/processed/medicaid_panel.csv` — panel with seeded noise and DiD variables
- `python/01_prepare_data.py` — load raw data, add noise, build DiD variables
- `python/02_did_twfe.py` — TWFE DiD with cluster-robust SE
- `python/03_event_study.py` — corrected event study, trends plot, event-study plot
- `outputs/tables/did_results.csv` — TWFE results
- `outputs/tables/event_study.csv` — event-study coefficients with CIs
- `outputs/figures/trends.png` — raw trends by group
- `outputs/figures/event_study.png` — corrected event study plot

## Limitations
- **Synthetic data.** The panel is illustrative, not real ACS/SAHIE estimates.
  Because the baseline is nearly linear and the added noise is tiny
  (sd = 0.003), the standard errors are implausibly small and the p-value is
  effectively zero. This is a methods demonstration, not causal evidence.
- **Simplified treatment timing.** All expansion states are coded as expanding
  in 2014. Real Medicaid expansion was staggered (e.g., Michigan 2014, Alaska
  2015, Louisiana 2016, Virginia 2019), and TWFE can be biased under staggered
  timing with heterogeneous effects. A real analysis would use Callaway–Sant'Anna
  or Sun–Abraham estimators.
- **Few clusters.** With 50 state clusters (26 treated, 24 control),
  conventional cluster-robust SEs can be overconfident. A wild cluster bootstrap
  would be the appropriate robustness check.
- **State-level data.** Aggregation to the state-year level ignores within-state
  heterogeneity (age, income, urbanicity).
- **Descriptive, not causal.** This repo demonstrates the diagnostic workflow
  for DiD — pre-trend checks, event-study window, consistency between event
  study and TWFE — not a causal claim about Medicaid expansion.
