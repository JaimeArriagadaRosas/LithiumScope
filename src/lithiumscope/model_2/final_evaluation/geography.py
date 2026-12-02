"""The existing nearest eligible TRAIN reference, usable at georeferenced inference."""
import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree

from lithiumscope.core.scientific.evaluation.spatial_audit import geographic_coordinates,EARTH_RADIUS_M

COORDINATES=("latitude","longitude")


class GeographicReference:
    def fit(self,coordinates,labels):
        coords=geographic_coordinates(coordinates)
        y=np.asarray(labels)
        if y.shape!=(len(coords),) or set(y)!={0,1}:
            raise ValueError("Geographic reference requires aligned binary TRAIN labels")
        self.tree_=BallTree(coords,metric="haversine")
        self.labels_=y.astype(int).copy()
        return self

    def score(self,coordinates):
        coords=geographic_coordinates(coordinates)
        nearest,_=self.tree_.query(coords,k=1)
        ties=self.tree_.query_radius(coords,r=nearest[:,0]+1e-12)
        return np.asarray([self.labels_[indices].mean() for indices in ties],float),nearest[:,0]*EARTH_RADIUS_M


def geo_inner_oof(manifest,inner):
    """For each archived inner split use ONLY its complementary eligible TRAIN rows."""
    ordered=inner.sort_values("row_index").reset_index(drop=True)
    scores=np.full(len(ordered),np.nan)
    distance=np.full(len(ordered),np.nan)
    for fold in sorted(ordered.inner_fold.unique()):
        valid=ordered.inner_fold.eq(fold).to_numpy()
        train=ordered.loc[~valid]
        test=ordered.loc[valid]
        if set(train.group.astype(str))&set(test.group.astype(str)):
            raise ValueError("Geographic inner fold leaks spatial group")
        estimator=GeographicReference().fit(manifest.iloc[train.row_index],train.y_true)
        scores[valid],distance[valid]=estimator.score(manifest.iloc[test.row_index])
    if not np.isfinite(scores).all() or not np.isfinite(distance).all():
        raise ValueError("Geographic inner OOF incomplete")
    return ordered.assign(geographic_score=scores,nearest_train_m=distance)


def append_coordinates(x,coordinates):
    if len(x)!=len(coordinates) or any(c in x for c in COORDINATES):
        raise ValueError("Spectral/coordinate input identity differs")
    coords=coordinates.loc[:,list(COORDINATES)].copy()
    geographic_coordinates(coords)
    coords.index=x.index
    return pd.concat([x,coords],axis=1)
