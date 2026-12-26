"""Generate 60 auto-tested Scikit-learn drills for curriculum/drills/sklearn_drills.json."""

from __future__ import annotations

import json
from pathlib import Path

OUT_PATH = Path(__file__).resolve().parents[1] / "curriculum" / "drills" / "sklearn_drills.json"

SK_GUIDE = "Scikit-learn Official Guide (BSD-3)"
INRIA_MOOC = "INRIA scikit-learn MOOC (CC-BY)"


def _drill(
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
        "id": f"sk-{num:03d}",
        "number": num,
        "title": title,
        "prompt_md": prompt_md,
        "difficulty": difficulty,
        "category": "sklearn",
        "topic": topic,
        "source": source,
        "hint": hint,
        "starter_code": starter_code.strip() + "\n",
        "solution_code": solution_code.strip() + "\n",
        "test_code": test_code.strip() + "\n",
    }


SKLEARN_DRILLS: list[dict] = [
    # --- Topic 1: Splits, Scaling & Encoding (1..10) ---
    _drill(
        1,
        "Stratified train/test split preserving class proportions",
        "Implement `stratified_split(X, y, test_size=0.25, seed=42)` returning `(X_train, X_test, y_train, y_test)` using `train_test_split(..., stratify=y, random_state=seed)`.",
        1,
        "Splits, Scaling & Encoding",
        SK_GUIDE,
        "Pass `test_size=test_size, stratify=y, random_state=seed` to `train_test_split`.",
        """
import numpy as np
from sklearn.model_selection import train_test_split

def stratified_split(X, y, test_size: float = 0.25, seed: int = 42):
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.model_selection import train_test_split

def stratified_split(X, y, test_size: float = 0.25, seed: int = 42):
    return train_test_split(X, y, test_size=test_size, stratify=y, random_state=seed)
""",
        """
import numpy as np
X = np.arange(200).reshape(100, 2)
y = np.array([0] * 80 + [1] * 20)
X_tr, X_te, y_tr, y_te = stratified_split(X, y, test_size=0.25, seed=7)
assert len(y_tr) == 75 and len(y_te) == 25
assert y_tr.sum() == 15 and y_te.sum() == 5
""",
    ),
    _drill(
        2,
        "Leak-free StandardScaler fit on train, transform on test",
        "Implement `scale_train_test(X_train, X_test)` fitting `StandardScaler` ONLY on `X_train` and returning `(X_train_scaled, X_test_scaled)`.",
        1,
        "Splits, Scaling & Encoding",
        SK_GUIDE,
        "Use `scaler = StandardScaler(); return scaler.fit_transform(X_train), scaler.transform(X_test)`.",
        """
import numpy as np
from sklearn.preprocessing import StandardScaler

def scale_train_test(X_train: np.ndarray, X_test: np.ndarray):
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.preprocessing import StandardScaler

def scale_train_test(X_train: np.ndarray, X_test: np.ndarray):
    scaler = StandardScaler()
    return scaler.fit_transform(X_train), scaler.transform(X_test)
""",
        """
import numpy as np
X_tr = np.array([[0.0, 10.0], [2.0, 20.0], [4.0, 30.0]])
X_te = np.array([[6.0, 40.0]])
tr_s, te_s = scale_train_test(X_tr, X_te)
assert np.allclose(tr_s.mean(axis=0), 0.0) and np.allclose(tr_s.std(axis=0), 1.0)
# Using train mean=2, std=sqrt(8/3) -> (6-2)/sqrt(8/3) = sqrt(6)
assert np.allclose(te_s[0, 0], (6.0 - 2.0) / np.std([0.0, 2.0, 4.0]))
""",
    ),
    _drill(
        3,
        "Outlier-resilient scaling with RobustScaler",
        "Implement `robust_scale(X)` returning `(X_scaled, center_, scale_)` from `RobustScaler()` (median and IQR).",
        1,
        "Splits, Scaling & Encoding",
        SK_GUIDE,
        "Fit `rs = RobustScaler()`, call `Xs = rs.fit_transform(X)`, and return `(Xs, rs.center_, rs.scale_)`.",
        """
import numpy as np
from sklearn.preprocessing import RobustScaler

def robust_scale(X: np.ndarray):
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.preprocessing import RobustScaler

def robust_scale(X: np.ndarray):
    rs = RobustScaler()
    Xs = rs.fit_transform(X)
    return Xs, rs.center_, rs.scale_
""",
        """
import numpy as np
X = np.array([[1.0], [2.0], [3.0], [4.0], [1000.0]])
Xs, center, scale = robust_scale(X)
assert np.allclose(center, [3.0]) and np.allclose(scale, [2.0])
assert np.allclose(Xs[:4, 0], [-1.0, -0.5, 0.0, 0.5])
""",
    ),
    _drill(
        4,
        "MinMaxScaler to a custom range [-1, 1]",
        "Implement `scale_neg1_pos1(X)` scaling every column into `[-1.0, 1.0]` with `MinMaxScaler(feature_range=(-1, 1))`.",
        1,
        "Splits, Scaling & Encoding",
        SK_GUIDE,
        "Instantiate `MinMaxScaler(feature_range=(-1, 1)).fit_transform(X)`.",
        """
import numpy as np
from sklearn.preprocessing import MinMaxScaler

def scale_neg1_pos1(X: np.ndarray) -> np.ndarray:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.preprocessing import MinMaxScaler

def scale_neg1_pos1(X: np.ndarray) -> np.ndarray:
    return MinMaxScaler(feature_range=(-1, 1)).fit_transform(X)
""",
        """
import numpy as np
X = np.array([[10.0, 0.0], [20.0, 5.0], [30.0, 10.0]])
out = scale_neg1_pos1(X)
assert np.allclose(out.min(axis=0), [-1.0, -1.0]) and np.allclose(out.max(axis=0), [1.0, 1.0])
assert np.allclose(out[1], [0.0, 0.0])
""",
    ),
    _drill(
        5,
        "Dense OneHotEncoder safe for unseen inference categories",
        "Implement `encode_categories(train_cats, test_cats)` using `OneHotEncoder(handle_unknown='ignore', sparse_output=False)` on 2D inputs, returning `(X_tr_enc, X_te_enc, feature_names)`.",
        1,
        "Splits, Scaling & Encoding",
        SK_GUIDE,
        "Fit `ohe.fit_transform(train_cats)`, transform `test_cats`, and return `ohe.get_feature_names_out()`.",
        """
import numpy as np
from sklearn.preprocessing import OneHotEncoder

def encode_categories(train_cats, test_cats):
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.preprocessing import OneHotEncoder

def encode_categories(train_cats, test_cats):
    ohe = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    tr = ohe.fit_transform(train_cats)
    te = ohe.transform(test_cats)
    return tr, te, list(ohe.get_feature_names_out())
""",
        """
import numpy as np
tr, te, names = encode_categories([["A"], ["B"], ["A"]], [["B"], ["UNSEEN"]])
assert tr.shape == (3, 2) and te.shape == (2, 2)
assert np.allclose(te[1], [0.0, 0.0]) and len(names) == 2
""",
    ),
    _drill(
        6,
        "OrdinalEncoder with explicit ordered categories and unknown_value",
        "Implement `encode_sizes(train_col, test_col)` encoding `['S', 'M', 'L', 'XL']` in exact ordinal order `0, 1, 2, 3` and mapping unseen labels to `-1` via `OrdinalEncoder`.",
        2,
        "Splits, Scaling & Encoding",
        INRIA_MOOC,
        "Pass `categories=[['S', 'M', 'L', 'XL']], handle_unknown='use_encoded_value', unknown_value=-1`.",
        """
from sklearn.preprocessing import OrdinalEncoder

def encode_sizes(train_col, test_col):
    # write your code here
    pass
""",
        """
from sklearn.preprocessing import OrdinalEncoder

def encode_sizes(train_col, test_col):
    enc = OrdinalEncoder(
        categories=[["S", "M", "L", "XL"]],
        handle_unknown="use_encoded_value",
        unknown_value=-1,
    )
    return enc.fit_transform(train_col), enc.transform(test_col)
""",
        """
import numpy as np
tr, te = encode_sizes([["L"], ["S"], ["M"], ["XL"]], [["M"], ["XXL"]])
assert np.allclose(tr.ravel(), [2, 0, 1, 3])
assert np.allclose(te.ravel(), [1, -1])
""",
    ),
    _drill(
        7,
        "Median SimpleImputer with missingness indicator columns",
        "Implement `impute_with_indicator(X_train, X_test)` using `SimpleImputer(strategy='median', add_indicator=True)` returning `(tr_imp, te_imp)`.",
        2,
        "Splits, Scaling & Encoding",
        SK_GUIDE,
        "Fit `SimpleImputer(strategy='median', add_indicator=True)` on `X_train`, then transform `X_test`.",
        """
import numpy as np
from sklearn.impute import SimpleImputer

def impute_with_indicator(X_train: np.ndarray, X_test: np.ndarray):
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.impute import SimpleImputer

def impute_with_indicator(X_train: np.ndarray, X_test: np.ndarray):
    imp = SimpleImputer(strategy="median", add_indicator=True)
    return imp.fit_transform(X_train), imp.transform(X_test)
""",
        """
import numpy as np
X_tr = np.array([[1.0, 10.0], [np.nan, 20.0], [5.0, 30.0]])
X_te = np.array([[np.nan, 40.0]])
tr, te = impute_with_indicator(X_tr, X_te)
assert tr.shape == (3, 3) and te.shape == (1, 3)
assert np.isclose(tr[1, 0], 3.0) and tr[1, 2] == 1.0 and te[0, 2] == 1.0
""",
    ),
    _drill(
        8,
        "Neighbor-based imputation via KNNImputer",
        "Implement `knn_impute(X, n_neighbors=2)` using `KNNImputer(n_neighbors=n_neighbors)` to impute missing entries based on closest complete rows.",
        2,
        "Splits, Scaling & Encoding",
        SK_GUIDE,
        "Call `KNNImputer(n_neighbors=n_neighbors).fit_transform(X)`.",
        """
import numpy as np
from sklearn.impute import KNNImputer

def knn_impute(X: np.ndarray, n_neighbors: int = 2) -> np.ndarray:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.impute import KNNImputer

def knn_impute(X: np.ndarray, n_neighbors: int = 2) -> np.ndarray:
    return KNNImputer(n_neighbors=n_neighbors).fit_transform(X)
""",
        """
import numpy as np
X = np.array([[1.0, 10.0], [1.1, 12.0], [10.0, 100.0], [1.05, np.nan]])
out = knn_impute(X, n_neighbors=2)
assert np.isfinite(out).all()
assert np.isclose(out[3, 1], 11.0)
""",
    ),
    _drill(
        9,
        "Quantile binning with KBinsDiscretizer",
        "Implement `quantile_bin(X, n_bins=4)` returning ordinal bin IDs (`encode='ordinal'`, `strategy='quantile'`) as integers.",
        2,
        "Splits, Scaling & Encoding",
        INRIA_MOOC,
        "Use `KBinsDiscretizer(n_bins=n_bins, encode='ordinal', strategy='quantile')`.",
        """
import numpy as np
from sklearn.preprocessing import KBinsDiscretizer

def quantile_bin(X: np.ndarray, n_bins: int = 4) -> np.ndarray:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.preprocessing import KBinsDiscretizer

def quantile_bin(X: np.ndarray, n_bins: int = 4) -> np.ndarray:
    kb = KBinsDiscretizer(n_bins=n_bins, encode="ordinal", strategy="quantile")
    return kb.fit_transform(X).astype(int)
""",
        """
import numpy as np
X = np.arange(1, 21, dtype=float).reshape(-1, 1)
b = quantile_bin(X, n_bins=4)
assert b.shape == (20, 1) and set(b.ravel()) == {0, 1, 2, 3}
assert b[0, 0] == 0 and b[-1, 0] == 3
""",
    ),
    _drill(
        10,
        "Encode multi-class string labels with LabelEncoder & inverse_transform",
        "Implement `roundtrip_labels(labels)` returning `(encoded_ints, classes_list, decoded_labels)` via `LabelEncoder`.",
        1,
        "Splits, Scaling & Encoding",
        SK_GUIDE,
        "Fit `le = LabelEncoder()`, compute `enc = le.fit_transform(labels)`, and decode with `le.inverse_transform(enc)`.",
        """
from sklearn.preprocessing import LabelEncoder

def roundtrip_labels(labels: list[str]):
    # write your code here
    pass
""",
        """
from sklearn.preprocessing import LabelEncoder

def roundtrip_labels(labels: list[str]):
    le = LabelEncoder()
    enc = le.fit_transform(labels)
    return enc, list(le.classes_), list(le.inverse_transform(enc))
""",
        """
enc, classes, decoded = roundtrip_labels(["cat", "dog", "bird", "cat"])
assert classes == ["bird", "cat", "dog"]
assert list(enc) == [1, 2, 0, 1] and decoded == ["cat", "dog", "bird", "cat"]
""",
    ),
    # --- Topic 2: Pipelines & ColumnTransformers (11..20) ---
    _drill(
        11,
        "Build a leak-free Pipeline with make_pipeline",
        "Implement `build_scaled_logreg(C=1.0)` returning `make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=1000))`.",
        1,
        "Pipelines & ColumnTransformers",
        SK_GUIDE,
        "Call `make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=1000))`.",
        """
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler

def build_scaled_logreg(C: float = 1.0) -> Pipeline:
    # write your code here
    pass
""",
        """
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler

def build_scaled_logreg(C: float = 1.0) -> Pipeline:
    return make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=1000))
""",
        """
from sklearn.datasets import load_iris
from sklearn.pipeline import Pipeline
X, y = load_iris(return_X_y=True)
p = build_scaled_logreg(C=0.5)
assert isinstance(p, Pipeline) and len(p.steps) == 2
assert p.fit(X, y).score(X, y) > 0.94
""",
    ),
    _drill(
        12,
        "ColumnTransformer returning a named Pandas DataFrame (set_output)",
        "Implement `transform_mixed_df(df, num_cols, cat_cols) -> pd.DataFrame` scaling `num_cols` and dense-OHE encoding `cat_cols` via `ColumnTransformer(...).set_output(transform='pandas')`.",
        2,
        "Pipelines & ColumnTransformers",
        SK_GUIDE,
        "Pass `OneHotEncoder(handle_unknown='ignore', sparse_output=False)` and call `.set_output(transform='pandas')`.",
        """
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def transform_mixed_df(df: pd.DataFrame, num_cols: list[str], cat_cols: list[str]) -> pd.DataFrame:
    # write your code here
    pass
""",
        """
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def transform_mixed_df(df: pd.DataFrame, num_cols: list[str], cat_cols: list[str]) -> pd.DataFrame:
    ct = ColumnTransformer([
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
    ])
    ct.set_output(transform="pandas")
    return ct.fit_transform(df)
""",
        """
import pandas as pd
df = pd.DataFrame({"x": [10.0, 20.0, 30.0], "c": ["a", "b", "a"]})
out = transform_mixed_df(df, ["x"], ["c"])
assert isinstance(out, pd.DataFrame) and out.shape == (3, 3)
assert any("x" in col for col in out.columns) and any("c_a" in col for col in out.columns)
""",
    ),
    _drill(
        13,
        "Dynamic column routing with make_column_selector",
        "Implement `auto_select_transform(df)` routing numeric columns (`dtype_include=np.number`) to `StandardScaler()` and non-numeric columns (`dtype_exclude=np.number`) to dense `OneHotEncoder(sparse_output=False)`.",
        2,
        "Pipelines & ColumnTransformers",
        INRIA_MOOC,
        "Use `make_column_selector(dtype_include=np.number)` and `make_column_selector(dtype_exclude=np.number)`.",
        """
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def auto_select_transform(df: pd.DataFrame) -> np.ndarray:
    # write your code here
    pass
""",
        """
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def auto_select_transform(df: pd.DataFrame) -> np.ndarray:
    ct = ColumnTransformer([
        ("num", StandardScaler(), make_column_selector(dtype_include=np.number)),
        ("cat", OneHotEncoder(sparse_output=False), make_column_selector(dtype_exclude=np.number)),
    ])
    return ct.fit_transform(df)
""",
        """
import pandas as pd
df = pd.DataFrame({"a": [1.0, 2.0, 3.0], "b": [10, 20, 30], "city": ["NY", "SF", "NY"]})
arr = auto_select_transform(df)
assert arr.shape == (3, 4)
""",
    ),
    _drill(
        14,
        "Stateless log1p pipeline step via FunctionTransformer",
        "Implement `build_log_ridge_pipe()` using `FunctionTransformer(np.log1p, inverse_func=np.expm1, feature_names_out='one-to-one')` followed by `StandardScaler()` and `Ridge(alpha=1.0)`.",
        2,
        "Pipelines & ColumnTransformers",
        SK_GUIDE,
        "Wrap `np.log1p` inside `FunctionTransformer(np.log1p, feature_names_out='one-to-one')` inside a `Pipeline`.",
        """
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

def build_log_ridge_pipe() -> Pipeline:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

def build_log_ridge_pipe() -> Pipeline:
    return Pipeline([
        ("log", FunctionTransformer(np.log1p, inverse_func=np.expm1, feature_names_out="one-to-one")),
        ("scale", StandardScaler()),
        ("ridge", Ridge(alpha=1.0)),
    ])
""",
        """
import numpy as np
X = np.array([[0.0], [1.0], [10.0], [100.0], [1000.0]])
y = np.log1p(X[:, 0]) * 3.0 + 1.0
p = build_log_ridge_pipe().fit(X, y)
assert p.score(X, y) > 0.97
assert list(p[:-1].get_feature_names_out(["x0"])) == ["x0"]
""",
    ),
    _drill(
        15,
        "Inspect transformed names via get_feature_names_out()",
        "Implement `get_ct_feature_names(df, num_cols, cat_cols) -> list[str]` fitting a `ColumnTransformer` (`verbose_feature_names_out=True`) and returning `list(ct.get_feature_names_out())`.",
        1,
        "Pipelines & ColumnTransformers",
        SK_GUIDE,
        "Fit the `ColumnTransformer` on `df` and return `list(ct.get_feature_names_out())`.",
        """
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def get_ct_feature_names(df: pd.DataFrame, num_cols: list[str], cat_cols: list[str]) -> list[str]:
    # write your code here
    pass
""",
        """
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def get_ct_feature_names(df: pd.DataFrame, num_cols: list[str], cat_cols: list[str]) -> list[str]:
    ct = ColumnTransformer([
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(sparse_output=False), cat_cols),
    ])
    ct.fit(df)
    return list(ct.get_feature_names_out())
""",
        """
import pandas as pd
df = pd.DataFrame({"age": [20, 30], "tier": ["free", "pro"]})
names = get_ct_feature_names(df, ["age"], ["tier"])
assert names == ["num__age", "cat__tier_free", "cat__tier_pro"]
""",
    ),
    _drill(
        16,
        "Log-target regression via TransformedTargetRegressor",
        "Implement `fit_log_target_regressor(X, y)` wrapping `LinearRegression()` in `TransformedTargetRegressor(func=np.log1p, inverse_func=np.expm1)` and returning the fitted wrapper.",
        2,
        "Pipelines & ColumnTransformers",
        SK_GUIDE,
        "Instantiate `TransformedTargetRegressor(regressor=LinearRegression(), func=np.log1p, inverse_func=np.expm1).fit(X, y)`.",
        """
import numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.linear_model import LinearRegression

def fit_log_target_regressor(X: np.ndarray, y: np.ndarray) -> TransformedTargetRegressor:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.linear_model import LinearRegression

def fit_log_target_regressor(X: np.ndarray, y: np.ndarray) -> TransformedTargetRegressor:
    ttr = TransformedTargetRegressor(
        regressor=LinearRegression(), func=np.log1p, inverse_func=np.expm1
    )
    return ttr.fit(X, y)
""",
        """
import numpy as np
X = np.linspace(0, 4, 25).reshape(-1, 1)
y = np.expm1(1.2 * X[:, 0] + 0.5)
model = fit_log_target_regressor(X, y)
preds = model.predict(X)
assert np.allclose(preds, y, rtol=1e-4)
""",
    ),
    _drill(
        17,
        "ColumnTransformer remainder='passthrough' vs 'drop'",
        "Implement `scale_only_first_col(X)` using `ColumnTransformer([('s', StandardScaler(), [0])], remainder='passthrough')` so column 0 is standardized while remaining columns pass unchanged.",
        2,
        "Pipelines & ColumnTransformers",
        SK_GUIDE,
        "Specify `remainder='passthrough'` on `ColumnTransformer`.",
        """
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler

def scale_only_first_col(X: np.ndarray) -> np.ndarray:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler

def scale_only_first_col(X: np.ndarray) -> np.ndarray:
    ct = ColumnTransformer([("s", StandardScaler(), [0])], remainder="passthrough")
    return ct.fit_transform(X)
""",
        """
import numpy as np
X = np.array([[10.0, 1.0], [20.0, 0.0], [30.0, 1.0]])
out = scale_only_first_col(X)
assert np.allclose(out[:, 0].mean(), 0.0) and np.allclose(out[:, 1], [1.0, 0.0, 1.0])
""",
    ),
    _drill(
        18,
        "Combine parallel feature extractors with FeatureUnion",
        "Implement `pca_and_raw_union(X, n_components=2)` using `FeatureUnion([('raw', StandardScaler()), ('pca', PCA(n_components=n_components))])` returning the concatenated feature matrix.",
        2,
        "Pipelines & ColumnTransformers",
        SK_GUIDE,
        "Call `FeatureUnion([('raw', StandardScaler()), ('pca', PCA(n_components=n_components))]).fit_transform(X)`.",
        """
import numpy as np
from sklearn.decomposition import PCA
from sklearn.pipeline import FeatureUnion
from sklearn.preprocessing import StandardScaler

def pca_and_raw_union(X: np.ndarray, n_components: int = 2) -> np.ndarray:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.decomposition import PCA
from sklearn.pipeline import FeatureUnion
from sklearn.preprocessing import StandardScaler

def pca_and_raw_union(X: np.ndarray, n_components: int = 2) -> np.ndarray:
    union = FeatureUnion([("raw", StandardScaler()), ("pca", PCA(n_components=n_components))])
    return union.fit_transform(X)
""",
        """
import numpy as np
rng = np.random.default_rng(0)
X = rng.normal(size=(30, 5))
out = pca_and_raw_union(X, n_components=2)
assert out.shape == (30, 7)
""",
    ),
    _drill(
        19,
        "Write a custom sklearn Transformer (BaseEstimator + TransformerMixin)",
        "Implement `ClipTransformer(lower=None, upper=None)` inheriting `BaseEstimator, TransformerMixin` with `fit(self, X, y=None)` and `transform(self, X)` returning `np.clip(X, self.lower, self.upper)`.",
        3,
        "Pipelines & ColumnTransformers",
        SK_GUIDE,
        "Store `self.lower = lower` and `self.upper = upper` unmodified in `__init__`; `fit` returns `self`.",
        """
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin

class ClipTransformer(BaseEstimator, TransformerMixin):
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin

class ClipTransformer(BaseEstimator, TransformerMixin):
    def __init__(self, lower=None, upper=None):
        self.lower = lower
        self.upper = upper

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        return np.clip(np.asarray(X, dtype=float), self.lower, self.upper)
""",
        """
import numpy as np
from sklearn.base import clone
from sklearn.pipeline import Pipeline
t = ClipTransformer(lower=0.0, upper=10.0)
X = np.array([[-5.0, 2.0], [8.0, 25.0]])
out = Pipeline([("clip", t)]).fit_transform(X)
assert np.allclose(out, [[0.0, 2.0], [8.0, 10.0]])
assert clone(t).get_params() == {"lower": 0.0, "upper": 10.0}
""",
    ),
    _drill(
        20,
        "Access and update nested Pipeline parameters with set_params",
        "Implement `reconfigure_pipe(pipe, new_alpha)` cloning `pipe` via `sklearn.base.clone`, updating `model__alpha=new_alpha` with `set_params`, and returning the modified clone without mutating the original.",
        2,
        "Pipelines & ColumnTransformers",
        SK_GUIDE,
        "Use `cloned = clone(pipe); cloned.set_params(model__alpha=new_alpha); return cloned`.",
        """
from sklearn.base import clone
from sklearn.pipeline import Pipeline

def reconfigure_pipe(pipe: Pipeline, new_alpha: float) -> Pipeline:
    # write your code here
    pass
""",
        """
from sklearn.base import clone
from sklearn.pipeline import Pipeline

def reconfigure_pipe(pipe: Pipeline, new_alpha: float) -> Pipeline:
    cloned = clone(pipe)
    cloned.set_params(model__alpha=new_alpha)
    return cloned
""",
        """
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
orig = Pipeline([("scale", StandardScaler()), ("model", Ridge(alpha=1.0))])
mod = reconfigure_pipe(orig, 25.0)
assert orig.get_params()["model__alpha"] == 1.0
assert mod.get_params()["model__alpha"] == 25.0
""",
    ),
    # --- Topic 3: Linear & Regularized Models (21..30) ---
    _drill(
        21,
        "Fit LinearRegression and extract slope & intercept",
        "Implement `fit_ols(X, y)` returning `(coef_array, float_intercept)` from `LinearRegression().fit(X, y)`.",
        1,
        "Linear & Regularized Models",
        SK_GUIDE,
        "Fit `lr = LinearRegression().fit(X, y)` and return `(lr.coef_, float(lr.intercept_))`.",
        """
import numpy as np
from sklearn.linear_model import LinearRegression

def fit_ols(X: np.ndarray, y: np.ndarray):
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.linear_model import LinearRegression

def fit_ols(X: np.ndarray, y: np.ndarray):
    lr = LinearRegression().fit(X, y)
    return lr.coef_, float(lr.intercept_)
""",
        """
import numpy as np
X = np.array([[1.0, 0.0], [0.0, 1.0], [2.0, 3.0], [4.0, 1.0]])
y = 3.0 * X[:, 0] - 2.0 * X[:, 1] + 5.0
coef, bias = fit_ols(X, y)
assert np.allclose(coef, [3.0, -2.0]) and np.isclose(bias, 5.0)
""",
    ),
    _drill(
        22,
        "Verify Ridge L2 shrinkage decreases weight norm as alpha increases",
        "Implement `ridge_weight_norms(X, y, alphas)` returning a list of L2 norms `float(np.linalg.norm(coef_))` for scaled `Ridge(alpha=a)` across `alphas`.",
        1,
        "Linear & Regularized Models",
        INRIA_MOOC,
        "Scale `X` with `StandardScaler()`, fit `Ridge(alpha=a)`, and append `float(np.linalg.norm(m.coef_))`.",
        """
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

def ridge_weight_norms(X: np.ndarray, y: np.ndarray, alphas: list[float]) -> list[float]:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

def ridge_weight_norms(X: np.ndarray, y: np.ndarray, alphas: list[float]) -> list[float]:
    Xs = StandardScaler().fit_transform(X)
    return [float(np.linalg.norm(Ridge(alpha=a).fit(Xs, y).coef_)) for a in alphas]
""",
        """
import numpy as np
rng = np.random.default_rng(0)
X = rng.normal(size=(60, 5))
y = X @ np.array([3.0, -2.0, 1.0, 0.5, 0.0]) + rng.normal(0, 0.2, size=60)
norms = ridge_weight_norms(X, y, [0.01, 1.0, 100.0])
assert norms[0] > norms[1] > norms[2] > 0.0
""",
    ),
    _drill(
        23,
        "Select non-zero features with Lasso L1 sparsity",
        "Implement `lasso_nonzero_indices(X, y, alpha=0.5) -> list[int]` fitting scaled `Lasso(alpha=alpha, max_iter=5000)` and returning sorted indices where `abs(coef_) > 1e-6`.",
        2,
        "Linear & Regularized Models",
        SK_GUIDE,
        "Fit `Pipeline([('s', StandardScaler()), ('m', Lasso(alpha=alpha, max_iter=5000))])` and inspect `coef_`.",
        """
import numpy as np
from sklearn.linear_model import Lasso
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def lasso_nonzero_indices(X: np.ndarray, y: np.ndarray, alpha: float = 0.5) -> list[int]:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.linear_model import Lasso
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def lasso_nonzero_indices(X: np.ndarray, y: np.ndarray, alpha: float = 0.5) -> list[int]:
    pipe = Pipeline([("s", StandardScaler()), ("m", Lasso(alpha=alpha, max_iter=5000))]).fit(X, y)
    coef = pipe.named_steps["m"].coef_
    return [int(i) for i, w in enumerate(coef) if abs(w) > 1e-6]
""",
        """
import numpy as np
rng = np.random.default_rng(42)
X = rng.normal(size=(120, 6))
y = 5.0 * X[:, 1] - 4.0 * X[:, 4] + rng.normal(0, 0.2, size=120)
idx = lasso_nonzero_indices(X, y, alpha=0.5)
assert idx == [1, 4]
""",
    ),
    _drill(
        24,
        "Automatic alpha selection with RidgeCV",
        "Implement `select_ridge_alpha(X, y, alphas)` returning `(float(best_alpha), float(r2_on_X))` using scaled `RidgeCV(alphas=alphas)`.",
        1,
        "Linear & Regularized Models",
        SK_GUIDE,
        "Wrap `StandardScaler()` and `RidgeCV(alphas=alphas)` in a `Pipeline` and read `named_steps['ridge'].alpha_`.",
        """
import numpy as np
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def select_ridge_alpha(X: np.ndarray, y: np.ndarray, alphas: list[float]):
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def select_ridge_alpha(X: np.ndarray, y: np.ndarray, alphas: list[float]):
    pipe = Pipeline([("s", StandardScaler()), ("ridge", RidgeCV(alphas=alphas))]).fit(X, y)
    return float(pipe.named_steps["ridge"].alpha_), float(pipe.score(X, y))
""",
        """
from sklearn.datasets import load_diabetes
X, y = load_diabetes(return_X_y=True)
alpha, r2 = select_ridge_alpha(X, y, [0.1, 1.0, 10.0, 100.0])
assert alpha in (0.1, 1.0, 10.0, 100.0) and r2 > 0.45
""",
    ),
    _drill(
        25,
        "ElasticNet blending L1 and L2 penalties",
        "Implement `fit_elasticnet(X, y, alpha=0.5, l1_ratio=0.7)` returning `(coef_, n_nonzero)` on standardized features.",
        2,
        "Linear & Regularized Models",
        SK_GUIDE,
        "Scale `X`, fit `ElasticNet(alpha=alpha, l1_ratio=l1_ratio, max_iter=5000)`, count `abs(coef_) > 1e-6`.",
        """
import numpy as np
from sklearn.linear_model import ElasticNet
from sklearn.preprocessing import StandardScaler

def fit_elasticnet(X: np.ndarray, y: np.ndarray, alpha: float = 0.5, l1_ratio: float = 0.7):
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.linear_model import ElasticNet
from sklearn.preprocessing import StandardScaler

def fit_elasticnet(X: np.ndarray, y: np.ndarray, alpha: float = 0.5, l1_ratio: float = 0.7):
    Xs = StandardScaler().fit_transform(X)
    m = ElasticNet(alpha=alpha, l1_ratio=l1_ratio, max_iter=5000).fit(Xs, y)
    return m.coef_, int(np.sum(np.abs(m.coef_) > 1e-6))
""",
        """
import numpy as np
rng = np.random.default_rng(7)
X = rng.normal(size=(100, 6))
y = 4.0 * X[:, 0] + rng.normal(0, 0.3, size=100)
coef, nnz = fit_elasticnet(X, y, alpha=0.5, l1_ratio=0.8)
assert coef.shape == (6,) and 1 <= nnz < 6 and abs(coef[0]) > 2.0
""",
    ),
    _drill(
        26,
        "Polynomial feature expansion for non-linear curve fitting",
        "Implement `fit_poly_curve(x_1d, y, degree=3)` fitting `Pipeline([('poly', PolynomialFeatures(degree=degree)), ('lr', LinearRegression())])` on `x_1d.reshape(-1, 1)` and returning predictions on `x_1d`.",
        1,
        "Linear & Regularized Models",
        INRIA_MOOC,
        "Reshape `X = np.asarray(x_1d).reshape(-1, 1)`, fit the polynomial pipeline, and return `pipe.predict(X)`.",
        """
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures

def fit_poly_curve(x_1d: np.ndarray, y: np.ndarray, degree: int = 3) -> np.ndarray:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures

def fit_poly_curve(x_1d: np.ndarray, y: np.ndarray, degree: int = 3) -> np.ndarray:
    X = np.asarray(x_1d, dtype=float).reshape(-1, 1)
    pipe = Pipeline([("poly", PolynomialFeatures(degree=degree)), ("lr", LinearRegression())]).fit(X, y)
    return pipe.predict(X)
""",
        """
import numpy as np
x = np.linspace(-3, 3, 40)
y = 0.5 * x**3 - 2.0 * x**2 + x + 1.0
preds = fit_poly_curve(x, y, degree=3)
assert np.allclose(preds, y, atol=1e-6)
""",
    ),
    _drill(
        27,
        "Binary LogisticRegression probabilities & class ordering",
        "Implement `positive_class_probs(X_train, y_train, X_test, positive_label)` fitting scaled `LogisticRegression(max_iter=1000)` and extracting the exact column of `predict_proba(X_test)` matching `positive_label` via `classes_`.",
        2,
        "Linear & Regularized Models",
        SK_GUIDE,
        "Look up `idx = list(pipe.classes_).index(positive_label)` instead of assuming column 1!",
        """
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def positive_class_probs(X_train, y_train, X_test, positive_label) -> np.ndarray:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def positive_class_probs(X_train, y_train, X_test, positive_label) -> np.ndarray:
    pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)
    idx = list(pipe.classes_).index(positive_label)
    return pipe.predict_proba(X_test)[:, idx]
""",
        """
import numpy as np
X = np.array([[-3.0], [-2.0], [-1.0], [1.0], [2.0], [3.0]])
y = np.array(["spam", "spam", "spam", "ham", "ham", "ham"])
# Alphabetically 'ham' is index 0, 'spam' is index 1!
p_ham = positive_class_probs(X, y, np.array([[4.0], [-4.0]]), "ham")
assert p_ham[0] > 0.9 and p_ham[1] < 0.1
""",
    ),
    _drill(
        28,
        "Outlier-robust HuberRegressor vs Ordinary Least Squares",
        "Implement `compare_ols_vs_huber(X, y)` returning `(ols_slope, huber_slope)` on 1D regression data with extreme y-outliers.",
        2,
        "Linear & Regularized Models",
        SK_GUIDE,
        "Fit `LinearRegression()` and `HuberRegressor()` on `X` and return `(float(ols.coef_[0]), float(huber.coef_[0]))`.",
        """
import numpy as np
from sklearn.linear_model import HuberRegressor, LinearRegression

def compare_ols_vs_huber(X: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.linear_model import HuberRegressor, LinearRegression

def compare_ols_vs_huber(X: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    ols = LinearRegression().fit(X, y)
    huber = HuberRegressor().fit(X, y)
    return float(ols.coef_[0]), float(huber.coef_[0])
""",
        """
import numpy as np
X = np.arange(1, 21, dtype=float).reshape(-1, 1)
y = 2.0 * X[:, 0] + 1.0
y[-1] = 200.0  # single severe outlier
ols_w, huber_w = compare_ols_vs_huber(X, y)
assert abs(huber_w - 2.0) < 0.25 and abs(ols_w - 2.0) > 1.5
""",
    ),
    _drill(
        29,
        "Multi-class softmax prediction confidence with LogisticRegression",
        "Implement `predict_with_confidence(X_train, y_train, X_test)` returning `(predicted_labels, max_probabilities)` from a scaled `LogisticRegression(max_iter=1000)`.",
        1,
        "Linear & Regularized Models",
        SK_GUIDE,
        "Compute `probs = pipe.predict_proba(X_test)`, `preds = pipe.classes_[probs.argmax(axis=1)]`, and `conf = probs.max(axis=1)`.",
        """
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def predict_with_confidence(X_train, y_train, X_test):
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def predict_with_confidence(X_train, y_train, X_test):
    pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)
    probs = pipe.predict_proba(X_test)
    preds = pipe.classes_[probs.argmax(axis=1)]
    return preds, probs.max(axis=1)
""",
        """
from sklearn.datasets import load_iris
X, y = load_iris(return_X_y=True)
preds, conf = predict_with_confidence(X, y, X[:10])
assert len(preds) == 10 and (conf >= 0.5).all() and (preds == 0).all()
""",
    ),
    _drill(
        30,
        "Beat a DummyRegressor baseline cleanly",
        "Implement `beats_dummy_baseline(X_train, X_test, y_train, y_test)` returning `(dummy_r2, ridge_r2, improvement)` comparing `DummyRegressor(strategy='mean')` vs scaled `Ridge()`.",
        1,
        "Linear & Regularized Models",
        INRIA_MOOC,
        "Fit `DummyRegressor(strategy='mean')` and `make_pipeline(StandardScaler(), Ridge())` and return their `.score(X_test, y_test)` difference.",
        """
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def beats_dummy_baseline(X_train, X_test, y_train, y_test):
    # write your code here
    pass
""",
        """
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def beats_dummy_baseline(X_train, X_test, y_train, y_test):
    dummy = DummyRegressor(strategy="mean").fit(X_train, y_train)
    ridge = make_pipeline(StandardScaler(), Ridge()).fit(X_train, y_train)
    d_r2 = float(dummy.score(X_test, y_test))
    r_r2 = float(ridge.score(X_test, y_test))
    return d_r2, r_r2, float(r_r2 - d_r2)
""",
        """
from sklearn.datasets import load_diabetes
from sklearn.model_selection import train_test_split
X, y = load_diabetes(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42)
d_r2, r_r2, diff = beats_dummy_baseline(X_tr, X_te, y_tr, y_te)
assert d_r2 <= 0.05 and r_r2 > 0.40 and diff > 0.40
""",
    ),
    # --- Topic 4: Evaluation Metrics & Thresholds (31..40) ---
    _drill(
        31,
        "Extract TN, FP, FN, TP and specificity from confusion_matrix",
        "Implement `binary_cm_stats(y_true, y_pred) -> dict` returning `{'tn', 'fp', 'fn', 'tp', 'specificity', 'fpr'}` using `confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()`.",
        1,
        "Evaluation Metrics & Thresholds",
        SK_GUIDE,
        "Unpack `tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()`; `specificity = tn / (tn + fp)`.",
        """
from sklearn.metrics import confusion_matrix

def binary_cm_stats(y_true, y_pred) -> dict:
    # write your code here
    pass
""",
        """
from sklearn.metrics import confusion_matrix

def binary_cm_stats(y_true, y_pred) -> dict:
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    spec = float(tn / (tn + fp)) if (tn + fp) else 0.0
    fpr = float(fp / (tn + fp)) if (tn + fp) else 0.0
    return {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp), "specificity": spec, "fpr": fpr}
""",
        """
import numpy as np
st = binary_cm_stats([0, 0, 0, 0, 1, 1], [0, 0, 0, 1, 1, 0])
assert st["tn"] == 3 and st["fp"] == 1 and st["fn"] == 1 and st["tp"] == 1
assert np.isclose(st["specificity"], 0.75) and np.isclose(st["fpr"], 0.25)
""",
    ),
    _drill(
        32,
        "Compute precision, recall, F1, and balanced accuracy",
        "Implement `classification_summary(y_true, y_pred) -> dict` returning floats for `'precision'`, `'recall'`, `'f1'`, and `'balanced_accuracy'`.",
        1,
        "Evaluation Metrics & Thresholds",
        SK_GUIDE,
        "Call `precision_score`, `recall_score`, `f1_score`, and `balanced_accuracy_score` with `zero_division=0`.",
        """
from sklearn.metrics import balanced_accuracy_score, f1_score, precision_score, recall_score

def classification_summary(y_true, y_pred) -> dict[str, float]:
    # write your code here
    pass
""",
        """
from sklearn.metrics import balanced_accuracy_score, f1_score, precision_score, recall_score

def classification_summary(y_true, y_pred) -> dict[str, float]:
    return {
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
    }
""",
        """
import numpy as np
s = classification_summary([0, 0, 0, 0, 1, 1], [0, 0, 0, 0, 1, 0])
assert np.isclose(s["precision"], 1.0) and np.isclose(s["recall"], 0.5)
assert np.isclose(s["f1"], 2 / 3) and np.isclose(s["balanced_accuracy"], 0.75)
""",
    ),
    _drill(
        33,
        "ROC-AUC vs Average Precision (PR-AUC) from predicted probabilities",
        "Implement `ranking_metrics(y_true, y_prob) -> tuple[float, float]` returning `(roc_auc, pr_auc)`.",
        1,
        "Evaluation Metrics & Thresholds",
        SK_GUIDE,
        "Use `roc_auc_score(y_true, y_prob)` and `average_precision_score(y_true, y_prob)`.",
        """
from sklearn.metrics import average_precision_score, roc_auc_score

def ranking_metrics(y_true, y_prob) -> tuple[float, float]:
    # write your code here
    pass
""",
        """
from sklearn.metrics import average_precision_score, roc_auc_score

def ranking_metrics(y_true, y_prob) -> tuple[float, float]:
    return float(roc_auc_score(y_true, y_prob)), float(average_precision_score(y_true, y_prob))
""",
        """
import numpy as np
roc, pr = ranking_metrics([0, 0, 0, 1, 1], [0.1, 0.2, 0.3, 0.8, 0.9])
assert np.isclose(roc, 1.0) and np.isclose(pr, 1.0)
""",
    ),
    _drill(
        34,
        "Custom probability threshold prediction",
        "Implement `predict_at_threshold(y_prob, threshold) -> np.ndarray` returning `int` predictions `1` where `y_prob >= threshold` else `0`.",
        1,
        "Evaluation Metrics & Thresholds",
        SK_GUIDE,
        "Return `(np.asarray(y_prob) >= threshold).astype(int)`.",
        """
import numpy as np

def predict_at_threshold(y_prob: np.ndarray, threshold: float) -> np.ndarray:
    # write your code here
    pass
""",
        """
import numpy as np

def predict_at_threshold(y_prob: np.ndarray, threshold: float) -> np.ndarray:
    return (np.asarray(y_prob, dtype=float) >= threshold).astype(int)
""",
        """
import numpy as np
out = predict_at_threshold(np.array([0.1, 0.3, 0.31, 0.8]), 0.3)
assert out.dtype.kind in ("i", "u") and list(out) == [0, 1, 1, 1]
""",
    ),
    _drill(
        35,
        "Find F1-optimal decision threshold from precision_recall_curve",
        "Implement `best_f1_threshold(y_true, y_prob) -> tuple[float, float]` using `precision_recall_curve` to find `(threshold, best_f1)` maximizing F1 across all candidate thresholds.",
        2,
        "Evaluation Metrics & Thresholds",
        SK_GUIDE,
        "Compute `p, r, t = precision_recall_curve(y_true, y_prob)`, `f1s = 2*p[:-1]*r[:-1] / np.maximum(p[:-1]+r[:-1], 1e-12)`, and pick `argmax`.",
        """
import numpy as np
from sklearn.metrics import precision_recall_curve

def best_f1_threshold(y_true, y_prob) -> tuple[float, float]:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.metrics import precision_recall_curve

def best_f1_threshold(y_true, y_prob) -> tuple[float, float]:
    prec, rec, thresh = precision_recall_curve(y_true, y_prob)
    p, r = prec[:-1], rec[:-1]
    denom = p + r
    f1s = np.where(denom > 0, 2.0 * p * r / denom, 0.0)
    idx = int(np.argmax(f1s))
    return float(thresh[idx]), float(f1s[idx])
""",
        """
import numpy as np
y = np.array([0, 0, 0, 0, 0, 1, 1, 1])
p = np.array([0.05, 0.1, 0.12, 0.18, 0.25, 0.30, 0.42, 0.70])
th, best_f1 = best_f1_threshold(y, p)
assert np.isclose(th, 0.30) and np.isclose(best_f1, 1.0)
""",
    ),
    _drill(
        36,
        "Brier score and log-loss for probability calibration quality",
        "Implement `probability_quality(y_true, y_prob) -> dict` returning `{'log_loss': ..., 'brier': ...}` using `log_loss` and `brier_score_loss`.",
        2,
        "Evaluation Metrics & Thresholds",
        SK_GUIDE,
        "Call `log_loss(y_true, y_prob)` and `brier_score_loss(y_true, y_prob)`.",
        """
from sklearn.metrics import brier_score_loss, log_loss

def probability_quality(y_true, y_prob) -> dict[str, float]:
    # write your code here
    pass
""",
        """
from sklearn.metrics import brier_score_loss, log_loss

def probability_quality(y_true, y_prob) -> dict[str, float]:
    return {
        "log_loss": float(log_loss(y_true, y_prob)),
        "brier": float(brier_score_loss(y_true, y_prob)),
    }
""",
        """
good = probability_quality([0, 0, 1, 1], [0.05, 0.1, 0.9, 0.95])
bad = probability_quality([0, 0, 1, 1], [0.45, 0.55, 0.55, 0.45])
assert good["log_loss"] < bad["log_loss"] and good["brier"] < bad["brier"]
""",
    ),
    _drill(
        37,
        "Cross-validated threshold tuning with TunedThresholdClassifierCV",
        "Implement `fit_tuned_threshold(X, y)` wrapping `make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))` inside `TunedThresholdClassifierCV(scoring='f1', cv=4, random_state=42)` and returning the fitted estimator.",
        3,
        "Evaluation Metrics & Thresholds",
        SK_GUIDE,
        "Instantiate `TunedThresholdClassifierCV(estimator=pipe, scoring='f1', cv=4, random_state=42).fit(X, y)`.",
        """
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import TunedThresholdClassifierCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def fit_tuned_threshold(X, y) -> TunedThresholdClassifierCV:
    # write your code here
    pass
""",
        """
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import TunedThresholdClassifierCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def fit_tuned_threshold(X, y) -> TunedThresholdClassifierCV:
    pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    return TunedThresholdClassifierCV(estimator=pipe, scoring="f1", cv=4, random_state=42).fit(X, y)
""",
        """
from sklearn.datasets import make_classification
X, y = make_classification(n_samples=350, n_features=6, weights=[0.9, 0.1], random_state=42)
est = fit_tuned_threshold(X, y)
assert hasattr(est, "best_threshold_") and 0.0 < est.best_threshold_ < 0.9
assert est.predict(X).shape == (350,)
""",
    ),
    _drill(
        38,
        "Macro vs Weighted F1 on imbalanced multi-class predictions",
        "Implement `multiclass_f1_pair(y_true, y_pred) -> tuple[float, float]` returning `(macro_f1, weighted_f1)`.",
        1,
        "Evaluation Metrics & Thresholds",
        SK_GUIDE,
        "Call `f1_score(..., average='macro', zero_division=0)` and `average='weighted'`.",
        """
from sklearn.metrics import f1_score

def multiclass_f1_pair(y_true, y_pred) -> tuple[float, float]:
    # write your code here
    pass
""",
        """
from sklearn.metrics import f1_score

def multiclass_f1_pair(y_true, y_pred) -> tuple[float, float]:
    return (
        float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        float(f1_score(y_true, y_pred, average="weighted", zero_division=0)),
    )
""",
        """
# Majority class 0 is perfect, tiny class 2 is completely missed -> weighted >> macro!
y_true = [0] * 10 + [1] * 4 + [2] * 2
y_pred = [0] * 10 + [1] * 4 + [0] * 2
macro, weighted = multiclass_f1_pair(y_true, y_pred)
assert weighted > macro + 0.15
""",
    ),
    _drill(
        39,
        "Build a custom business-cost scorer via make_scorer",
        "Implement `make_asymmetric_cost_scorer(fp_cost=1.0, fn_cost=5.0)` returning an sklearn scorer (`greater_is_better=False`) that returns total cost `fp * fp_cost + fn * fn_cost`.",
        3,
        "Evaluation Metrics & Thresholds",
        SK_GUIDE,
        "Define `def cost(y_t, y_p): ...` using `confusion_matrix(y_t, y_p, labels=[0, 1]).ravel()` and wrap with `make_scorer(cost, greater_is_better=False)`.",
        """
from sklearn.metrics import confusion_matrix, make_scorer

def make_asymmetric_cost_scorer(fp_cost: float = 1.0, fn_cost: float = 5.0):
    # write your code here
    pass
""",
        """
from sklearn.metrics import confusion_matrix, make_scorer

def make_asymmetric_cost_scorer(fp_cost: float = 1.0, fn_cost: float = 5.0):
    def _cost(y_true, y_pred) -> float:
        tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
        return float(fp * fp_cost + fn * fn_cost)

    return make_scorer(_cost, greater_is_better=False)
""",
        """
import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
class _Stub(ClassifierMixin, BaseEstimator):
    classes_ = np.array([0, 1])
    def predict(self, X):
        return np.array([0, 1, 0, 1])  # vs [0, 0, 1, 1] -> 1 FP, 1 FN -> cost = 1*2 + 1*10 = 12 -> score = -12
scorer = make_asymmetric_cost_scorer(fp_cost=2.0, fn_cost=10.0)
assert np.isclose(scorer(_Stub(), np.zeros((4, 1)), np.array([0, 0, 1, 1])), -12.0)
""",
    ),
    _drill(
        40,
        "Regression error metrics suite (MAE, RMSE, MAPE, R²)",
        "Implement `regression_suite(y_true, y_pred) -> dict` returning floats for `'mae'`, `'rmse'`, `'mape'`, and `'r2'`.",
        1,
        "Evaluation Metrics & Thresholds",
        SK_GUIDE,
        "Use `mean_absolute_error`, `root_mean_squared_error`, `mean_absolute_percentage_error`, and `r2_score`.",
        """
from sklearn.metrics import (
    mean_absolute_error,
    mean_absolute_percentage_error,
    r2_score,
    root_mean_squared_error,
)

def regression_suite(y_true, y_pred) -> dict[str, float]:
    # write your code here
    pass
""",
        """
from sklearn.metrics import (
    mean_absolute_error,
    mean_absolute_percentage_error,
    r2_score,
    root_mean_squared_error,
)

def regression_suite(y_true, y_pred) -> dict[str, float]:
    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(root_mean_squared_error(y_true, y_pred)),
        "mape": float(mean_absolute_percentage_error(y_true, y_pred)),
        "r2": float(r2_score(y_true, y_pred)),
    }
""",
        """
import numpy as np
s = regression_suite([10.0, 20.0, 40.0], [12.0, 18.0, 40.0])
assert np.isclose(s["mae"], 4.0 / 3.0) and s["rmse"] >= s["mae"] and s["r2"] > 0.97
""",
    ),
    # --- Topic 5: Cross-Validation & Tuning (41..50) ---
    _drill(
        41,
        "5-fold StratifiedKFold cross_val_score on a pipeline",
        "Implement `cv_accuracy(X, y, n_splits=5)` returning `(mean_acc, std_acc)` of a scaled `LogisticRegression(max_iter=1000)` evaluated with `StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)`.",
        1,
        "Cross-Validation & Tuning",
        SK_GUIDE,
        "Build `cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)` and run `cross_val_score`.",
        """
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def cv_accuracy(X, y, n_splits: int = 5) -> tuple[float, float]:
    # write your code here
    pass
""",
        """
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def cv_accuracy(X, y, n_splits: int = 5) -> tuple[float, float]:
    pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
    scores = cross_val_score(pipe, X, y, cv=cv, scoring="accuracy")
    return float(scores.mean()), float(scores.std())
""",
        """
from sklearn.datasets import load_wine
X, y = load_wine(return_X_y=True)
mean_a, std_a = cv_accuracy(X, y, n_splits=5)
assert mean_a > 0.95 and 0.0 <= std_a < 0.08
""",
    ),
    _drill(
        42,
        "Entity-isolated GroupKFold cross-validation",
        "Implement `group_cv_r2(X, y, groups, n_splits=4) -> float` evaluating `make_pipeline(StandardScaler(), Ridge())` via `GroupKFold(n_splits=n_splits)`.",
        2,
        "Cross-Validation & Tuning",
        INRIA_MOOC,
        "Pass `cv=GroupKFold(n_splits=n_splits), groups=groups` to `cross_val_score`.",
        """
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def group_cv_r2(X, y, groups, n_splits: int = 4) -> float:
    # write your code here
    pass
""",
        """
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def group_cv_r2(X, y, groups, n_splits: int = 4) -> float:
    pipe = make_pipeline(StandardScaler(), Ridge())
    scores = cross_val_score(pipe, X, y, cv=GroupKFold(n_splits=n_splits), groups=groups, scoring="r2")
    return float(scores.mean())
""",
        """
import numpy as np
rng = np.random.default_rng(0)
X = rng.normal(size=(80, 3))
y = 2.0 * X[:, 0] - X[:, 1] + rng.normal(0, 0.2, size=80)
groups = np.repeat(np.arange(8), 10)
assert group_cv_r2(X, y, groups, n_splits=4) > 0.95
""",
    ),
    _drill(
        43,
        "Chronological TimeSeriesSplit fold sizes",
        "Implement `ts_fold_lengths(n_samples, n_splits=4) -> list[tuple[int, int]]` returning `(len(train_idx), len(val_idx))` for every fold of `TimeSeriesSplit(n_splits=n_splits)`.",
        1,
        "Cross-Validation & Tuning",
        SK_GUIDE,
        "Iterate `for tr, va in TimeSeriesSplit(n_splits=n_splits).split(np.arange(n_samples)):`.",
        """
import numpy as np
from sklearn.model_selection import TimeSeriesSplit

def ts_fold_lengths(n_samples: int, n_splits: int = 4) -> list[tuple[int, int]]:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.model_selection import TimeSeriesSplit

def ts_fold_lengths(n_samples: int, n_splits: int = 4) -> list[tuple[int, int]]:
    tscv = TimeSeriesSplit(n_splits=n_splits)
    return [(len(tr), len(va)) for tr, va in tscv.split(np.arange(n_samples))]
""",
        """
folds = ts_fold_lengths(50, n_splits=4)
assert len(folds) == 4
assert [tr for tr, _ in folds] == sorted([tr for tr, _ in folds])
assert folds[0][0] < folds[-1][0] and all(va == 10 for _, va in folds)
""",
    ),
    _drill(
        44,
        "Multi-metric cross_validate with train scores for overfit inspection",
        "Implement `cv_train_val_report(estimator, X, y, cv=5) -> dict` calling `cross_validate(..., scoring=('r2', 'neg_mean_absolute_error'), return_train_score=True)` and returning mean `train_r2`, `test_r2`, and positive `test_mae`.",
        2,
        "Cross-Validation & Tuning",
        INRIA_MOOC,
        "Remember scikit-learn's `neg_mean_absolute_error` is negated—multiply by `-1` to report positive `test_mae`.",
        """
from sklearn.model_selection import cross_validate

def cv_train_val_report(estimator, X, y, cv: int = 5) -> dict[str, float]:
    # write your code here
    pass
""",
        """
from sklearn.model_selection import cross_validate

def cv_train_val_report(estimator, X, y, cv: int = 5) -> dict[str, float]:
    res = cross_validate(
        estimator,
        X,
        y,
        cv=cv,
        scoring=("r2", "neg_mean_absolute_error"),
        return_train_score=True,
    )
    return {
        "train_r2": float(res["train_r2"].mean()),
        "test_r2": float(res["test_r2"].mean()),
        "test_mae": float(-res["test_neg_mean_absolute_error"].mean()),
    }
""",
        """
from sklearn.datasets import load_diabetes
from sklearn.linear_model import Ridge
X, y = load_diabetes(return_X_y=True)
rep = cv_train_val_report(Ridge(alpha=1.0), X, y, cv=5)
assert rep["train_r2"] > rep["test_r2"] > 0.35 and rep["test_mae"] > 0.0
""",
    ),
    _drill(
        45,
        "Leak-free out-of-fold predictions via cross_val_predict",
        "Implement `oof_probabilities(X, y, n_splits=5) -> np.ndarray` using `cross_val_predict(..., method='predict_proba')[:, 1]` on a scaled `LogisticRegression`.",
        2,
        "Cross-Validation & Tuning",
        SK_GUIDE,
        "Pass `method='predict_proba'` to `cross_val_predict(pipe, X, y, cv=StratifiedKFold(...))` and slice `[:, 1]`.",
        """
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def oof_probabilities(X, y, n_splits: int = 5) -> np.ndarray:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def oof_probabilities(X, y, n_splits: int = 5) -> np.ndarray:
    pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
    return cross_val_predict(pipe, X, y, cv=cv, method="predict_proba")[:, 1]
""",
        """
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import roc_auc_score
X, y = load_breast_cancer(return_X_y=True)
oof = oof_probabilities(X, y, n_splits=5)
assert oof.shape == (len(y),) and roc_auc_score(y, oof) > 0.98
""",
    ),
    _drill(
        46,
        "GridSearchCV over Pipeline parameters with double-underscore syntax",
        "Implement `grid_tune_ridge(X, y, alphas) -> tuple[float, float]` tuning `Pipeline([('scale', StandardScaler()), ('ridge', Ridge())])` over `{'ridge__alpha': alphas}` with 5-fold CV, returning `(best_alpha, best_r2)`.",
        2,
        "Cross-Validation & Tuning",
        SK_GUIDE,
        "Use `param_grid={'ridge__alpha': alphas}` in `GridSearchCV(..., cv=5, scoring='r2')`.",
        """
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def grid_tune_ridge(X, y, alphas: list[float]) -> tuple[float, float]:
    # write your code here
    pass
""",
        """
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def grid_tune_ridge(X, y, alphas: list[float]) -> tuple[float, float]:
    pipe = Pipeline([("scale", StandardScaler()), ("ridge", Ridge())])
    gs = GridSearchCV(pipe, param_grid={"ridge__alpha": alphas}, cv=5, scoring="r2").fit(X, y)
    return float(gs.best_params_["ridge__alpha"]), float(gs.best_score_)
""",
        """
from sklearn.datasets import load_diabetes
X, y = load_diabetes(return_X_y=True)
best_a, best_s = grid_tune_ridge(X, y, [0.01, 1.0, 10.0, 100.0])
assert best_a in (0.01, 1.0, 10.0, 100.0) and best_s > 0.45
""",
    ),
    _drill(
        47,
        "RandomizedSearchCV with continuous scipy.stats.loguniform",
        "Implement `random_tune_logreg(X, y, n_iter=8) -> tuple[float, float]` tuning `clf__C` across `loguniform(1e-2, 1e2)` using `RandomizedSearchCV(..., n_iter=n_iter, cv=4, random_state=42)`.",
        2,
        "Cross-Validation & Tuning",
        INRIA_MOOC,
        "Pass `param_distributions={'clf__C': loguniform(1e-2, 1e2)}` to `RandomizedSearchCV`.",
        """
from scipy.stats import loguniform
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def random_tune_logreg(X, y, n_iter: int = 8) -> tuple[float, float]:
    # write your code here
    pass
""",
        """
from scipy.stats import loguniform
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def random_tune_logreg(X, y, n_iter: int = 8) -> tuple[float, float]:
    pipe = Pipeline([("scale", StandardScaler()), ("clf", LogisticRegression(max_iter=1000))])
    rs = RandomizedSearchCV(
        pipe,
        param_distributions={"clf__C": loguniform(1e-2, 1e2)},
        n_iter=n_iter,
        cv=4,
        random_state=42,
    ).fit(X, y)
    return float(rs.best_params_["clf__C"]), float(rs.best_score_)
""",
        """
from sklearn.datasets import load_wine
X, y = load_wine(return_X_y=True)
best_c, score = random_tune_logreg(X, y, n_iter=8)
assert 1e-2 <= best_c <= 1e2 and score > 0.94
""",
    ),
    _drill(
        48,
        "Sweep one hyperparameter with validation_curve",
        "Implement `tree_depth_val_curve(X, y, depths)` returning `(train_means, val_means)` from `validation_curve(DecisionTreeClassifier(random_state=42), ..., param_name='max_depth', cv=4)`.",
        2,
        "Cross-Validation & Tuning",
        INRIA_MOOC,
        "Call `tr, va = validation_curve(...)` and return `tr.mean(axis=1), va.mean(axis=1)`.",
        """
import numpy as np
from sklearn.model_selection import validation_curve
from sklearn.tree import DecisionTreeClassifier

def tree_depth_val_curve(X, y, depths: list[int]):
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.model_selection import validation_curve
from sklearn.tree import DecisionTreeClassifier

def tree_depth_val_curve(X, y, depths: list[int]):
    tr, va = validation_curve(
        DecisionTreeClassifier(random_state=42),
        X,
        y,
        param_name="max_depth",
        param_range=depths,
        cv=4,
    )
    return tr.mean(axis=1), va.mean(axis=1)
""",
        """
from sklearn.datasets import load_wine
X, y = load_wine(return_X_y=True)
tr_m, va_m = tree_depth_val_curve(X, y, [1, 3, 10])
assert len(tr_m) == 3 and len(va_m) == 3 and tr_m[-1] > 0.99 and va_m[1] > va_m[0]
""",
    ),
    _drill(
        49,
        "Nested Cross-Validation around GridSearchCV",
        "Implement `nested_cv_score(X, y)` wrapping a 3-fold `GridSearchCV` (over `ridge__alpha: [0.1, 1.0, 10.0]`) inside an outer 4-fold `cross_val_score`, returning `float(outer.mean())`.",
        3,
        "Cross-Validation & Tuning",
        INRIA_MOOC,
        "Pass the unfitted `GridSearchCV` object directly as the estimator to `cross_val_score(gs, X, y, cv=4, scoring='r2')`.",
        """
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def nested_cv_score(X, y) -> float:
    # write your code here
    pass
""",
        """
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

def nested_cv_score(X, y) -> float:
    pipe = Pipeline([("s", StandardScaler()), ("ridge", Ridge())])
    gs = GridSearchCV(pipe, param_grid={"ridge__alpha": [0.1, 1.0, 10.0]}, cv=3, scoring="r2")
    outer = cross_val_score(gs, X, y, cv=4, scoring="r2")
    return float(outer.mean())
""",
        """
from sklearn.datasets import load_diabetes
X, y = load_diabetes(return_X_y=True)
assert nested_cv_score(X, y) > 0.45
""",
    ),
    _drill(
        50,
        "Learning curve sample-size efficiency check",
        "Implement `compute_learning_curve(X, y)` running `learning_curve(make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)), X, y, train_sizes=[0.3, 0.6, 1.0], cv=4)` and returning `(sizes, val_means)`.",
        2,
        "Cross-Validation & Tuning",
        INRIA_MOOC,
        "Unpack `sizes, tr, va = learning_curve(...)` and return `(sizes, va.mean(axis=1))`.",
        """
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import learning_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def compute_learning_curve(X, y):
    # write your code here
    pass
""",
        """
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import learning_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def compute_learning_curve(X, y):
    pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    sizes, _, va = learning_curve(pipe, X, y, train_sizes=[0.3, 0.6, 1.0], cv=4)
    return sizes, va.mean(axis=1)
""",
        """
from sklearn.datasets import load_breast_cancer
X, y = load_breast_cancer(return_X_y=True)
sizes, va = compute_learning_curve(X, y)
assert len(sizes) == 3 and sizes[0] < sizes[1] < sizes[2] and va[-1] > 0.95
""",
    ),
    # --- Topic 6: Trees, Ensembles & Unsupervised (51..60) ---
    _drill(
        51,
        "Inspect DecisionTree depth and leaf count under pruning",
        "Implement `pruned_tree_stats(X, y, max_depth=3, min_samples_leaf=5) -> tuple[int, int]` returning `(tree.get_depth(), tree.get_n_leaves())`.",
        1,
        "Trees, Ensembles & Unsupervised",
        SK_GUIDE,
        "Fit `DecisionTreeClassifier(max_depth=max_depth, min_samples_leaf=min_samples_leaf, random_state=42)` and call `.get_depth()` and `.get_n_leaves()`.",
        """
from sklearn.tree import DecisionTreeClassifier

def pruned_tree_stats(X, y, max_depth: int = 3, min_samples_leaf: int = 5) -> tuple[int, int]:
    # write your code here
    pass
""",
        """
from sklearn.tree import DecisionTreeClassifier

def pruned_tree_stats(X, y, max_depth: int = 3, min_samples_leaf: int = 5) -> tuple[int, int]:
    clf = DecisionTreeClassifier(
        max_depth=max_depth, min_samples_leaf=min_samples_leaf, random_state=42
    ).fit(X, y)
    return int(clf.get_depth()), int(clf.get_n_leaves())
""",
        """
from sklearn.datasets import load_wine
X, y = load_wine(return_X_y=True)
d, leaves = pruned_tree_stats(X, y, max_depth=3, min_samples_leaf=5)
assert 1 <= d <= 3 and 2 <= leaves <= 8
""",
    ),
    _drill(
        52,
        "RandomForestClassifier with Out-of-Bag (OOB) validation score",
        "Implement `rf_with_oob(X, y, n_estimators=80) -> float` fitting `RandomForestClassifier(n_estimators=n_estimators, oob_score=True, random_state=42)` and returning `float(rf.oob_score_)`.",
        1,
        "Trees, Ensembles & Unsupervised",
        INRIA_MOOC,
        "Set `oob_score=True` and read `rf.oob_score_` after `.fit(X, y)`.",
        """
from sklearn.ensemble import RandomForestClassifier

def rf_with_oob(X, y, n_estimators: int = 80) -> float:
    # write your code here
    pass
""",
        """
from sklearn.ensemble import RandomForestClassifier

def rf_with_oob(X, y, n_estimators: int = 80) -> float:
    rf = RandomForestClassifier(n_estimators=n_estimators, oob_score=True, random_state=42).fit(X, y)
    return float(rf.oob_score_)
""",
        """
from sklearn.datasets import load_wine
X, y = load_wine(return_X_y=True)
assert rf_with_oob(X, y, n_estimators=80) > 0.93
""",
    ),
    _drill(
        53,
        "Bagging variance reduction over an unstable decision tree",
        "Implement `bagging_vs_tree(X_train, X_test, y_train, y_test)` returning `(tree_r2, bag_r2)` comparing a single `DecisionTreeRegressor(random_state=42)` vs `BaggingRegressor(n_estimators=40, random_state=42)`.",
        2,
        "Trees, Ensembles & Unsupervised",
        INRIA_MOOC,
        "Fit `DecisionTreeRegressor(random_state=42)` and `BaggingRegressor(n_estimators=40, random_state=42)` and return their `.score(X_test, y_test)`.",
        """
from sklearn.ensemble import BaggingRegressor
from sklearn.tree import DecisionTreeRegressor

def bagging_vs_tree(X_train, X_test, y_train, y_test) -> tuple[float, float]:
    # write your code here
    pass
""",
        """
from sklearn.ensemble import BaggingRegressor
from sklearn.tree import DecisionTreeRegressor

def bagging_vs_tree(X_train, X_test, y_train, y_test) -> tuple[float, float]:
    tree = DecisionTreeRegressor(random_state=42).fit(X_train, y_train)
    bag = BaggingRegressor(n_estimators=40, random_state=42).fit(X_train, y_train)
    return float(tree.score(X_test, y_test)), float(bag.score(X_test, y_test))
""",
        """
from sklearn.datasets import load_diabetes
from sklearn.model_selection import train_test_split
X, y = load_diabetes(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42)
t_r2, b_r2 = bagging_vs_tree(X_tr, X_te, y_tr, y_te)
assert b_r2 > t_r2
""",
    ),
    _drill(
        54,
        "HistGradientBoostingClassifier natively handling NaNs",
        "Implement `fit_hgb_with_nans(X_train, y_train, X_test)` fitting `HistGradientBoostingClassifier(max_iter=80, random_state=42)` directly on arrays containing `np.nan` and returning predictions on `X_test`.",
        2,
        "Trees, Ensembles & Unsupervised",
        SK_GUIDE,
        "Pass `X_train` directly to `HistGradientBoostingClassifier(max_iter=80, random_state=42).fit(X_train, y_train)`—no imputer needed!",
        """
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

def fit_hgb_with_nans(X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray) -> np.ndarray:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

def fit_hgb_with_nans(X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray) -> np.ndarray:
    clf = HistGradientBoostingClassifier(max_iter=80, random_state=42).fit(X_train, y_train)
    return clf.predict(X_test)
""",
        """
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
X, y = load_breast_cancer(return_X_y=True)
X = X.copy()
rng = np.random.default_rng(0)
X[rng.random(X.shape) < 0.08] = np.nan
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y, random_state=42)
preds = fit_hgb_with_nans(X_tr, y_tr, X_te)
assert (preds == y_te).mean() > 0.92
""",
    ),
    _drill(
        55,
        "HistGradientBoostingRegressor with early_stopping=True",
        "Implement `fit_hgb_early_stop(X, y)` fitting `HistGradientBoostingRegressor(max_iter=400, early_stopping=True, n_iter_no_change=10, random_state=42)` and returning `(model, int(model.n_iter_))`.",
        2,
        "Trees, Ensembles & Unsupervised",
        INRIA_MOOC,
        "Inspect `model.n_iter_` after fitting with `early_stopping=True`.",
        """
from sklearn.ensemble import HistGradientBoostingRegressor

def fit_hgb_early_stop(X, y):
    # write your code here
    pass
""",
        """
from sklearn.ensemble import HistGradientBoostingRegressor

def fit_hgb_early_stop(X, y):
    m = HistGradientBoostingRegressor(
        max_iter=400, early_stopping=True, n_iter_no_change=10, random_state=42
    ).fit(X, y)
    return m, int(m.n_iter_)
""",
        """
from sklearn.datasets import load_diabetes
X, y = load_diabetes(return_X_y=True)
m, n_it = fit_hgb_early_stop(X, y)
assert 1 < n_it < 400 and m.score(X, y) > 0.50
""",
    ),
    _drill(
        56,
        "Rank features honestly via held-out permutation_importance",
        "Implement `top_k_permutation_features(model, X_test, y_test, feature_names, k=2) -> list[str]` returning the top `k` feature names ordered by `permutation_importance(..., n_repeats=10, random_state=42).importances_mean` descending.",
        2,
        "Trees, Ensembles & Unsupervised",
        SK_GUIDE,
        "Sort `zip(feature_names, perm.importances_mean)` descending by mean importance and return the top `k` names.",
        """
from sklearn.inspection import permutation_importance

def top_k_permutation_features(model, X_test, y_test, feature_names: list[str], k: int = 2) -> list[str]:
    # write your code here
    pass
""",
        """
from sklearn.inspection import permutation_importance

def top_k_permutation_features(model, X_test, y_test, feature_names: list[str], k: int = 2) -> list[str]:
    perm = permutation_importance(model, X_test, y_test, n_repeats=10, random_state=42)
    ranked = sorted(zip(feature_names, perm.importances_mean), key=lambda kv: kv[1], reverse=True)
    return [name for name, _ in ranked[:k]]
""",
        """
import numpy as np
from sklearn.ensemble import RandomForestClassifier
rng = np.random.default_rng(1)
X = rng.normal(size=(240, 4))
y = ((X[:, 0] + X[:, 2]) > 0).astype(int)
rf = RandomForestClassifier(n_estimators=60, random_state=42).fit(X[:160], y[:160])
top2 = top_k_permutation_features(rf, X[160:], y[160:], ["f0", "noise1", "f2", "noise3"], k=2)
assert set(top2) == {"f0", "f2"}
""",
    ),
    _drill(
        57,
        "Soft-voting VotingClassifier combining diverse model families",
        "Implement `build_soft_voter()` combining scaled `LogisticRegression(max_iter=1000)` and `RandomForestClassifier(n_estimators=50, random_state=42)` in a `VotingClassifier(voting='soft')`.",
        2,
        "Trees, Ensembles & Unsupervised",
        SK_GUIDE,
        "Pass `estimators=[('lr', make_pipeline(...)), ('rf', RandomForestClassifier(...))], voting='soft'`.",
        """
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def build_soft_voter() -> VotingClassifier:
    # write your code here
    pass
""",
        """
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def build_soft_voter() -> VotingClassifier:
    return VotingClassifier(
        estimators=[
            ("lr", make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))),
            ("rf", RandomForestClassifier(n_estimators=50, random_state=42)),
        ],
        voting="soft",
    )
""",
        """
from sklearn.datasets import load_wine
X, y = load_wine(return_X_y=True)
vc = build_soft_voter().fit(X, y)
assert vc.voting == "soft" and vc.score(X, y) > 0.98 and vc.predict_proba(X[:3]).shape == (3, 3)
""",
    ),
    _drill(
        58,
        "Select minimum PCA components retaining >= 95% variance",
        "Implement `pca_retain_variance(X, threshold=0.95) -> tuple[np.ndarray, int]` scaling `X` with `StandardScaler()` then fitting `PCA(n_components=threshold)` and returning `(X_pca, n_components_)`.",
        1,
        "Trees, Ensembles & Unsupervised",
        SK_GUIDE,
        "Pass float `n_components=threshold` to `PCA`, fit on standardized `X`, and return `(X_pca, int(pca.n_components_))`.",
        """
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

def pca_retain_variance(X: np.ndarray, threshold: float = 0.95) -> tuple[np.ndarray, int]:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

def pca_retain_variance(X: np.ndarray, threshold: float = 0.95) -> tuple[np.ndarray, int]:
    Xs = StandardScaler().fit_transform(X)
    pca = PCA(n_components=threshold)
    Z = pca.fit_transform(Xs)
    return Z, int(pca.n_components_)
""",
        """
from sklearn.datasets import load_wine
X, _ = load_wine(return_X_y=True)
Z, k = pca_retain_variance(X, threshold=0.95)
assert Z.shape == (len(X), k) and 8 <= k <= 11
""",
    ),
    _drill(
        59,
        "Pick best KMeans cluster count k via silhouette_score",
        "Implement `pick_best_kmeans_k(X, k_range) -> tuple[int, dict[int, float]]` scaling `X`, fitting `KMeans(n_clusters=k, n_init=10, random_state=42)` for each `k`, and returning `(best_k, scores_by_k)`.",
        2,
        "Trees, Ensembles & Unsupervised",
        SK_GUIDE,
        "Compute `silhouette_score(Xs, labels)` per `k` and return `max(scores, key=scores.get)`.",
        """
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

def pick_best_kmeans_k(X: np.ndarray, k_range: list[int]) -> tuple[int, dict[int, float]]:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

def pick_best_kmeans_k(X: np.ndarray, k_range: list[int]) -> tuple[int, dict[int, float]]:
    Xs = StandardScaler().fit_transform(X)
    scores = {}
    for k in k_range:
        labels = KMeans(n_clusters=k, n_init=10, random_state=42).fit_predict(Xs)
        scores[int(k)] = float(silhouette_score(Xs, labels))
    best_k = max(scores, key=scores.get)
    return int(best_k), scores
""",
        """
from sklearn.datasets import make_blobs
X, _ = make_blobs(n_samples=180, centers=4, cluster_std=0.6, random_state=42)
best_k, scores = pick_best_kmeans_k(X, [2, 3, 4, 5])
assert best_k == 4 and scores[4] > 0.65
""",
    ),
    _drill(
        60,
        "Count density clusters and noise outliers from DBSCAN",
        "Implement `dbscan_summary(X, eps=0.5, min_samples=5) -> dict` scaling `X`, fitting `DBSCAN`, and returning `{'n_clusters': int, 'n_noise': int, 'labels': np.ndarray}` (excluding `-1` from `n_clusters`).",
        2,
        "Trees, Ensembles & Unsupervised",
        SK_GUIDE,
        "Noise points have label `-1`; `n_clusters = len(set(labels) - {-1})` and `n_noise = int((labels == -1).sum())`.",
        """
import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler

def dbscan_summary(X: np.ndarray, eps: float = 0.5, min_samples: int = 5) -> dict:
    # write your code here
    pass
""",
        """
import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler

def dbscan_summary(X: np.ndarray, eps: float = 0.5, min_samples: int = 5) -> dict:
    Xs = StandardScaler().fit_transform(X)
    labels = DBSCAN(eps=eps, min_samples=min_samples).fit_predict(Xs)
    n_clusters = len(set(int(v) for v in labels) - {-1})
    n_noise = int(np.sum(labels == -1))
    return {"n_clusters": n_clusters, "n_noise": n_noise, "labels": labels}
""",
        """
import numpy as np
from sklearn.datasets import make_blobs
X, _ = make_blobs(n_samples=120, centers=2, cluster_std=0.4, random_state=7)
X = np.vstack([X, np.array([[25.0, 25.0], [-25.0, -25.0]])])  # 2 clear outliers
res = dbscan_summary(X, eps=0.35, min_samples=5)
assert res["n_clusters"] == 2 and res["n_noise"] == 2
""",
    ),
]


def main() -> None:
    assert len(SKLEARN_DRILLS) == 60
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps({"drills": SKLEARN_DRILLS}, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(SKLEARN_DRILLS)} Scikit-learn drills to {OUT_PATH}")


if __name__ == "__main__":
    main()
