"""Verified source identifiers and APA 7 reference components.

Known legacy fingerprints are migration records, not defaults for new models.
New model metadata may declare training_source_keys from this catalog.
"""
from dataclasses import dataclass
from xml.sax.saxutils import escape, quoteattr


@dataclass(frozen=True)
class Reference:
    author: str
    year: str
    title: str
    url: str
    description: str = ""
    publisher: str = ""
    journal: str = ""
    volume: str = ""
    issue: str = ""
    pages: str = ""
    short_author: str = ""

    def citation(self):
        return f"{self.short_author or self.author}, {self.year}"

    def markup(self):
        start = f"{escape(self.author)}. ({escape(self.year)}). "
        if self.journal:
            body = (f"{escape(self.title)}. <i>{escape(self.journal)}, {escape(self.volume)}</i>"
                    f"({escape(self.issue)}), {escape(self.pages)}.")
        else:
            body = f"<i>{escape(self.title)}</i>"
            if self.description:
                body += f" [{escape(self.description)}]"
            body += "."
            if self.publisher:
                body += f" {escape(self.publisher)}."
        return start + body + f" <link href={quoteattr(self.url)}>{escape(self.url)}</link>"


CATALOG = {
    "mamani_article": Reference(
        "Mamani, M., Wörner, G., & Sempere, T.", "2010",
        "Geochemical variations in igneous rocks of the Central Andean orocline (13°S to 18°S): Tracing crustal thickening and magma generation through time and space",
        "https://doi.org/10.1130/B26538.1", journal="GSA Bulletin", volume="122", issue="1–2", pages="162–182", short_author="Mamani et al."),
    "mamani09_public_mirror": Reference(
        "inshatazeen", "s. f.", "Mamani09_Table_DR2 (1).csv",
        "https://github.com/inshatazeen/Machine-learning-Rocks-Categorisation",
        "Conjunto de datos", "GitHub"),
    "georoc_andean_arc": Reference(
        "DIGIS Team", "2026", "GEOROC compilation: Convergent margins",
        "https://doi.org/10.25625/PVFZCE", "Conjunto de datos", "GRO.data"),
    "sentinel2": Reference(
        "European Space Agency", "s. f.", "Sentinel-2 data products",
        "https://sentinels.copernicus.eu/sentinel-data-access/sentinel-products/sentinel-2-data-products"),
    "earth_search": Reference(
        "Element 84", "s. f.", "Sentinel-2 Cloud-Optimized GeoTIFFs",
        "https://registry.opendata.aws/sentinel-2-l2a-cogs/", "Conjunto de datos", "Registry of Open Data on AWS"),
    "castro_article": Reference(
        "Castro, A., Rodriguez, C., Fernández, C., Aragón, E., Pereira, M. F., & Molina, J. F.", "2021",
        "Secular variations of magma source compositions in the North Patagonian batholith from the Jurassic to Tertiary: Was mélange melting involved?",
        "https://doi.org/10.1130/GES02338.1", journal="Geosphere", volume="17", issue="3", pages="766–785", short_author="Castro et al."),
}

# The two legacy dataset fingerprints were verified against the final training
# manifests and source membership tables. Do not infer the sources of other runs.
VERIFIED_TRAINING = {
    ("model_1", "94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94"):
        ("mamani09_public_mirror", "georoc_andean_arc"),
    ("model_2", "e3b32011311df9ea6d7aad3dc1c76f0a4928f29ff6a168cae235977345b6162e"):
        ("mamani09_public_mirror", "georoc_andean_arc", "sentinel2", "earth_search"),
}
SOURCE_REFERENCES = {
    "mamani09_public_mirror": ("mamani_article", "mamani09_public_mirror"),
    "georoc_andean_arc": ("georoc_andean_arc",),
    "georoc_andean_202609": ("georoc_andean_arc",),
    "sentinel2": ("sentinel2", "earth_search"),
    "earth_search": ("earth_search",),
}


def training_references(group, identity):
    keys = identity.get("training_source_keys")
    if not isinstance(keys, (tuple, list)) or not keys:
        keys = VERIFIED_TRAINING.get((group, identity.get("dataset_sha256")), ())
    refs = []
    for key in keys:
        if not isinstance(key, str):
            continue
        for ref in SOURCE_REFERENCES.get(key, (key,)):
            if ref in CATALOG and CATALOG[ref] not in refs:
                refs.append(CATALOG[ref])
    return refs
