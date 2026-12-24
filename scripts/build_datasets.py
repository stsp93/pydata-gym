"""Deterministically build the 5 new compact CSV datasets in datasets/.

Provenance:
- california_housing_sample.csv: Stratified 600-row sample from sklearn.datasets.fetch_california_housing
  (1990 US Census, Public Domain / BSD-3 loader) + derived geographic Region & ~4% realistic NaNs.
- wine_chemistry.csv: Complete 178-row UCI Wine dataset via sklearn.datasets.load_wine (BSD-3 / UCI).
- diabetes_progression.csv: Complete 442-row Efron et al. (2004) Diabetes dataset via
  sklearn.datasets.load_diabetes(scaled=False) (BSD-3 / StatLib).
- auto_mpg_clean.csv: Complete 398-row StatLib / CMU Auto MPG benchmark (with its 6 natural horsepower NaNs).
- retail_events.csv: Deterministic 420-row transactional cohort dataset (MIT) built for Method Chaining,
  MultiIndex, merge_asof, dirty-data auditing, GroupKFold, and TimeSeriesSplit lessons.
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.datasets import fetch_california_housing, load_diabetes, load_wine

DATASETS_DIR = Path(__file__).resolve().parents[1] / "datasets"
SEABORN_MPG_URL = "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/mpg.csv"


def _assign_ca_region(lat: float, lon: float) -> str:
    if 36.8 <= lat <= 38.6 and -123.0 <= lon <= -121.2:
        return "BayArea"
    if lat < 34.6 and lon > -119.5:
        return "SoCal"
    if 34.6 <= lat < 36.8 and lon <= -119.8:
        return "CentralCoast"
    return "Inland"


def build_california_housing() -> Path:
    bunch = fetch_california_housing(as_frame=True)
    df = bunch.frame.copy()
    # Filter extreme clipped outliers for clearer educational diagnostics, then stratify by target quintile
    df["_q"] = pd.qcut(df["MedHouseVal"], q=5, labels=False)
    parts = [
        grp.sample(n=120, random_state=42 + int(q))
        for q, grp in df.groupby("_q", sort=True)
    ]
    sample = pd.concat(parts, ignore_index=True).drop(columns=["_q"])
    sample = sample.sample(frac=1.0, random_state=42).reset_index(drop=True)

    sample["Region"] = [
        _assign_ca_region(float(lat), float(lon))
        for lat, lon in zip(sample["Latitude"], sample["Longitude"])
    ]

    # Introduce deterministic realistic missingness (~4% AveBedrms, ~2.5% Region)
    rng = np.random.default_rng(42)
    bed_na = rng.choice(len(sample), size=24, replace=False)
    reg_na = rng.choice(len(sample), size=15, replace=False)
    sample.loc[bed_na, "AveBedrms"] = np.nan
    sample.loc[reg_na, "Region"] = np.nan

    for col in ("MedInc", "AveRooms", "AveBedrms", "AveOccup", "MedHouseVal"):
        sample[col] = sample[col].round(3)
    for col in ("Latitude", "Longitude"):
        sample[col] = sample[col].round(2)
    sample["HouseAge"] = sample["HouseAge"].round(0).astype(int)
    sample["Population"] = sample["Population"].round(0).astype(int)

    cols = [
        "MedInc",
        "HouseAge",
        "AveRooms",
        "AveBedrms",
        "Population",
        "AveOccup",
        "Latitude",
        "Longitude",
        "Region",
        "MedHouseVal",
    ]
    out = DATASETS_DIR / "california_housing_sample.csv"
    sample[cols].to_csv(out, index=False)
    return out


def build_wine_chemistry() -> Path:
    bunch = load_wine(as_frame=True)
    df = bunch.frame.copy()
    df["cultivar"] = df["target"].map({0: "class_0", 1: "class_1", 2: "class_2"})
    df = df.drop(columns=["target"])
    for col in df.columns:
        if col != "cultivar":
            df[col] = df[col].round(3)
    out = DATASETS_DIR / "wine_chemistry.csv"
    df.to_csv(out, index=False)
    return out


def build_diabetes_progression() -> Path:
    bunch = load_diabetes(as_frame=True, scaled=False)
    df = bunch.frame.copy().rename(columns={"target": "progression"})
    df["sex"] = df["sex"].map({1.0: 0, 2.0: 1}).astype(int)
    for col in ("age", "bmi", "bp", "s1", "s2", "s3", "s4", "s5", "s6"):
        df[col] = df[col].round(3)
    df["progression"] = df["progression"].round(1)
    out = DATASETS_DIR / "diabetes_progression.csv"
    df.to_csv(out, index=False)
    return out


def build_auto_mpg() -> Path:
    out = DATASETS_DIR / "auto_mpg_clean.csv"
    with urllib.request.urlopen(SEABORN_MPG_URL, timeout=15) as resp:
        raw_df = pd.read_csv(resp)
    df = raw_df.rename(columns={"name": "model_name"}).copy()
    cols = [
        "mpg",
        "cylinders",
        "displacement",
        "horsepower",
        "weight",
        "acceleration",
        "model_year",
        "origin",
        "model_name",
    ]
    df[cols].to_csv(out, index=False)
    return out


def build_retail_events() -> Path:
    rng = np.random.default_rng(2026)
    n_customers = 40
    customers = [f"CUST-{i:03d}" for i in range(1, n_customers + 1)]
    regions = ["North", "South", "East", "West"]
    categories = ["Compute", "Storage", "Network", "Support"]

    # Assign persistent customer traits (strong group signal for GroupKFold vs KFold)
    cust_region = {c: regions[i % len(regions)] for i, c in enumerate(customers)}
    cust_base_spend = {c: float(rng.uniform(45.0, 420.0)) for c in customers}
    cust_return_propensity = {c: float(rng.uniform(-1.8, 1.4)) for c in customers}

    start_ts = pd.Timestamp("2025-01-01 08:00:00")
    rows: list[dict] = []
    n_unique = 410
    day_offsets = np.sort(rng.uniform(0, 178, size=n_unique))

    cat_mult = {"Compute": 1.45, "Storage": 0.95, "Network": 1.15, "Support": 0.75}
    for idx, day_off in enumerate(day_offsets, start=1):
        cust = customers[int(rng.integers(0, n_customers))]
        region = cust_region[cust]
        category = categories[int(rng.integers(0, len(categories)))]
        units = int(rng.integers(1, 9))
        # Subtle upward seasonal price drift over 6 months + customer baseline
        drift = 1.0 + 0.0022 * float(day_off)
        amount = cust_base_spend[cust] * cat_mult[category] * (0.65 + 0.14 * units) * drift
        amount = max(12.0, round(float(amount + rng.normal(0, 18.0)), 2))
        discount_pct = float(rng.choice([0.0, 5.0, 10.0, 15.0, 20.0], p=[0.45, 0.2, 0.18, 0.12, 0.05]))

        # Return probability strongly driven by customer group + discount + time trend
        logit = (
            -1.45
            + cust_return_propensity[cust]
            + 0.06 * discount_pct
            + 0.005 * float(day_off)
            + (0.35 if units >= 6 else -0.15)
        )
        prob = 1.0 / (1.0 + np.exp(-logit))
        returned = int(rng.random() < prob)

        ts = start_ts + pd.Timedelta(days=float(day_off))
        ts = ts.floor("min")

        # Realistic dirty formatting for currency strings & whitespace
        if idx % 7 == 0:
            raw_amt = f" ${amount:,.2f} "
        elif idx % 11 == 0:
            raw_amt = f"USD {amount:.2f}"
        elif idx % 29 == 0:
            raw_amt = ""
        else:
            raw_amt = f"${amount:,.2f}"

        rows.append(
            {
                "order_id": f"ORD-{idx:04d}",
                "customer_id": cust,
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "region": region if idx % 23 != 0 else f" {region.lower()} ",
                "category": category,
                "units": units,
                "raw_amount": raw_amt,
                "discount_pct": discount_pct if idx % 31 != 0 else np.nan,
                "returned": returned,
            }
        )

    df = pd.DataFrame(rows)
    # Append 10 intentional duplicate order rows to teach deduplication auditing
    dupes = df.iloc[[5, 19, 42, 88, 121, 167, 204, 255, 310, 389]].copy()
    df = pd.concat([df, dupes], ignore_index=True)

    out = DATASETS_DIR / "retail_events.csv"
    df.to_csv(out, index=False)
    return out


def main() -> None:
    DATASETS_DIR.mkdir(parents=True, exist_ok=True)
    builders = [
        build_california_housing,
        build_wine_chemistry,
        build_diabetes_progression,
        build_auto_mpg,
        build_retail_events,
    ]
    for fn in builders:
        path = fn()
        size_kb = path.stat().st_size / 1024
        n_rows = len(pd.read_csv(path))
        print(f"Built {path.name}: {n_rows} rows, {size_kb:.1f} KB")

    total_kb = sum(p.stat().st_size for p in DATASETS_DIR.glob("*.csv")) / 1024
    print(f"Total across all CSV datasets: {total_kb:.1f} KB")


if __name__ == "__main__":
    main()
