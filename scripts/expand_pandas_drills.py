"""Append 50 auto-tested Pandas drills (pd-041..pd-090) to curriculum/drills/pandas_drills.json.

Inspired by MIT-licensed ajcr/100-pandas-puzzles, BSD-3 guipsamora/pandas_exercises,
and modern Pandas Copy-on-Write / method chaining / MultiIndex / merge_asof idioms.
"""

from __future__ import annotations

import json
from pathlib import Path

PANDAS_JSON = Path(__file__).resolve().parents[1] / "curriculum" / "drills" / "pandas_drills.json"

PUZZLES = "100 Pandas Puzzles (MIT)"
EXERCISES = "Pandas Exercises (BSD-3)"
DOCS = "Pandas Official Guide (BSD-3)"


def _pd_drill(
    num: int,
    title: str,
    prompt_md: str,
    difficulty: int,
    topic: str,
    source: str,
    hint: str,
    starter_code: str,
    solution_code: str,
    test_code: str,
) -> dict:
    return {
        "id": f"pd-{num:03d}",
        "number": num,
        "title": title,
        "prompt_md": prompt_md,
        "difficulty": difficulty,
        "category": "pandas",
        "topic": topic,
        "source": source,
        "hint": hint,
        "starter_code": starter_code.strip() + "\n",
        "solution_code": solution_code.strip() + "\n",
        "test_code": test_code.strip() + "\n",
    }


EXTRA_PANDAS_DRILLS: list[dict] = [
    # --- Method Chaining & Copy-on-Write (41..45) ---
    _pd_drill(
        41,
        "Chain derived columns safely with .assign() lambdas",
        "Implement `add_margin_cols(df)` given `['revenue', 'cost']` using `.assign(...)` to add `profit = revenue - cost` and `margin = profit / revenue` without mutating `df`.",
        1,
        "Method Chaining & Copy-on-Write",
        DOCS,
        "Use `df.assign(profit=lambda d: d['revenue'] - d['cost'], margin=lambda d: d['profit'] / d['revenue'])`.",
        """
import pandas as pd

def add_margin_cols(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def add_margin_cols(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(
        profit=lambda d: d["revenue"] - d["cost"],
        margin=lambda d: d["profit"] / d["revenue"],
    )
""",
        """
import numpy as np, pandas as pd
orig = pd.DataFrame({"revenue": [100.0, 200.0], "cost": [60.0, 150.0]})
out = add_margin_cols(orig)
assert list(orig.columns) == ["revenue", "cost"]
assert np.allclose(out["profit"], [40.0, 50.0]) and np.allclose(out["margin"], [0.4, 0.25])
""",
    ),
    _pd_drill(
        42,
        "Composable DataFrame stage via .pipe()",
        "Implement `clean_and_rank(df, top_n=2)` using `.dropna(subset=['score']).pipe(normalize_col, col='score').nlargest(top_n, 'score_norm')` where `normalize_col(d, col)` adds `f'{col}_norm'` scaled by max.",
        1,
        "Method Chaining & Copy-on-Write",
        DOCS,
        "Define `normalize_col(d, col)` returning `d.assign(**{f'{col}_norm': d[col] / d[col].max()})` and chain `.pipe(...)`.",
        """
import pandas as pd

def normalize_col(df: pd.DataFrame, col: str) -> pd.DataFrame:
    # write your code here
    pass

def clean_and_rank(df: pd.DataFrame, top_n: int = 2) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def normalize_col(df: pd.DataFrame, col: str) -> pd.DataFrame:
    return df.assign(**{f"{col}_norm": df[col] / df[col].max()})

def clean_and_rank(df: pd.DataFrame, top_n: int = 2) -> pd.DataFrame:
    return (
        df.dropna(subset=["score"])
        .pipe(normalize_col, col="score")
        .nlargest(top_n, "score_norm")
        .reset_index(drop=True)
    )
""",
        """
import numpy as np, pandas as pd
df = pd.DataFrame({"id": ["a", "b", "c", "d"], "score": [10.0, None, 50.0, 25.0]})
out = clean_and_rank(df, top_n=2)
assert list(out["id"]) == ["c", "d"] and np.allclose(out["score_norm"], [1.0, 0.5])
""",
    ),
    _pd_drill(
        43,
        "Copy-on-Write safe conditional update via .loc (no chained indexing)",
        "Implement `cap_high_discounts(df, limit=25.0)` returning a new DataFrame where any `discount > limit` is set to `limit` via `.loc` without modifying the caller's `df`.",
        1,
        "Method Chaining & Copy-on-Write",
        DOCS,
        "Copy first (`out = df.copy()`), then run `out.loc[out['discount'] > limit, 'discount'] = limit`.",
        """
import pandas as pd

def cap_high_discounts(df: pd.DataFrame, limit: float = 25.0) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def cap_high_discounts(df: pd.DataFrame, limit: float = 25.0) -> pd.DataFrame:
    out = df.copy()
    out.loc[out["discount"] > limit, "discount"] = limit
    return out
""",
        """
import pandas as pd
orig = pd.DataFrame({"discount": [5.0, 40.0, 25.0, 60.0]})
out = cap_high_discounts(orig, limit=25.0)
assert list(orig["discount"]) == [5.0, 40.0, 25.0, 60.0]
assert list(out["discount"]) == [5.0, 25.0, 25.0, 25.0]
""",
    ),
    _pd_drill(
        44,
        "Readable filtering with DataFrame.query() and @variable binding",
        "Implement `filter_by_budget(df, min_rating, max_price)` using `df.query('rating >= @min_rating and price <= @max_price')` returning reset-index matches.",
        1,
        "Method Chaining & Copy-on-Write",
        DOCS,
        "Use `@min_rating` and `@max_price` inside `df.query(...)`.",
        """
import pandas as pd

def filter_by_budget(df: pd.DataFrame, min_rating: float, max_price: float) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def filter_by_budget(df: pd.DataFrame, min_rating: float, max_price: float) -> pd.DataFrame:
    return df.query("rating >= @min_rating and price <= @max_price").reset_index(drop=True)
""",
        """
import pandas as pd
df = pd.DataFrame({"item": ["A", "B", "C"], "rating": [4.5, 3.8, 4.9], "price": [30, 20, 90]})
out = filter_by_budget(df, 4.0, 50.0)
assert list(out["item"]) == ["A"]
""",
    ),
    _pd_drill(
        45,
        "Replace values conditionally with Series.where() and .mask()",
        "Implement `zero_out_negatives(s: pd.Series) -> pd.Series` replacing negative entries with `0.0` using `s.where(s >= 0, 0.0)`.",
        1,
        "Method Chaining & Copy-on-Write",
        DOCS,
        "`s.where(cond, other)` keeps entries where `cond` is True and replaces False entries with `other`.",
        """
import pandas as pd

def zero_out_negatives(s: pd.Series) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def zero_out_negatives(s: pd.Series) -> pd.Series:
    return s.where(s >= 0, 0.0)
""",
        """
import pandas as pd
out = zero_out_negatives(pd.Series([-3.0, 0.0, 4.5, -0.5]))
assert list(out) == [0.0, 0.0, 4.5, 0.0]
""",
    ),
    # --- MultiIndex & Hierarchical (46..50) ---
    _pd_drill(
        46,
        "Build a sorted MultiIndex and sum by outer level",
        "Implement `outer_level_totals(df)` given `['region', 'city', 'sales']`: set sorted MultiIndex `['region', 'city']` and return the Series of total `sales` grouped by level `'region'`.",
        1,
        "MultiIndex & Hierarchical",
        PUZZLES,
        "Use `df.set_index(['region', 'city']).sort_index().groupby(level='region')['sales'].sum()`.",
        """
import pandas as pd

def outer_level_totals(df: pd.DataFrame) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def outer_level_totals(df: pd.DataFrame) -> pd.Series:
    mi = df.set_index(["region", "city"]).sort_index()
    return mi.groupby(level="region")["sales"].sum()
""",
        """
import pandas as pd
df = pd.DataFrame({"region": ["East", "East", "West"], "city": ["NY", "BOS", "SF"], "sales": [10, 20, 45]})
res = outer_level_totals(df)
assert res["East"] == 30 and res["West"] == 45
""",
    ),
    _pd_drill(
        47,
        "Extract inner-level slice via MultiIndex .xs()",
        "Implement `slice_quarter(mi_df, quarter)` returning the cross-section where level `'quarter' == quarter`.",
        2,
        "MultiIndex & Hierarchical",
        PUZZLES,
        "Call `mi_df.xs(quarter, level='quarter')`.",
        """
import pandas as pd

def slice_quarter(mi_df: pd.DataFrame, quarter: str) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def slice_quarter(mi_df: pd.DataFrame, quarter: str) -> pd.DataFrame:
    return mi_df.xs(quarter, level="quarter")
""",
        """
import pandas as pd
idx = pd.MultiIndex.from_product([["A", "B"], ["Q1", "Q2"]], names=["team", "quarter"])
mi = pd.DataFrame({"rev": [10, 20, 30, 40]}, index=idx)
q2 = slice_quarter(mi, "Q2")
assert list(q2.index) == ["A", "B"] and list(q2["rev"]) == [20, 40]
""",
    ),
    _pd_drill(
        48,
        "Swap MultiIndex levels and re-sort lexicographically",
        "Implement `swap_and_sort(mi_df)` swapping levels `0` and `1` and calling `.sort_index()`.",
        1,
        "MultiIndex & Hierarchical",
        PUZZLES,
        "Call `mi_df.swaplevel(0, 1).sort_index()`.",
        """
import pandas as pd

def swap_and_sort(mi_df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def swap_and_sort(mi_df: pd.DataFrame) -> pd.DataFrame:
    return mi_df.swaplevel(0, 1).sort_index()
""",
        """
import pandas as pd
idx = pd.MultiIndex.from_tuples([("B", 2), ("A", 1), ("B", 1)], names=["k", "n"])
mi = pd.DataFrame({"v": [1, 2, 3]}, index=idx)
out = swap_and_sort(mi)
assert list(out.index.names) == ["n", "k"] and list(out.index) == [(1, "A"), (1, "B"), (2, "B")]
""",
    ),
    _pd_drill(
        49,
        "Unstack a MultiIndex Series into a dense wide table",
        "Implement `unstack_counts(df)` grouping `['dept', 'status']` sizes and unstacking `'status'` with `fill_value=0`.",
        2,
        "MultiIndex & Hierarchical",
        PUZZLES,
        "Run `df.groupby(['dept', 'status']).size().unstack(level='status', fill_value=0)`.",
        """
import pandas as pd

def unstack_counts(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def unstack_counts(df: pd.DataFrame) -> pd.DataFrame:
    return df.groupby(["dept", "status"]).size().unstack(level="status", fill_value=0)
""",
        """
import pandas as pd
df = pd.DataFrame({"dept": ["Eng", "Eng", "Sales"], "status": ["ok", "fail", "ok"]})
tbl = unstack_counts(df)
assert tbl.loc["Eng", "ok"] == 1 and tbl.loc["Sales", "fail"] == 0
""",
    ),
    _pd_drill(
        50,
        "Range-slice a sorted MultiIndex using pd.IndexSlice",
        "Implement `slice_region_slice(mi_df, start_reg, end_reg, cat)` using `idx = pd.IndexSlice` to return `mi_df.sort_index().loc[idx[start_reg:end_reg, cat], :]`.",
        3,
        "MultiIndex & Hierarchical",
        DOCS,
        "Use `idx = pd.IndexSlice; return mi_df.sort_index().loc[idx[start_reg:end_reg, cat], :]`.",
        """
import pandas as pd

def slice_region_slice(mi_df: pd.DataFrame, start_reg: str, end_reg: str, cat: str) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def slice_region_slice(mi_df: pd.DataFrame, start_reg: str, end_reg: str, cat: str) -> pd.DataFrame:
    idx = pd.IndexSlice
    return mi_df.sort_index().loc[idx[start_reg:end_reg, cat], :]
""",
        """
import pandas as pd
mi_idx = pd.MultiIndex.from_product([["East", "North", "South", "West"], ["A", "B"]], names=["reg", "cat"])
mi = pd.DataFrame({"v": range(8)}, index=mi_idx)
sub = slice_region_slice(mi, "East", "North", "B")
assert list(sub.index) == [("East", "B"), ("North", "B")]
""",
    ),
    # --- Time Series & merge_asof (51..58) ---
    _pd_drill(
        51,
        "Backward point-in-time join with pd.merge_asof",
        "Implement `asof_backward_join(events, rates)` sorting both by `'ts'` and attaching the latest prior `rate` (`direction='backward'`).",
        2,
        "Time Series & merge_asof",
        DOCS,
        "Sort both DataFrames by `'ts'` and call `pd.merge_asof(ev, rt, on='ts', direction='backward')`.",
        """
import pandas as pd

def asof_backward_join(events: pd.DataFrame, rates: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def asof_backward_join(events: pd.DataFrame, rates: pd.DataFrame) -> pd.DataFrame:
    e = events.sort_values("ts")
    r = rates.sort_values("ts")
    return pd.merge_asof(e, r, on="ts", direction="backward")
""",
        """
import pandas as pd
ev = pd.DataFrame({"ts": pd.to_datetime(["2025-01-01 10:05", "2025-01-01 10:15"]), "amt": [10, 20]})
rt = pd.DataFrame({"ts": pd.to_datetime(["2025-01-01 10:00", "2025-01-01 10:10"]), "rate": [1.1, 1.2]})
out = asof_backward_join(ev, rt)
assert list(out["rate"]) == [1.1, 1.2]
""",
    ),
    _pd_drill(
        52,
        "Grouped merge_asof with staleness tolerance",
        "Implement `asof_by_sensor(readings, calib, tol='5min')` matching by `'sensor'` with `direction='backward'` and `tolerance=pd.Timedelta(tol)`.",
        3,
        "Time Series & merge_asof",
        DOCS,
        "Pass `on='ts', by='sensor', direction='backward', tolerance=pd.Timedelta(tol)` to `pd.merge_asof`.",
        """
import pandas as pd

def asof_by_sensor(readings: pd.DataFrame, calib: pd.DataFrame, tol: str = "5min") -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def asof_by_sensor(readings: pd.DataFrame, calib: pd.DataFrame, tol: str = "5min") -> pd.DataFrame:
    return pd.merge_asof(
        readings.sort_values("ts"),
        calib.sort_values("ts"),
        on="ts",
        by="sensor",
        direction="backward",
        tolerance=pd.Timedelta(tol),
    )
""",
        """
import pandas as pd
rd = pd.DataFrame({"ts": pd.to_datetime(["2025-01-01 10:03", "2025-01-01 10:30"]), "sensor": ["S1", "S1"], "v": [5, 6]})
cb = pd.DataFrame({"ts": pd.to_datetime(["2025-01-01 10:00"]), "sensor": ["S1"], "offset": [0.5]})
out = asof_by_sensor(rd, cb, tol="5min")
assert out.loc[0, "offset"] == 0.5 and pd.isna(out.loc[1, "offset"])
""",
    ),
    _pd_drill(
        53,
        "Exponentially weighted moving mean (ewm)",
        "Implement `ewm_smooth(s: pd.Series, span: int = 4) -> pd.Series` returning `s.ewm(span=span, adjust=False).mean()`.",
        1,
        "Time Series & merge_asof",
        DOCS,
        "Call `s.ewm(span=span, adjust=False).mean()`.",
        """
import pandas as pd

def ewm_smooth(s: pd.Series, span: int = 4) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def ewm_smooth(s: pd.Series, span: int = 4) -> pd.Series:
    return s.ewm(span=span, adjust=False).mean()
""",
        """
import numpy as np, pandas as pd
out = ewm_smooth(pd.Series([10.0, 20.0, 20.0]), span=3)
# alpha = 2/(3+1) = 0.5 -> [10, 15, 17.5]
assert np.allclose(out, [10.0, 15.0, 17.5])
""",
    ),
    _pd_drill(
        54,
        "Expanding cumulative maximum & drawdown series",
        "Implement `max_drawdown(prices: pd.Series) -> float` computing `peak = prices.expanding().max()` and returning the most negative fractional drop `float(((prices - peak) / peak).min())`.",
        2,
        "Time Series & merge_asof",
        PUZZLES,
        "Compute `peak = prices.cummax()` (or `expanding().max()`), `dd = (prices - peak) / peak`, and return `float(dd.min())`.",
        """
import pandas as pd

def max_drawdown(prices: pd.Series) -> float:
    # write your code here
    pass
""",
        """
import pandas as pd

def max_drawdown(prices: pd.Series) -> float:
    peak = prices.expanding().max()
    dd = (prices - peak) / peak
    return float(dd.min())
""",
        """
import numpy as np, pandas as pd
assert np.isclose(max_drawdown(pd.Series([100.0, 120.0, 90.0, 110.0])), -0.25)
""",
    ),
    _pd_drill(
        55,
        "Filter business days and compute weekly sum via resample('W')",
        "Implement `weekly_sum_bdays(s: pd.Series) -> pd.Series` filtering a `DatetimeIndex` Series to Monday–Friday (`s.index.dayofweek < 5`) and resampling to weekly sums (`resample('W').sum()`).",
        2,
        "Time Series & merge_asof",
        PUZZLES,
        "Filter `s[s.index.dayofweek < 5]` then call `.resample('W').sum()`.",
        """
import pandas as pd

def weekly_sum_bdays(s: pd.Series) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def weekly_sum_bdays(s: pd.Series) -> pd.Series:
    return s[s.index.dayofweek < 5].resample("W").sum()
""",
        """
import pandas as pd
idx = pd.date_range("2025-01-06", periods=7, freq="D")  # Mon..Sun
s = pd.Series([1, 1, 1, 1, 1, 100, 100], index=idx)
w = weekly_sum_bdays(s)
assert len(w) == 1 and w.iloc[0] == 5
""",
    ),
    _pd_drill(
        56,
        "Count Wednesdays in a DatetimeIndex Series (100 Pandas Puzzles #33)",
        "Implement `sum_on_wednesdays(s: pd.Series) -> float` returning the sum of values occurring on Wednesdays (`dayofweek == 2`).",
        1,
        "Time Series & merge_asof",
        PUZZLES,
        "In Pandas, Monday is 0 and Wednesday is 2 (`s[s.index.dayofweek == 2].sum()`).",
        """
import pandas as pd

def sum_on_wednesdays(s: pd.Series) -> float:
    # write your code here
    pass
""",
        """
import pandas as pd

def sum_on_wednesdays(s: pd.Series) -> float:
    return float(s[s.index.dayofweek == 2].sum())
""",
        """
import pandas as pd
idx = pd.date_range("2025-01-06", periods=14, freq="D")
s = pd.Series(range(1, 15), index=idx)
# Wed Jan 8 (val=3) and Wed Jan 15 (val=10)
assert sum_on_wednesdays(s) == 13.0
""",
    ),
    _pd_drill(
        57,
        "Find the date of the maximum value inside each calendar month",
        "Implement `monthly_peak_dates(s: pd.Series) -> pd.Series` grouping by month-end (`resample('ME')`) and returning the timestamp of the peak value in each month (`idxmax()`).",
        2,
        "Time Series & merge_asof",
        PUZZLES,
        "Use `s.resample('ME').apply(lambda x: x.idxmax())` (note `'ME'` works cleanly in Pandas 2.2+ and 3.x!).",
        """
import pandas as pd

def monthly_peak_dates(s: pd.Series) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def monthly_peak_dates(s: pd.Series) -> pd.Series:
    return s.resample("ME").apply(lambda x: x.idxmax())
""",
        """
import pandas as pd
idx = pd.to_datetime(["2025-01-02", "2025-01-15", "2025-02-05", "2025-02-20"])
s = pd.Series([10, 50, 80, 20], index=idx)
peaks = monthly_peak_dates(s)
assert list(peaks) == [pd.Timestamp("2025-01-15"), pd.Timestamp("2025-02-05")]
""",
    ),
    _pd_drill(
        58,
        "Time-aware rolling 3-day window on irregular timestamps",
        "Implement `rolling_3d_mean(s: pd.Series) -> pd.Series` using `s.sort_index().rolling('3D').mean()` on an unevenly spaced `DatetimeIndex`.",
        2,
        "Time Series & merge_asof",
        DOCS,
        "Pass offset string `'3D'` to `.rolling('3D').mean()` after ensuring monotonic index.",
        """
import pandas as pd

def rolling_3d_mean(s: pd.Series) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def rolling_3d_mean(s: pd.Series) -> pd.Series:
    return s.sort_index().rolling("3D").mean()
""",
        """
import numpy as np, pandas as pd
idx = pd.to_datetime(["2025-01-01", "2025-01-02", "2025-01-10"])
out = rolling_3d_mean(pd.Series([10.0, 20.0, 40.0], index=idx))
assert np.allclose(out, [10.0, 15.0, 40.0])
""",
    ),
    # --- GroupBy & Window Transforms (59..68) ---
    _pd_drill(
        59,
        "Group-wise z-score normalization via groupby().transform()",
        "Implement `group_zscore(df)` given `['group', 'val']` adding `'z'` standardized within each group (`(x - mean) / std(ddof=0)`).",
        2,
        "GroupBy & Window Transforms",
        DOCS,
        "Use `g = df.groupby('group')['val']`, `(df['val'] - g.transform('mean')) / g.transform(lambda s: s.std(ddof=0))`.",
        """
import pandas as pd

def group_zscore(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def group_zscore(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("group")["val"]
    z = (df["val"] - g.transform("mean")) / g.transform(lambda s: s.std(ddof=0))
    return df.assign(z=z)
""",
        """
import numpy as np, pandas as pd
df = pd.DataFrame({"group": ["A", "A", "B", "B"], "val": [10.0, 20.0, 100.0, 200.0]})
out = group_zscore(df)
assert np.allclose(out["z"], [-1.0, 1.0, -1.0, 1.0])
""",
    ),
    _pd_drill(
        60,
        "Keep only groups exceeding a minimum row count with groupby().filter()",
        "Implement `keep_large_groups(df, min_rows=2)` using `df.groupby('grp').filter(lambda g: len(g) >= min_rows)`.",
        1,
        "GroupBy & Window Transforms",
        EXERCISES,
        "Call `df.groupby('grp').filter(lambda g: len(g) >= min_rows).reset_index(drop=True)`.",
        """
import pandas as pd

def keep_large_groups(df: pd.DataFrame, min_rows: int = 2) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def keep_large_groups(df: pd.DataFrame, min_rows: int = 2) -> pd.DataFrame:
    return df.groupby("grp").filter(lambda g: len(g) >= min_rows).reset_index(drop=True)
""",
        """
import pandas as pd
df = pd.DataFrame({"grp": ["A", "A", "B", "C", "C"], "v": [1, 2, 3, 4, 5]})
out = keep_large_groups(df, min_rows=2)
assert set(out["grp"]) == {"A", "C"} and len(out) == 4
""",
    ),
    _pd_drill(
        61,
        "Sum of the 3 largest values per group (100 Pandas Puzzles #25)",
        "Implement `sum_top3_per_group(df)` given `['grp', 'vals']` returning a Series mapping each `grp` to the sum of its 3 largest `vals`.",
        2,
        "GroupBy & Window Transforms",
        PUZZLES,
        "Use `df.groupby('grp')['vals'].apply(lambda s: s.nlargest(3).sum())`.",
        """
import pandas as pd

def sum_top3_per_group(df: pd.DataFrame) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def sum_top3_per_group(df: pd.DataFrame) -> pd.Series:
    return df.groupby("grp")["vals"].apply(lambda s: s.nlargest(3).sum())
""",
        """
import pandas as pd
df = pd.DataFrame({"grp": ["a", "a", "a", "a", "b", "b"], "vals": [1, 10, 5, 20, 4, 7]})
out = sum_top3_per_group(df)
assert out["a"] == 35 and out["b"] == 11
""",
    ),
    _pd_drill(
        62,
        "Rank items within each group descending (dense rank)",
        "Implement `rank_within_group(df)` given `['dept', 'salary']` adding `'rank'` using `groupby('dept')['salary'].rank(ascending=False, method='dense').astype(int)`.",
        2,
        "GroupBy & Window Transforms",
        EXERCISES,
        "Use `groupby('dept')['salary'].rank(ascending=False, method='dense').astype(int)`.",
        """
import pandas as pd

def rank_within_group(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def rank_within_group(df: pd.DataFrame) -> pd.DataFrame:
    ranks = df.groupby("dept")["salary"].rank(ascending=False, method="dense").astype(int)
    return df.assign(rank=ranks)
""",
        """
import pandas as pd
df = pd.DataFrame({"dept": ["E", "E", "E", "S"], "salary": [100, 120, 120, 80]})
out = rank_within_group(df)
assert list(out["rank"]) == [2, 1, 1, 1]
""",
    ),
    _pd_drill(
        63,
        "Extract the single highest-scoring row per group with idxmax()",
        "Implement `best_row_per_group(df)` returning the full row with maximum `'score'` for each `'team'`, sorted by `'team'`.",
        2,
        "GroupBy & Window Transforms",
        EXERCISES,
        "Find indices via `idx = df.groupby('team')['score'].idxmax()`, then slice `df.loc[idx].sort_values('team')`.",
        """
import pandas as pd

def best_row_per_group(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def best_row_per_group(df: pd.DataFrame) -> pd.DataFrame:
    idx = df.groupby("team")["score"].idxmax()
    return df.loc[idx].sort_values("team").reset_index(drop=True)
""",
        """
import pandas as pd
df = pd.DataFrame({"team": ["B", "A", "A", "B"], "player": ["p1", "p2", "p3", "p4"], "score": [5, 9, 3, 12]})
out = best_row_per_group(df)
assert list(out["team"]) == ["A", "B"] and list(out["player"]) == ["p2", "p4"]
""",
    ),
    _pd_drill(
        64,
        "Replace non-positive values with their group's positive mean (100 Pandas Puzzles #27)",
        "Implement `fill_nonpos_with_group_mean(df)` given `['grps', 'vals']`: replace `vals <= 0` with the mean of strictly positive `vals` in the same group.",
        3,
        "GroupBy & Window Transforms",
        PUZZLES,
        "Mask non-positives to `NaN` via `pos = df['vals'].where(df['vals'] > 0)`, then fill with `pos.groupby(df['grps']).transform('mean')`.",
        """
import pandas as pd

def fill_nonpos_with_group_mean(df: pd.DataFrame) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def fill_nonpos_with_group_mean(df: pd.DataFrame) -> pd.Series:
    pos = df["vals"].where(df["vals"] > 0)
    return pos.fillna(pos.groupby(df["grps"]).transform("mean"))
""",
        """
import numpy as np, pandas as pd
df = pd.DataFrame({"grps": ["A", "A", "A", "B", "B"], "vals": [10.0, -5.0, 20.0, 0.0, 8.0]})
out = fill_nonpos_with_group_mean(df)
assert np.allclose(out, [10.0, 15.0, 20.0, 8.0, 8.0])
""",
    ),
    _pd_drill(
        65,
        "Compute weighted average per group cleanly",
        "Implement `weighted_avg_by_group(df)` given `['grp', 'val', 'wt']` returning a Series of `sum(val * wt) / sum(wt)` per `grp`.",
        2,
        "GroupBy & Window Transforms",
        EXERCISES,
        "Add helper column `wv = df['val'] * df['wt']`, sum `['wv', 'wt']` per group, and divide `g['wv'] / g['wt']` (faster than `.apply`!).",
        """
import pandas as pd

def weighted_avg_by_group(df: pd.DataFrame) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def weighted_avg_by_group(df: pd.DataFrame) -> pd.Series:
    sums = df.assign(_wv=df["val"] * df["wt"]).groupby("grp")[["_wv", "wt"]].sum()
    return sums["_wv"] / sums["wt"]
""",
        """
import numpy as np, pandas as pd
df = pd.DataFrame({"grp": ["A", "A", "B"], "val": [10.0, 20.0, 5.0], "wt": [1.0, 3.0, 2.0]})
out = weighted_avg_by_group(df)
assert np.isclose(out["A"], 17.5) and np.isclose(out["B"], 5.0)
""",
    ),
    _pd_drill(
        66,
        "Within-group cumulative count & sequence number via cumcount()",
        "Implement `add_event_seq(df)` given `['user', 'ts']` sorting by `['user', 'ts']` and adding 1-based `'event_num'` per user via `groupby('user').cumcount() + 1`.",
        1,
        "GroupBy & Window Transforms",
        DOCS,
        "Sort by `['user', 'ts']` and compute `out.groupby('user').cumcount() + 1`.",
        """
import pandas as pd

def add_event_seq(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def add_event_seq(df: pd.DataFrame) -> pd.DataFrame:
    out = df.sort_values(["user", "ts"]).reset_index(drop=True)
    return out.assign(event_num=out.groupby("user").cumcount() + 1)
""",
        """
import pandas as pd
df = pd.DataFrame({"user": ["u2", "u1", "u1", "u2"], "ts": [2, 5, 1, 1]})
out = add_event_seq(df)
assert list(out["event_num"]) == [1, 2, 1, 2]
""",
    ),
    _pd_drill(
        67,
        "Named aggregations with custom quantile lambda",
        "Implement `latency_stats_by_service(df)` returning per-`'service'` `p50` (median), `p95` (0.95 quantile), and `count` using `groupby('service').agg(...)`.",
        2,
        "GroupBy & Window Transforms",
        DOCS,
        "Use `groupby('service').agg(p50=('ms', 'median'), p95=('ms', lambda s: s.quantile(0.95)), count=('ms', 'count'))`.",
        """
import pandas as pd

def latency_stats_by_service(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def latency_stats_by_service(df: pd.DataFrame) -> pd.DataFrame:
    return df.groupby("service").agg(
        p50=("ms", "median"),
        p95=("ms", lambda s: s.quantile(0.95)),
        count=("ms", "count"),
    )
""",
        """
import numpy as np, pandas as pd
df = pd.DataFrame({"service": ["api"] * 5, "ms": [10, 20, 30, 40, 100]})
out = latency_stats_by_service(df)
assert out.loc["api", "p50"] == 30.0 and out.loc["api", "count"] == 5 and np.isclose(out.loc["api", "p95"], 88.0)
""",
    ),
    _pd_drill(
        68,
        "Include missing keys in groupby using dropna=False",
        "Implement `count_including_missing(df, col)` returning a Series of counts per distinct value in `col` including `NaN` (`groupby(col, dropna=False).size()`).",
        1,
        "GroupBy & Window Transforms",
        DOCS,
        "Pass `dropna=False` to `df.groupby(col, dropna=False).size()`.",
        """
import pandas as pd

def count_including_missing(df: pd.DataFrame, col: str) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def count_including_missing(df: pd.DataFrame, col: str) -> pd.Series:
    return df.groupby(col, dropna=False).size()
""",
        """
import pandas as pd
df = pd.DataFrame({"tier": ["A", None, "A", None, "B"]})
counts = count_including_missing(df, "tier")
assert counts["A"] == 2 and counts["B"] == 1 and counts[counts.index.isna()].iloc[0] == 2
""",
    ),
    # --- Strings, Regex & Cleaning (69..78) ---
    _pd_drill(
        69,
        "Extract named regex groups into columns with .str.extract()",
        "Implement `parse_sku_codes(s: pd.Series) -> pd.DataFrame` extracting `(?P<prefix>[A-Z]+)-(?P<num>\\d+)` into two columns and casting `num` to `Int64`.",
        2,
        "Strings, Regex & Cleaning",
        DOCS,
        "Call `out = s.str.extract(r'(?P<prefix>[A-Z]+)-(?P<num>\\d+)')` and cast `out['num'] = out['num'].astype('Int64')`.",
        """
import pandas as pd

def parse_sku_codes(s: pd.Series) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def parse_sku_codes(s: pd.Series) -> pd.DataFrame:
    out = s.str.extract(r"(?P<prefix>[A-Z]+)-(?P<num>\\d+)")
    out["num"] = out["num"].astype("Int64")
    return out
""",
        """
import pandas as pd
out = parse_sku_codes(pd.Series(["GPU-4090", "CPU-12", "BAD"]))
assert list(out.columns) == ["prefix", "num"]
assert out.loc[0, "prefix"] == "GPU" and out.loc[0, "num"] == 4090 and pd.isna(out.loc[2, "num"])
""",
    ),
    _pd_drill(
        70,
        "Split delimited strings and explode into tidy long rows",
        "Implement `explode_tags(df)` given `['id', 'tags']` where `'tags'` is comma-separated (e.g., `'ml, python'`), returning one trimmed tag per row.",
        2,
        "Strings, Regex & Cleaning",
        DOCS,
        "Split `df['tags'].str.split(',')`, call `.explode('tags')`, and strip whitespace with `.str.strip()`.",
        """
import pandas as pd

def explode_tags(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def explode_tags(df: pd.DataFrame) -> pd.DataFrame:
    out = df.assign(tags=df["tags"].str.split(",")).explode("tags").reset_index(drop=True)
    return out.assign(tags=out["tags"].str.strip())
""",
        """
import pandas as pd
df = pd.DataFrame({"id": [1, 2], "tags": ["ml, numpy", "pandas"]})
out = explode_tags(df)
assert list(out["id"]) == [1, 1, 2] and list(out["tags"]) == ["ml", "numpy", "pandas"]
""",
    ),
    _pd_drill(
        71,
        "Clean & expand airline route column (100 Pandas Puzzles #38–42)",
        "Implement `split_from_to(df)` given `'From_To'` like `'LoNDon_paris'` splitting on `'_'` into Title-cased `'From'` and `'To'` columns and dropping `'From_To'`.",
        1,
        "Strings, Regex & Cleaning",
        PUZZLES,
        "Use `parts = df['From_To'].str.split('_', expand=True)` and `.str.title()` on both parts.",
        """
import pandas as pd

def split_from_to(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def split_from_to(df: pd.DataFrame) -> pd.DataFrame:
    parts = df["From_To"].str.split("_", expand=True)
    return df.drop(columns=["From_To"]).assign(
        From=parts[0].str.title(),
        To=parts[1].str.title(),
    )
""",
        """
import pandas as pd
df = pd.DataFrame({"From_To": ["LoNDon_paris", "MAdrid_miLAN"]})
out = split_from_to(df)
assert list(out["From"]) == ["London", "Madrid"] and list(out["To"]) == ["Paris", "Milan"]
""",
    ),
    _pd_drill(
        72,
        "Expand list-valued column into separate delay columns (100 Pandas Puzzles #43)",
        "Implement `expand_delay_lists(df)` given `'RecentDelays'` containing variable-length lists (e.g. `[23, 47]`, `[]`, `[24]`), expanding them into `'delay_1', 'delay_2', ...` columns (NaN where shorter).",
        2,
        "Strings, Regex & Cleaning",
        PUZZLES,
        "Convert `delays = df['RecentDelays'].apply(pd.Series)` and rename columns `[f'delay_{i+1}' for i in range(delays.shape[1])]`.",
        """
import pandas as pd

def expand_delay_lists(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def expand_delay_lists(df: pd.DataFrame) -> pd.DataFrame:
    delays = pd.DataFrame(df["RecentDelays"].tolist(), index=df.index)
    delays.columns = [f"delay_{i + 1}" for i in range(delays.shape[1])]
    return pd.concat([df.drop(columns=["RecentDelays"]), delays], axis=1)
""",
        """
import pandas as pd
df = pd.DataFrame({"flight": ["F1", "F2", "F3"], "RecentDelays": [[23, 47], [], [15]]})
out = expand_delay_lists(df)
assert list(out.columns) == ["flight", "delay_1", "delay_2"]
assert out.loc[0, "delay_2"] == 47 and pd.isna(out.loc[1, "delay_1"]) and out.loc[2, "delay_1"] == 15
""",
    ),
    _pd_drill(
        73,
        "Multi-hot encode pipe-delimited tags via .str.get_dummies()",
        "Implement `multi_hot_genres(s: pd.Series) -> pd.DataFrame` converting `'Action|Sci-Fi'` strings into 0/1 indicator columns using `s.str.get_dummies(sep='|')`.",
        1,
        "Strings, Regex & Cleaning",
        DOCS,
        "Call `s.str.get_dummies(sep='|')` directly on the string Series.",
        """
import pandas as pd

def multi_hot_genres(s: pd.Series) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def multi_hot_genres(s: pd.Series) -> pd.DataFrame:
    return s.str.get_dummies(sep="|")
""",
        """
import pandas as pd
out = multi_hot_genres(pd.Series(["Action|Drama", "Drama", "Sci-Fi|Action"]))
assert list(out.columns) == ["Action", "Drama", "Sci-Fi"]
assert list(out["Action"]) == [1, 0, 1] and list(out["Sci-Fi"]) == [0, 0, 1]
""",
    ),
    _pd_drill(
        74,
        "Forward-fill missing sequence IDs with linear interpolation (100 Pandas Puzzles #38)",
        "Implement `repair_flight_numbers(s: pd.Series) -> pd.Series` linearly interpolating gaps in evenly spaced numeric IDs and casting to `int`.",
        1,
        "Strings, Regex & Cleaning",
        PUZZLES,
        "Call `s.interpolate().astype(int)`.",
        """
import pandas as pd

def repair_flight_numbers(s: pd.Series) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def repair_flight_numbers(s: pd.Series) -> pd.Series:
    return s.interpolate().astype(int)
""",
        """
import numpy as np, pandas as pd
out = repair_flight_numbers(pd.Series([10045.0, np.nan, 10065.0, np.nan, 10085.0]))
assert list(out) == [10045, 10055, 10065, 10075, 10085]
""",
    ),
    _pd_drill(
        75,
        "Parse dirty currency strings & strip non-numeric junk",
        "Implement `parse_dollars(s: pd.Series) -> pd.Series` turning `['$1,200.50', ' USD 45 ', 'N/A']` into floats (`[1200.5, 45.0, NaN]`).",
        1,
        "Strings, Regex & Cleaning",
        EXERCISES,
        "Strip non-numeric characters with `.str.replace(r'[^0-9.-]', '', regex=True)` then call `pd.to_numeric(..., errors='coerce')`.",
        """
import pandas as pd

def parse_dollars(s: pd.Series) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def parse_dollars(s: pd.Series) -> pd.Series:
    cleaned = s.fillna("").astype(str).str.replace(r"[^0-9.-]", "", regex=True)
    return pd.to_numeric(cleaned, errors="coerce")
""",
        """
import numpy as np, pandas as pd
out = parse_dollars(pd.Series(["$1,200.50", " USD 45 ", "N/A", "-12.5 EUR"]))
assert np.isclose(out.iloc[0], 1200.5) and np.isclose(out.iloc[1], 45.0)
assert pd.isna(out.iloc[2]) and np.isclose(out.iloc[3], -12.5)
""",
    ),
    _pd_drill(
        76,
        "Filter rows matching case-insensitive regex pattern safely with na=False",
        "Implement `match_domains(df, pattern)` filtering `df['email']` with `.str.contains(pattern, case=False, na=False, regex=True)`.",
        1,
        "Strings, Regex & Cleaning",
        DOCS,
        "Always pass `na=False` to `.str.contains(...)` so `NaN` rows don't break boolean indexing!",
        """
import pandas as pd

def match_domains(df: pd.DataFrame, pattern: str) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def match_domains(df: pd.DataFrame, pattern: str) -> pd.DataFrame:
    mask = df["email"].str.contains(pattern, case=False, na=False, regex=True)
    return df.loc[mask].reset_index(drop=True)
""",
        """
import pandas as pd
df = pd.DataFrame({"email": ["a@mit.edu", None, "b@STANFORD.EDU", "c@gmail.com"]})
out = match_domains(df, r"\\.edu$")
assert len(out) == 2 and list(out["email"]) == ["a@mit.edu", "b@STANFORD.EDU"]
""",
    ),
    _pd_drill(
        77,
        "Deduplicate keeping the latest timestamp per primary key",
        "Implement `latest_record_per_id(df)` given `['id', 'updated_at', 'val']` keeping only the most recent row per `'id'`.",
        1,
        "Strings, Regex & Cleaning",
        DOCS,
        "Sort by `'updated_at'` ascending and call `.drop_duplicates(subset=['id'], keep='last')`.",
        """
import pandas as pd

def latest_record_per_id(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def latest_record_per_id(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.sort_values("updated_at")
        .drop_duplicates(subset=["id"], keep="last")
        .sort_values("id")
        .reset_index(drop=True)
    )
""",
        """
import pandas as pd
df = pd.DataFrame({"id": [2, 1, 1, 2], "updated_at": [10, 20, 5, 30], "val": ["old2", "new1", "old1", "new2"]})
out = latest_record_per_id(df)
assert list(out["id"]) == [1, 2] and list(out["val"]) == ["new1", "new2"]
""",
    ),
    _pd_drill(
        78,
        "Create an ordered CategoricalDtype for semantic sorting",
        "Implement `sort_by_priority(df)` converting `'priority'` to an ordered `CategoricalDtype(['low', 'medium', 'high', 'critical'], ordered=True)` and sorting ascending.",
        2,
        "Strings, Regex & Cleaning",
        DOCS,
        "Use `pd.CategoricalDtype(['low', 'medium', 'high', 'critical'], ordered=True)` and `.astype(cat_type).sort_values('priority')`.",
        """
import pandas as pd

def sort_by_priority(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def sort_by_priority(df: pd.DataFrame) -> pd.DataFrame:
    cat = pd.CategoricalDtype(["low", "medium", "high", "critical"], ordered=True)
    return df.assign(priority=df["priority"].astype(cat)).sort_values("priority").reset_index(drop=True)
""",
        """
import pandas as pd
df = pd.DataFrame({"ticket": [1, 2, 3, 4], "priority": ["high", "low", "critical", "medium"]})
out = sort_by_priority(df)
assert list(out["priority"]) == ["low", "medium", "high", "critical"]
""",
    ),
    # --- Reshaping, Puzzles & EDA (79..90) ---
    _pd_drill(
        79,
        "Drop consecutive duplicate rows only (100 Pandas Puzzles #22)",
        "Implement `drop_consecutive_dupes(s: pd.Series) -> pd.Series` keeping rows where `s != s.shift()` (preserving non-adjacent repeats).",
        1,
        "Reshaping, Puzzles & EDA",
        PUZZLES,
        "Filter with `s.loc[s.ne(s.shift())]`.",
        """
import pandas as pd

def drop_consecutive_dupes(s: pd.Series) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def drop_consecutive_dupes(s: pd.Series) -> pd.Series:
    return s.loc[s.ne(s.shift())].reset_index(drop=True)
""",
        """
import pandas as pd
out = drop_consecutive_dupes(pd.Series([1, 2, 2, 3, 2, 2, 1]))
assert list(out) == [1, 2, 3, 2, 1]
""",
    ),
    _pd_drill(
        80,
        "Subtract each row's mean from every cell in that row (100 Pandas Puzzles #23)",
        "Implement `demean_rows(df: pd.DataFrame) -> pd.DataFrame` subtracting each row's mean across columns using `df.sub(df.mean(axis=1), axis=0)`.",
        1,
        "Reshaping, Puzzles & EDA",
        PUZZLES,
        "Pass `axis=0` to `.sub(df.mean(axis=1), axis=0)` so row means align along the row index!",
        """
import pandas as pd

def demean_rows(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def demean_rows(df: pd.DataFrame) -> pd.DataFrame:
    return df.sub(df.mean(axis=1), axis=0)
""",
        """
import numpy as np, pandas as pd
df = pd.DataFrame([[1.0, 2.0, 3.0], [10.0, 20.0, 30.0]])
out = demean_rows(df)
assert np.allclose(out.mean(axis=1), [0.0, 0.0]) and np.allclose(out.iloc[1], [-10.0, 0.0, 10.0])
""",
    ),
    _pd_drill(
        81,
        "Find column with smallest sum (100 Pandas Puzzles #24)",
        "Implement `min_sum_column(df: pd.DataFrame) -> str` returning the column label with the minimum column sum via `df.sum().idxmin()`.",
        1,
        "Reshaping, Puzzles & EDA",
        PUZZLES,
        "Call `str(df.sum().idxmin())`.",
        """
import pandas as pd

def min_sum_column(df: pd.DataFrame) -> str:
    # write your code here
    pass
""",
        """
import pandas as pd

def min_sum_column(df: pd.DataFrame) -> str:
    return str(df.sum().idxmin())
""",
        """
import pandas as pd
df = pd.DataFrame({"a": [5, 6], "b": [1, 2], "c": [3, 4]})
assert min_sum_column(df) == "b"
""",
    ),
    _pd_drill(
        82,
        "Find the column name of the 3rd NaN in each row (100 Pandas Puzzles #26)",
        "Implement `third_nan_column(df: pd.DataFrame) -> pd.Series` returning for each row the column name where the 3rd `NaN` occurs (left-to-right).",
        3,
        "Reshaping, Puzzles & EDA",
        PUZZLES,
        "Compute `mask = (df.isna().cumsum(axis=1) == 3) & df.isna()` and take `mask.idxmax(axis=1)`!",
        """
import pandas as pd

def third_nan_column(df: pd.DataFrame) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def third_nan_column(df: pd.DataFrame) -> pd.Series:
    is_na = df.isna()
    hit = (is_na.cumsum(axis=1) == 3) & is_na
    return hit.idxmax(axis=1)
""",
        """
import numpy as np, pandas as pd
nan = np.nan
df = pd.DataFrame(
    [[1, nan, nan, 2, nan], [nan, nan, 3, nan, 4]],
    columns=["a", "b", "c", "d", "e"],
)
assert list(third_nan_column(df)) == ["e", "d"]
""",
    ),
    _pd_drill(
        83,
        "Distance back to the previous zero (100 Pandas Puzzles #46)",
        "Implement `steps_since_zero(s: pd.Series) -> pd.Series` returning for each element how many steps since the last `0` (or start of series, starting at 1 if no prior zero, and `0` at every `0`).",
        3,
        "Reshaping, Puzzles & EDA",
        PUZZLES,
        "Group streaks separated by zeros using `blocks = s.eq(0).cumsum()`, then inspect `(s != 0).groupby(blocks).cumsum()`!",
        """
import pandas as pd

def steps_since_zero(s: pd.Series) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def steps_since_zero(s: pd.Series) -> pd.Series:
    is_nonzero = s.ne(0)
    groups = s.eq(0).cumsum()
    return is_nonzero.groupby(groups).cumsum().astype(int)
""",
        """
import pandas as pd
s = pd.Series([7, 2, 0, 3, 4, 2, 5, 0, 3, 4])
assert list(steps_since_zero(s)) == [1, 2, 0, 1, 2, 3, 4, 0, 1, 2]
""",
    ),
    _pd_drill(
        84,
        "Cross-tabulation with row-normalized percentages (pd.crosstab)",
        "Implement `row_normalized_crosstab(df, row_col, col_col) -> pd.DataFrame` returning `pd.crosstab(df[row_col], df[col_col], normalize='index')`.",
        1,
        "Reshaping, Puzzles & EDA",
        DOCS,
        "Pass `normalize='index'` to `pd.crosstab` so every row sums to `1.0`.",
        """
import pandas as pd

def row_normalized_crosstab(df: pd.DataFrame, row_col: str, col_col: str) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def row_normalized_crosstab(df: pd.DataFrame, row_col: str, col_col: str) -> pd.DataFrame:
    return pd.crosstab(df[row_col], df[col_col], normalize="index")
""",
        """
import numpy as np, pandas as pd
df = pd.DataFrame({"grp": ["A", "A", "B", "B"], "ok": [1, 0, 1, 1]})
ct = row_normalized_crosstab(df, "grp", "ok")
assert np.isclose(ct.loc["A", 1], 0.5) and np.isclose(ct.loc["B", 1], 1.0)
assert np.allclose(ct.sum(axis=1), 1.0)
""",
    ),
    _pd_drill(
        85,
        "Join validation guard catching accidental many-to-many blowups",
        "Implement `safe_left_join(orders, customers, on='cust_id')` calling `pd.merge(orders, customers, on=on, how='left', validate='many_to_one')` so duplicate right-hand keys raise `MergeError`.",
        2,
        "Reshaping, Puzzles & EDA",
        DOCS,
        "Pass `how='left', validate='many_to_one'` to `pd.merge`.",
        """
import pandas as pd

def safe_left_join(orders: pd.DataFrame, customers: pd.DataFrame, on: str = "cust_id") -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def safe_left_join(orders: pd.DataFrame, customers: pd.DataFrame, on: str = "cust_id") -> pd.DataFrame:
    return pd.merge(orders, customers, on=on, how="left", validate="many_to_one")
""",
        """
import pandas as pd
o = pd.DataFrame({"cust_id": [1, 1, 2], "amt": [10, 20, 30]})
c_ok = pd.DataFrame({"cust_id": [1, 2], "tier": ["pro", "free"]})
assert len(safe_left_join(o, c_ok)) == 3
c_bad = pd.DataFrame({"cust_id": [1, 1], "tier": ["pro", "vip"]})
try:
    safe_left_join(o, c_bad)
    assert False, "Expected MergeError"
except pd.errors.MergeError:
    pass
""",
    ),
    _pd_drill(
        86,
        "Find unmatched rows via merge indicator=True (anti-join)",
        "Implement `left_anti_join(left, right, on='id')` returning rows in `left` whose `on` key does NOT appear in `right`.",
        2,
        "Reshaping, Puzzles & EDA",
        DOCS,
        "Merge with `how='left', indicator=True`, filter `_merge == 'left_only'`, and keep only `left.columns`.",
        """
import pandas as pd

def left_anti_join(left: pd.DataFrame, right: pd.DataFrame, on: str = "id") -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def left_anti_join(left: pd.DataFrame, right: pd.DataFrame, on: str = "id") -> pd.DataFrame:
    m = pd.merge(left, right[[on]].drop_duplicates(), on=on, how="left", indicator=True)
    return m.loc[m["_merge"] == "left_only", left.columns].reset_index(drop=True)
""",
        """
import pandas as pd
l = pd.DataFrame({"id": [1, 2, 3, 4], "v": ["a", "b", "c", "d"]})
r = pd.DataFrame({"id": [2, 4, 4]})
out = left_anti_join(l, r, on="id")
assert list(out["id"]) == [1, 3] and list(out.columns) == ["id", "v"]
""",
    ),
    _pd_drill(
        87,
        "Reshape paired wide columns with pd.wide_to_long",
        "Implement `tidy_yearly_metrics(df)` converting columns `['id', 'rev_2024', 'rev_2025', 'cost_2024', 'cost_2025']` into long format with `['id', 'year', 'rev', 'cost']`.",
        3,
        "Reshaping, Puzzles & EDA",
        DOCS,
        "Call `pd.wide_to_long(df, stubnames=['rev', 'cost'], i='id', j='year', sep='_').reset_index()`.",
        """
import pandas as pd

def tidy_yearly_metrics(df: pd.DataFrame) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd

def tidy_yearly_metrics(df: pd.DataFrame) -> pd.DataFrame:
    return (
        pd.wide_to_long(df, stubnames=["rev", "cost"], i="id", j="year", sep="_")
        .reset_index()
        .sort_values(["id", "year"])
        .reset_index(drop=True)
    )
""",
        """
import pandas as pd
df = pd.DataFrame({"id": ["A"], "rev_2024": [100], "rev_2025": [120], "cost_2024": [60], "cost_2025": [70]})
out = tidy_yearly_metrics(df)
assert list(out.columns) == ["id", "year", "rev", "cost"]
assert list(out["year"]) == [2024, 2025] and list(out["rev"]) == [100, 120]
""",
    ),
    _pd_drill(
        88,
        "Equal-frequency quantile binning with pd.qcut",
        "Implement `assign_tertiles(s: pd.Series) -> pd.Series` labeling values into `['low', 'mid', 'high']` using `pd.qcut(s, q=3, labels=['low', 'mid', 'high'])`.",
        1,
        "Reshaping, Puzzles & EDA",
        DOCS,
        "Call `pd.qcut(s, q=3, labels=['low', 'mid', 'high'])`.",
        """
import pandas as pd

def assign_tertiles(s: pd.Series) -> pd.Series:
    # write your code here
    pass
""",
        """
import pandas as pd

def assign_tertiles(s: pd.Series) -> pd.Series:
    return pd.qcut(s, q=3, labels=["low", "mid", "high"])
""",
        """
import pandas as pd
out = assign_tertiles(pd.Series([1, 2, 3, 10, 20, 30, 100, 200, 300]))
assert list(out) == ["low", "low", "low", "mid", "mid", "mid", "high", "high", "high"]
""",
    ),
    _pd_drill(
        89,
        "Compare two aligned DataFrames cell-by-cell via df.compare()",
        "Implement `changed_columns(df_before, df_after) -> list[str]` using `df_before.compare(df_after)` to return the sorted list of top-level column names that have at least one differing cell.",
        2,
        "Reshaping, Puzzles & EDA",
        DOCS,
        "Inspect `df_before.compare(df_after).columns.get_level_values(0).unique()`.",
        """
import pandas as pd

def changed_columns(df_before: pd.DataFrame, df_after: pd.DataFrame) -> list[str]:
    # write your code here
    pass
""",
        """
import pandas as pd

def changed_columns(df_before: pd.DataFrame, df_after: pd.DataFrame) -> list[str]:
    diff = df_before.compare(df_after)
    return sorted(diff.columns.get_level_values(0).unique().tolist())
""",
        """
import pandas as pd
a = pd.DataFrame({"x": [1, 2], "y": [3, 4], "z": [5, 6]})
b = pd.DataFrame({"x": [1, 9], "y": [3, 4], "z": [7, 6]})
assert changed_columns(a, b) == ["x", "z"]
assert changed_columns(a, a.copy()) == []
""",
    ),
    _pd_drill(
        90,
        "Vectorized pair correlation top-k finder (excluding self-pairs)",
        "Implement `top_correlated_pair(df: pd.DataFrame) -> tuple[str, str, float]` returning `(col_a, col_b, abs_corr)` for the most strongly correlated pair of distinct numeric columns (`col_a < col_b`).",
        3,
        "Reshaping, Puzzles & EDA",
        EXERCISES,
        "Compute `corr = df.corr(numeric_only=True).abs()`, mask the lower triangle + diagonal via `np.triu(np.ones(corr.shape, dtype=bool), k=1)`, stack, and take `idxmax()`.",
        """
import numpy as np
import pandas as pd

def top_correlated_pair(df: pd.DataFrame) -> tuple[str, str, float]:
    # write your code here
    pass
""",
        """
import numpy as np
import pandas as pd

def top_correlated_pair(df: pd.DataFrame) -> tuple[str, str, float]:
    corr = df.corr(numeric_only=True).abs()
    upper = corr.where(np.triu(np.ones(corr.shape, dtype=bool), k=1))
    pairs = upper.stack()
    (c1, c2), val = pairs.idxmax(), float(pairs.max())
    a, b = sorted((str(c1), str(c2)))
    return a, b, val
""",
        """
import numpy as np, pandas as pd
df = pd.DataFrame({"a": [1, 2, 3, 4, 5], "b": [2, 4, 6, 8, 10], "c": [5, 1, 4, 2, 3]})
c1, c2, val = top_correlated_pair(df)
assert (c1, c2) == ("a", "b") and np.isclose(val, 1.0)
""",
    ),
]


def main() -> None:
    data = json.loads(PANDAS_JSON.read_text(encoding="utf-8"))
    base = [d for d in data["drills"] if d["number"] <= 40]
    assert len(base) == 40, f"Expected 40 base pandas drills, got {len(base)}"
    combined = base + EXTRA_PANDAS_DRILLS
    assert len(combined) == 90
    PANDAS_JSON.write_text(json.dumps({"drills": combined}, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(combined)} Pandas drills to {PANDAS_JSON}")


if __name__ == "__main__":
    main()
