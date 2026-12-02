"""Direct regularized chemical regression, not a correction of tree outputs."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from lithiumscope.model_1.training.preprocessing.tabular import OXIDES, TRACE_ELEMENTS

from lithiumscope.model_1.fine_tuning.configuration.contracts import EFFECTIVE_CONFIG

CHEMICAL_COLUMNS = tuple(OXIDES + TRACE_ELEMENTS)
ALPHAS = tuple(float(v) for v in EFFECTIVE_CONFIG["extrapolation"]["alphas"])
TARGETS = tuple(EFFECTIVE_CONFIG["extrapolation"]["targets"])
PROFILES = tuple((target, alpha) for target in TARGETS for alpha in ALPHAS)


def chemical_matrix(x):
    if not x.index.is_unique or not x.columns.is_unique or not set(CHEMICAL_COLUMNS) <= set(x.columns):
        raise ValueError("Canonical chemical predictors required")
    matrix = x.loc[:, list(CHEMICAL_COLUMNS)].apply(pd.to_numeric, errors="raise").astype(float)
    if np.isinf(matrix.to_numpy()).any():
        raise ValueError("Infinite chemical predictor")
    return matrix


@dataclass(frozen=True)
class ChemicalRidge:
    estimator: Pipeline
    target: str
    columns: tuple
    lower: pd.Series
    upper: pd.Series
    train_max: float

    def predict_with_evidence(self, x):
        raw = chemical_matrix(x)
        matrix = raw.loc[:, list(self.columns)]
        latent = np.asarray(self.estimator.predict(matrix), dtype=float)
        if latent.shape != (len(matrix),) or not np.isfinite(latent).all():
            raise ValueError("Nonfinite chemical prediction")
        negative = latent < 0
        with np.errstate(over="raise", invalid="raise"):
            prediction = np.expm1(np.maximum(latent, 0.)) if self.target == "log1p" else np.maximum(latent, 0.)
        if not np.isfinite(prediction).all():
            raise ValueError("Nonfinite decoded chemical prediction")
        outside = matrix.lt(self.lower) | matrix.gt(self.upper)
        evidence = pd.DataFrame({
            "observed_chemistry": raw.notna().sum(axis=1),
            "observed_fitted_chemistry": matrix.notna().sum(axis=1),
            "outside_train_feature_ranges": outside.sum(axis=1),
            "above_train_target_max": prediction > self.train_max,
            "negative_projection": negative,
            "train_target_max_ppm": self.train_max,
        }, index=x.index)
        return prediction, evidence

    def predict(self, x):
        return self.predict_with_evidence(x)[0]


def fit_chemical_ridge(x, y, target, alpha):
    if (target, alpha) not in PROFILES:
        raise ValueError("Undeclared chemical Ridge profile")
    if not x.index.equals(y.index):
        raise ValueError("Misaligned chemical TRAIN targets")
    values = y.to_numpy(dtype=float)
    if values.ndim != 1 or not len(values) or not np.isfinite(values).all() or (values < 0).any():
        raise ValueError("Invalid chemical TRAIN targets")
    raw = chemical_matrix(x)
    # All-missing or constant TRAIN predictors carry no estimated slope.
    columns = tuple(c for c in CHEMICAL_COLUMNS if raw[c].nunique(dropna=True) > 1)
    if not columns:
        raise ValueError("No varying chemical TRAIN predictors")
    matrix = raw.loc[:, list(columns)]
    model = Pipeline([
        ("impute", SimpleImputer(strategy="median", add_indicator=True)),
        ("scale", StandardScaler()),
        ("ridge", Ridge(alpha=alpha)),
    ])
    from lithiumscope.resources.manager import estimator_thread_scope
    with estimator_thread_scope():
        model.fit(matrix, np.log1p(values) if target == "log1p" else values)
    return ChemicalRidge(model, target, columns, matrix.min(), matrix.max(), float(values.max()))
