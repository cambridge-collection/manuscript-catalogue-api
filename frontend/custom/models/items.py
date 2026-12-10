import json
import logging
import urllib.parse
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request

import frontend.lib.utils as utils
from frontend.custom.config import ALLOWED_FILTERS
from frontend.custom.query import translate_params

logger = logging.getLogger("gunicorn.error")

router = APIRouter()


@router.get("/items")
async def get_items(
    request: Request,
    sort: str | None = None,
    page: int | None = 1,
    rows: int | None = None,
    keyword: list[str] = Query(default=[]),
    ms_title_t: list[str] = Query(default=[]),
    name_t: list[str] = Query(default=[]),
    author_sm: Annotated[list[str] | None, Query()] = None,
    editor_sm: Annotated[list[str] | None, Query()] = None,
    lang_sm: Annotated[list[str] | None, Query()] = None,
    ms_date_sm: Annotated[list[str] | None, Query()] = None,
    ms_datecert_s: Annotated[list[str] | None, Query()] = None,
    ms_origin_sm: Annotated[list[str] | None, Query()] = None,
    wk_subjects_sm: Annotated[list[str] | None, Query()] = None,
    ms_materials_sm: Annotated[list[str] | None, Query()] = None,
    ms_decotype_sm: Annotated[list[str] | None, Query()] = None,
    ms_music_b: Annotated[list[str] | None, Query()] = None,
    ms_bindingdate_sm: Annotated[list[str] | None, Query()] = None,
    ms_digitized_s: Annotated[list[str] | None, Query()] = None,
    ms_repository_s: Annotated[list[str] | None, Query()] = None,
    ms_collection_s: Annotated[list[str] | None, Query()] = None,
    institution_sm: Annotated[list[str] | None, Query()] = None,
    roles_sm: Annotated[list[str] | None, Query()] = None,
    facet_title_initial: Annotated[
        list[str] | None, Query(alias="facet-title-initial")
    ] = None,
    record_type: Annotated[list[str] | None, Query(alias="type")] = None,
    facet_searchable: Annotated[list[str] | None, Query()] = None,
):
    facets = {}
    for x in filter(lambda x: x in ALLOWED_FILTERS, request.query_params.keys()):
        facets[x] = request.query_params.getlist(x)
    rows = rows if rows in [0, 8, 20] else 20
    params = {
        "sort": sort,
        "page": page,
        "rows": rows,
        "keyword": request.query_params.getlist("keyword"),
        "ms_title_t": request.query_params.getlist("ms_title_t"),
        "name_t": request.query_params.getlist("name_t"),
    }
    return await utils.get_request("items", **translate_params(**params, **facets))


@router.get("/summary")
async def get_summary(q: list[str] = Query(default=None), fq: str | None = None):
    q_final = " AND ".join(q) if hasattr(q, "__iter__") else q

    params = {"q": q_final, "fq": fq}

    r = await utils.get_request("items", **translate_params(**params))

    # Only the responseHeader, facet_counts and highlighting are useful to the summary view
    del r["response"]["docs"]
    return r


# All destructive requests (post, put, delete) will be in a separate API
# that's kept in a private subnet. All access to them would be limited to
# the services that require them (CUDL Indexer - for post, SNS Message on
# deletion of a TEI file in cudl-source-data).
@router.put("/item")
async def update_item(request: Request):
    data = await request.body()

    try:
        json_dict = json.loads(data)
    except ValueError:
        json_dict = None
    if isinstance(json_dict, dict) and json_dict.get("id"):
        logger.info("Indexing %s", json_dict["id"])
        status_code = await utils.put_item("item", data, {})
    else:
        detail = "Invalid item JSON: expected an object with an id"
        logger.error(detail)
        raise HTTPException(status_code=400, detail=detail)
    return status_code


@router.delete("/item/{file_id}")
async def delete_item(file_id: str):
    return await utils.delete_resource(
        "item", f'id:"{urllib.parse.unquote_plus(file_id)}"'
    )
