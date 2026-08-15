"""Simulate impression-level data for an ad-creative A/B test.

Scenario: an ad network tests a new ad creative (variant B) against the
current creative (variant A). Each row is one impression. The simulation
builds in a known ground truth so the analysis can be validated:
  - CTR:  A = 3.0%, B ~ 3.35% overall (lift concentrated on iOS)
  - CVR (conversion per click): A = 8.0%, B = 8.2%  (small, likely not significant)
"""

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)

N_PER_VARIANT = 25_000
DAYS = pd.date_range("2026-08-01", periods=14, freq="D")
PLATFORMS = ["iOS", "Android"]
PLATFORM_W = [0.45, 0.55]
COUNTRIES = ["US", "CA", "GB", "DE", "JP"]
COUNTRY_W = [0.40, 0.10, 0.15, 0.15, 0.20]

# ground-truth click rates: variant B improves mainly on iOS
CTR = {
    ("A", "iOS"): 0.031, ("A", "Android"): 0.029,
    ("B", "iOS"): 0.040, ("B", "Android"): 0.031,
}
CVR = {"A": 0.080, "B": 0.084}  # conversion rate among clicks


def simulate(variant: str) -> pd.DataFrame:
    n = N_PER_VARIANT
    df = pd.DataFrame({
        "variant": variant,
        "date": RNG.choice(DAYS, n),
        "platform": RNG.choice(PLATFORMS, n, p=PLATFORM_W),
        "country": RNG.choice(COUNTRIES, n, p=COUNTRY_W),
    })
    p_click = df["platform"].map(lambda pl: CTR[(variant, pl)])
    df["clicked"] = RNG.random(n) < p_click
    df["converted"] = df["clicked"] & (RNG.random(n) < CVR[variant])
    return df


def main() -> None:
    df = pd.concat([simulate("A"), simulate("B")], ignore_index=True)
    df = df.sample(frac=1, random_state=7).reset_index(drop=True)
    df["impression_id"] = df.index + 1
    cols = ["impression_id", "date", "variant", "platform", "country", "clicked", "converted"]
    df = df[cols]
    df.to_csv("data/ab_impressions.csv", index=False)

    agg = (
        df.groupby(["date", "variant", "platform", "country"], as_index=False)
          .agg(impressions=("impression_id", "count"),
               clicks=("clicked", "sum"),
               conversions=("converted", "sum"))
    )
    agg.to_csv("data/tableau_agg.csv", index=False)
    print(f"impressions: {len(df):,}  |  agg rows for Tableau: {len(agg):,}")
    print(df.groupby("variant")[["clicked", "converted"]].mean())


if __name__ == "__main__":
    main()
