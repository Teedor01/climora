"""Candidates, one binary classifier per label. Order is simplest first."""
import numpy as np
from catboost import CatBoostClassifier
from lightgbm import LGBMClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CANDIDATES = ["logistic_regression", "catboost", "lightgbm"]


def build(name, seed):
    if name == "logistic_regression":
        return make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
    if name == "catboost":
        return CatBoostClassifier(iterations=200, depth=4, learning_rate=0.05,
                                  random_seed=seed, verbose=False, allow_writing_files=False,
                                  thread_count=1)
    if name == "lightgbm":
        return LGBMClassifier(n_estimators=200, num_leaves=15, learning_rate=0.05,
                              min_child_samples=5, random_state=seed, n_jobs=1, verbose=-1)
    raise ValueError(name)


def scores(estimators, matrix):
    """One column of positive-class scores per label."""
    return np.column_stack([e.predict_proba(matrix)[:, 1] for e in estimators])
