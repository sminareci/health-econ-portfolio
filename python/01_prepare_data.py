"""Step 1: load the state-level uninsured rate panel, add seeded noise,
create DiD variables, and save the processed panel.

Data: synthetic state-level uninsured rates, 50 states x 10 years (2010-2019).
      Values are illustrative, not real ACS/SAHIE estimates.
"""
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "state_uninsured_rates.csv"
OUT = ROOT / "data" / "processed" / "medicaid_panel.csv"

df = pd.read_csv(RAW)

print("=== Raw data ===")
print(f"Shape: {df.shape}")
print(f"States: {df['state'].nunique()}")
print(f"Years:  {df['year'].min()}-{df['year'].max()}")
print(f"Expansion states: {df[df['treated'] == 1]['state'].nunique()}")
print(f"Control states:   {df[df['treated'] == 0]['state'].nunique()}")
print()

# Pre-treatment means (2010-2013), raw data
pre = df[df["year"] < 2014]
pre_means = pre.groupby("treated")["uninsured_rate"].mean()
print("=== Pre-treatment means (2010-2013, raw) ===")
print(f"  Control:    {pre_means[0]:.4f}")
print(f"  Treatment:  {pre_means[1]:.4f}")
print()

# Raw pre-trend check: mean change 2010 -> 2013 by group
piv = df.pivot_table(index="state", columns="year", values="uninsured_rate")
change = (piv[2013] - piv[2010]).rename("change_2010_2013").reset_index()
change = change.merge(df[["state", "treated"]].drop_duplicates(), on="state")
print("=== Raw pre-trend: mean change 2010 -> 2013 ===")
print(change.groupby("treated")["change_2010_2013"].mean().to_string())
print()

# Add seeded noise to break perfect linearity (teaching-data step)
np.random.seed(42)
df["uninsured_rate"] = df["uninsured_rate"] + np.random.normal(0, 0.003, size=len(df))
df["uninsured_rate"] = df["uninsured_rate"].clip(0.02, 0.45)

# DiD variables
df["post"] = (df["year"] >= 2014).astype(int)
df["treat_post"] = df["treated"] * df["post"]
df["rel_time"] = df["year"] - 2014

OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)
print(f"Saved processed panel: {OUT}")
print(f"Shape: {df.shape}")
print(df.head().to_string())