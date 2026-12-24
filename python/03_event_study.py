"""Step 3: event-study diagnostics (corrected).

Relative-time dummies for k = -4..5, omitting k = -1 (2013) as the reference
period. The event-study window must include k = 5 (2019); omitting it pools
2019 into the reference period and manufactures a spurious pre-trend.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PANEL = ROOT / "data" / "processed" / "medicaid_panel.csv"
FIG_DIR = ROOT / "outputs" / "figures"
TAB_DIR = ROOT / "outputs" / "tables"
FIG_DIR.mkdir(parents=True, exist_ok=True)
TAB_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(PANEL)

# ------------------------------------------------------------------
# Figure: raw trends by group
# ------------------------------------------------------------------
mean_by_group = df.groupby(["year", "treated"])["uninsured_rate"].mean().reset_index()
fig, ax = plt.subplots(figsize=(8, 4.5))
for treated, label in [(1, "Expansion States"), (0, "Control States")]:
    sub = mean_by_group[mean_by_group["treated"] == treated]
    ax.plot(sub["year"], sub["uninsured_rate"], marker="o", label=label)
ax.axvline(2014, color="red", linestyle="--", alpha=0.6, label="Medicaid Expansion (2014)")
ax.set_xlabel("Year")
ax.set_ylabel("Mean Uninsured Rate")
ax.set_title("Uninsurance Trends: Expansion vs. Control States")
ax.legend()
plt.tight_layout()
plt.savefig(FIG_DIR / "trends.png", dpi=150)
plt.close()
print(f"Saved {FIG_DIR / 'trends.png'}")

# ------------------------------------------------------------------
# Event-study dummies: k = -4..5, reference k = -1 (2013)
# ------------------------------------------------------------------
EVENT_KS = list(range(-4, 6))  # includes 5 (2019)

event_dummies = []
for k in EVENT_KS:
    if k == -1:
        continue
    if k < 0:
        col = f"rt_neg{abs(k)}"
    elif k == 0:
        col = "rt_0"
    else:
        col = f"rt_pos{k}"
    df[col] = ((df["rel_time"] == k) & (df["treated"] == 1)).astype(int)
    event_dummies.append(col)

formula = "uninsured_rate ~ " + " + ".join(event_dummies) + " + C(state) + C(year)"
es_model = smf.ols(formula, data=df).fit(
    cov_type="cluster", cov_kwds={"groups": df["state"]}
)

es_rows = []
for k in EVENT_KS:
    if k == -1:
        es_rows.append({
            "rel_time": k, "coef": 0.0,
            "ci_low": 0.0, "ci_high": 0.0,
            "note": "reference period (2013)",
        })
    else:
        if k < 0:
            col = f"rt_neg{abs(k)}"
        elif k == 0:
            col = "rt_0"
        else:
            col = f"rt_pos{k}"
        es_rows.append({
            "rel_time": k,
            "coef": es_model.params[col],
            "ci_low": es_model.conf_int().loc[col, 0],
            "ci_high": es_model.conf_int().loc[col, 1],
            "note": "",
        })

es_df = pd.DataFrame(es_rows)
es_df.to_csv(TAB_DIR / "event_study.csv", index=False)
print(f"Saved {TAB_DIR / 'event_study.csv'}")
print()
print(es_df.to_string(index=False))
print()

# Sanity check: average post-period coefficient vs. TWFE
post_mean = es_df[es_df["rel_time"] >= 0]["coef"].mean()
print(f"Average post-period event-study coefficient: {post_mean:.4f}")
print(f"(TWFE DiD estimate from step 2 was -0.0236)")

# ------------------------------------------------------------------
# Event-study plot
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.errorbar(
    es_df["rel_time"], es_df["coef"],
    yerr=[es_df["coef"] - es_df["ci_low"], es_df["ci_high"] - es_df["coef"]],
    fmt="o", color="#2166ac", capsize=4,
)
ax.axhline(0, color="grey", linestyle="--", alpha=0.6)
ax.axvline(-0.5, color="red", linestyle="--", alpha=0.6, label="Expansion (2014)")
ax.set_xlabel("Years Relative to Expansion (2014 = 0)")
ax.set_ylabel("Effect on Uninsured Rate")
ax.set_title("Event Study: Parallel Trends & Treatment Dynamics")
ax.set_xticks(EVENT_KS)
ax.legend()
plt.tight_layout()
plt.savefig(FIG_DIR / "event_study.png", dpi=150)
plt.close()
print(f"Saved {FIG_DIR / 'event_study.png'}")