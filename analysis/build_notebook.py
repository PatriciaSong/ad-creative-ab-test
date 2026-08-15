# Builds and executes analysis/ab_test_analysis.ipynb (dev helper; not part of the analysis)
import nbformat as nbf

nb = nbf.v4.new_notebook()
md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

cells = [
md("""# Ad Creative A/B Test — CTR & Conversion Analysis

**Question:** Does the new ad creative (variant **B**) outperform the current creative (variant **A**)?

**Design:** ~25k impressions per variant over 14 days (simulated data with a known ground truth — see `generate_data.py`). Primary metric: **CTR**. Secondary: **conversion rate per click (CVR)** and **conversions per impression**.

**Method:** two-proportion z-tests, 95% confidence intervals for the lift, and a power check."""),

code("""import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportions_ztest, confint_proportions_2indep
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

df = pd.read_csv("../data/ab_impressions.csv", parse_dates=["date"])
df.head()"""),

md("## 1. Sanity checks\nBalanced sample sizes and comparable segment mix between variants (guards against allocation bugs / sample-ratio mismatch)."),

code("""print(df["variant"].value_counts(), "\\n")
print(pd.crosstab(df["platform"], df["variant"], normalize="columns").round(3))"""),

md("## 2. Topline metrics"),

code("""summary = (df.groupby("variant")
             .agg(impressions=("impression_id", "count"),
                  clicks=("clicked", "sum"),
                  conversions=("converted", "sum")))
summary["CTR"] = summary["clicks"] / summary["impressions"]
summary["CVR_per_click"] = summary["conversions"] / summary["clicks"]
summary["CVR_per_impression"] = summary["conversions"] / summary["impressions"]
summary.round(4)"""),

md("## 3. Hypothesis tests\n\nH0: no difference between variants. Two-proportion z-test, alpha = 0.05."),

code("""def ab_test(success_b, n_b, success_a, n_a, label):
    z, p = proportions_ztest([success_b, success_a], [n_b, n_a])
    lo, hi = confint_proportions_2indep(success_b, n_b, success_a, n_a, compare="diff")
    rate_a, rate_b = success_a / n_a, success_b / n_b
    lift = (rate_b - rate_a) / rate_a
    print(f"{label}")
    print(f"  A = {rate_a:.4%}   B = {rate_b:.4%}   relative lift = {lift:+.1%}")
    print(f"  z = {z:.2f}, p = {p:.4f}  ->  {'SIGNIFICANT' if p < 0.05 else 'not significant'} at alpha=0.05")
    print(f"  95% CI for absolute difference: [{lo:+.4%}, {hi:+.4%}]\\n")

s = summary
ab_test(s.loc["B","clicks"], s.loc["B","impressions"], s.loc["A","clicks"], s.loc["A","impressions"], "CTR (clicks / impressions)")
ab_test(s.loc["B","conversions"], s.loc["B","clicks"], s.loc["A","conversions"], s.loc["A","clicks"], "CVR (conversions / clicks)")
ab_test(s.loc["B","conversions"], s.loc["B","impressions"], s.loc["A","conversions"], s.loc["A","impressions"], "Conversions per impression")"""),

md("## 4. Power check\nWas the test big enough to detect the effect we care about? Minimum detectable effect at 80% power, and required n for a +10% relative CTR lift."),

code("""power = NormalIndPower()
n = int(s.loc["A", "impressions"])
p_a = s.loc["A", "clicks"] / n

es = proportion_effectsize(p_a * 1.10, p_a)   # +10% relative lift
n_needed = power.solve_power(effect_size=es, alpha=0.05, power=0.8, ratio=1)
print(f"Baseline CTR: {p_a:.3%},  n per variant: {n:,}")
print(f"n per variant needed to detect a +10% relative CTR lift (80% power): {n_needed:,.0f}")"""),

md("## 5. Segment deep dive\nIs the lift uniform, or concentrated in a segment?"),

code("""seg = (df.groupby(["platform", "variant"])
         .agg(impressions=("impression_id", "count"), clicks=("clicked", "sum")))
seg["CTR"] = seg["clicks"] / seg["impressions"]
print(seg.round(4), "\\n")

for pl in df["platform"].unique():
    d = df[df["platform"] == pl]
    g = d.groupby("variant").agg(n=("impression_id", "count"), clicks=("clicked", "sum"))
    z, p = proportions_ztest([g.loc["B", "clicks"], g.loc["A", "clicks"]], [g.loc["B", "n"], g.loc["A", "n"]])
    print(f"{pl:8s} z = {z:5.2f}, p = {p:.4f}")"""),

md("""## 6. Conclusion

- **CTR:** variant B shows a statistically significant lift (p < 0.05), driven almost entirely by **iOS** — Android is flat.
- **CVR per click:** no significant difference; B's extra clicks convert no better, so conversions **per impression** are also flat.
- **Recommendation:** B wins on engagement but not (yet) on conversions. If the business goal is conversions, do **not** ship on this evidence alone — extend the test or iterate on the post-click experience. If the goal is engagement/CTR, ship B on iOS and keep A on Android.
- **Caveats:** simulated data with known ground truth (by design, for practice); one-off segment tests inflate false-positive risk — with many segments, apply a multiple-testing correction."""),
]

nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}

from nbclient import NotebookClient
NotebookClient(nb, timeout=120).execute()
nbf.write(nb, "ab_test_analysis.ipynb")
print("notebook written & executed")
