import os

ORIGINS = [
    "https://mscat-medieval-production.medieval.lib.cam.ac.uk",
    "https://medieval.lib.cam.ac.uk",
]

if os.getenv("CORS_ALLOW_LOCALHOST", "").lower() == "true":
    ORIGINS.append("http://localhost:5173")

CORE_MAP = {
    # resource name -> solr core name
    "item": "mscat",
    "collection": "collection",
}

ALLOWED_FACETS = [
    "author_sm",
    "editor_sm",
    "lang_sm",
    "ms_date_sm",
    "ms_datecert_s",
    "ms_origin_sm",
    "wk_subjects_sm",
    "ms_materials_sm",
    "ms_decotype_sm",
    "ms_music_b",
    "ms_bindingdate_sm",
    "ms_digitized_s",
    "ms_repository_s",
    "ms_collection_s",
    "institution_sm",
    "roles_sm",
    "facet-title-initial",
]

ALLOWED_FILTERS = ALLOWED_FACETS + ["type"]
