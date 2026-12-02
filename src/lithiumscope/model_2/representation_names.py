"""Human-readable scientific names, separate from immutable compatibility IDs."""
NAMES={
    "v3_126":"Descriptores espectrales multibanda (126)",
    "v4":"Descriptores espectrales multibanda y red-edge (170)",
    "v4_deduplicated":"Descriptores espectrales multibanda y red-edge sin redundancias (164)",
    "kbest48":"Selección espectral por información mutua (hasta 48)",
    "historical_126_plus_real_S2_rededge_44":"Descriptores espectrales multibanda y red-edge (170)",
    "legacy_DN_median_126":"Descriptores espectrales multibanda (126)",
    "legacy":"Representación espectral histórica",
}


def spectral_name(identity):
    return NAMES.get(identity,str(identity))


def population_name(identity):
    return {"reference":"Referencia sin ponderación","site_group_weighted":"Ponderación por sitio y grupo"}.get(identity,str(identity))
