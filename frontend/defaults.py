import logging
import os

import httpx

import frontend.custom.implementation as implementation

logger = logging.getLogger("gunicorn.error")

SOLR_HOST = os.getenv("SOLR_HOST")
if not SOLR_HOST:
    raise OSError("ERROR: SOLR_HOST environment variable not set")
SOLR_PORT = os.getenv("SOLR_PORT")
if not SOLR_PORT:
    raise OSError("ERROR: SOLR_PORT environment variable not set")

SOLR_URL = f"http://{SOLR_HOST}:{SOLR_PORT}"

INTERNAL_ERROR_STATUS_CODE = 500

SOLR_SEARCH_TIMEOUT = httpx.Timeout(15, connect=5)
