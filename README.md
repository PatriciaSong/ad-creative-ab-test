# Ad Creative A/B Test — Experiment Analysis & Dashboard

Practice project: end-to-end A/B test analysis for a (simulated) ad-network creative test, with a Tableau dashboard for monitoring the experiment.

**Data is simulated on purpose.** The generator builds in a known ground truth (variant B improves CTR mainly on iOS; conversion rate per click is nearly unchanged), so the analysis can be validated against what was actually planted — an exercise in experiment design and statistical evaluation, not data collection.

## Key findings

- **CTR:** variant B lifts CTR **+11.7%** relative (2.95% → 3.29%), z = 2.21, **p = 0.027**. The effect is concentrated on **iOS** (p = 0.0004); Android is flat.
- **Conversions:** no significant difference per click or per impression — B's extra clicks don't convert better.
- **Power check:** at ~25k impressions/variant the test is underpowered for a +10% relative CTR lift (needs ~54k/variant at 80% power) — the observed significance comes from the larger iOS effect.
- **Recommendation:** if the goal is engagement, ship B on iOS only; if the goal is conversions, extend the test before deciding.

## Dashboard

📊 Tableau Public: *(link here after publishing)*

Built from `data/tableau_agg.csv` (daily impressions/clicks/conversions by variant × platform × country).

## Repo structure

```
generate_data.py            # simulates 50k impressions with known ground truth
data/ab_impressions.csv     # impression-level data
data/tableau_agg.csv        # daily aggregate for Tableau
analysis/ab_test_analysis.ipynb   # z-tests, CIs, power check, segment deep dive
analysis/build_notebook.py  # dev helper that builds/executes the notebook
```

## Run it

```bash
pip install -r requirements.txt
python generate_data.py
jupyter notebook analysis/ab_test_analysis.ipynb
```

## Tableau checklist (~20 min)

1. Open Tableau Public → connect to text file → `data/tableau_agg.csv`.
2. Calculated fields: `CTR = SUM([clicks]) / SUM([impressions])`, `CVR = SUM([conversions]) / SUM([clicks])`.
3. Sheets:
   - **KPI cards** — CTR and CVR by variant (text tables, one per metric).
   - **Daily CTR trend** — line chart: date on columns, CTR on rows, color by variant.
   - **Segment breakdown** — bar chart: CTR by platform (and/or country), color by variant.
4. Combine into one dashboard, add a title + one-line takeaway, publish, and paste the link above.
