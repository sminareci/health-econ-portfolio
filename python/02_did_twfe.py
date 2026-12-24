"""Step 2: TWFE DiD with state and year fixed effects, cluster-robust SE."""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PANEL = ROOT / "data" / "processed" / "medicaid_panel.csv"
OUT = ROOT / "outputs" / "tables" / "did_results.csv"

df = pd.read_csv(PANEL)

# TWFE DiD: Y_it = beta * treat_post_it + state FE + year FE + eps
model = smf.ols(
    "uninsured_rate ~ treat_post + C(state) + C(year)",
    data=df,
).fit(cov_type="cluster", cov_kwds={"groups": df["state"]})

beta = model.params["treat_post"]
se = model.bse["treat_post"]
ci = model.conf_int().loc["treat_post"]
pval = model.pvalues["treat_post"]
n_obs = int(model.nobs)
n_clusters = df["state"].nunique()

print("=== TWFE DiD: uninsured_rate ~ treat_post + C(state) + C(year) ===")
print(f"DiD estimate (beta):  {beta:.4f}")
print(f"Cluster-robust SE:    {se:.4f}")
print(f"95% CI:               [{ci[0]:.4f}, {ci[1]:.4f}]")
print(f"p-value:              {pval:.4g}")
print(f"N observations:       {n_obs}")
print(f"Clusters (states):    {n_clusters}")
print()
print(f"Interpretation: after 2014, expansion states saw an additional "
      f"{-beta * 100:.2f} pp reduction in the uninsured rate vs. control states,")
print(f"after accounting for state and year fixed effects.")
print()

OUT.parent.mkdir(parents=True, exist_ok=True)
pd.DataFrame([{
    "term": "treat_post",
    "estimate": beta,
    "std_error": se,
    "ci_low": ci[0],
    "ci_high": ci[1],
    "p_value": pval,
    "n_obs": n_obs,
    "n_clusters": n_clusters,
}]).to_csv(OUT, index=False)
print(f"Saved: {OUT}")