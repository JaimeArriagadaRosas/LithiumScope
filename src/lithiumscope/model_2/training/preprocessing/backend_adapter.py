"""Expose CatBoost's classifier through sklearn's versioned estimator contract."""
import numpy as np
from sklearn.base import BaseEstimator,ClassifierMixin,clone
from sklearn.utils.validation import check_is_fitted


class CatBoostAdapter(ClassifierMixin,BaseEstimator):
    def __init__(self,estimator):
        self.estimator=estimator

    def fit(self,X,y,sample_weight=None):
        self.estimator_=clone(self.estimator)
        self.estimator_.fit(X,y,sample_weight=sample_weight)
        self.classes_=np.asarray(self.estimator_.classes_)
        self.n_features_in_=X.shape[1]
        return self

    def predict(self,X):
        check_is_fitted(self,"estimator_")
        return np.asarray(self.estimator_.predict(X)).reshape(-1)

    def predict_proba(self,X):
        check_is_fitted(self,"estimator_")
        return np.asarray(self.estimator_.predict_proba(X),float)

    @property
    def feature_importances_(self):
        return self.estimator_.feature_importances_
