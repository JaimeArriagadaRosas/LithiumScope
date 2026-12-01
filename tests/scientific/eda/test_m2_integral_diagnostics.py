import numpy as np
import pandas as pd

from lithiumscope.model_2.eda.population import identity_profiles, target_profiles
from lithiumscope.model_2.eda.spectral_review import quality_review
from lithiumscope.experiments.data_lab.source_studies.m2_intake import screen


def test_identical_spectra_contradictions_are_not_deleted():
    frame=pd.DataFrame({"Li_icpms":[10.,35.,20.],"spatial_group":["a","a","b"],
                        "f":[1.,1.,2.],"image_sha256":["x","x","y"]})
    out=identity_profiles(frame,["f"],"Li_icpms","spatial_group",None)
    assert len(out["sample_identity"])==3
    assert out["identity_conflicts"].fixed_conflicting.sum()==2
    assert len(target_profiles(frame,"Li_icpms","spatial_group")["label_sensitivity"])>=7


def test_candidate_screen_does_not_admit_brine_or_near_site():
    base=pd.DataFrame({"Latitude":[-30.,-20.],"Longitude":[-70.,-65.],"Li_icpms":[10.,40.]})
    raw=pd.DataFrame({"Latitude":[-25.,-25.,-30.,-35.],"Longitude":[-67.,-67.,-70.,-67.],
                      "Li_icpms":[50.,50.,10.,20.],"material":["granite","brine","granite","granite"]})
    table=screen(raw,base,source_key="test")
    assert table.status.tolist()==["provenance_surface_accuracy_review","incompatible_material",
                                   "historical_site_overlap_review","geographic_transfer_review"]
    assert table.potential_image_site.tolist()==[True,False,False,False]
    assert not table.admitted.any()
    assert bool(table.iloc[0].outside_historical_li_range)


def test_quality_diagnostic_preserves_all_rows():
    frame=pd.DataFrame({"Li_icpms":[10.,30.],"sixband_joint_valid_fraction":[.4,1.],
                        "train_eligible":[False,True]})
    table=quality_review(frame,"Li_icpms")
    assert len(table["patch_recovery_review"])==2
    assert table["qa_sensitivity"].loc[table["qa_sensitivity"].cutoff.eq(.95),"meeting"].iloc[0]==1


def test_real_patch_pilot_rejects_invalid_rededge(tmp_path):
    from lithiumscope.experiments.data_lab.source_studies.m2_patch_pilot import BANDS, inspect_patch

    scene={"id":"example","assets":{b:{"href":b,"raster:bands":[{"scale":.0001,"offset":0.}]}
           for b in BANDS}}
    scene["assets"]["scl"]={"href":"scl"}
    def read(href,*args,**kwargs):
        if href=="scl":
            return np.full((32,32),5.)
        return np.full((32,32),np.nan if href=="rededge1" else 1.)
    out=inspect_patch(scene,-25.,-67.,tmp_path,reader=read)
    assert out["patch_quality_verified"]
    assert not out["patch_qa_pass"]
    assert out["ten_band_joint_valid"]==0
    assert not out["field_rock_exposure_certified"]
    assert inspect_patch(scene,-25.,-67.,tmp_path,reader=read)==out
