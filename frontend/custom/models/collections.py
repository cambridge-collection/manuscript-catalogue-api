import json
import logging
import urllib.parse

from fastapi import APIRouter, Query, Request

import frontend.lib.utils as utils
from frontend.custom.query import translate_params

logger = logging.getLogger("gunicorn.error")

router = APIRouter()


@router.get("/collections")
async def get_collections(
    q: list[str] = Query(default=None),
    fq: list[str] = Query(default=None),
    sort: str | None = None,
    page: str | None = None,
    rows: int | None = None,
):
    q_final = " AND ".join(q) if hasattr(q, "__iter__") else q
    rows_final = rows if rows in [8, 20] else 20

    params = {"q": q_final, "fq": fq, "sort": sort, "page": page, "rows": rows_final}
    return await utils.get_request("collections", **translate_params(**params))


@router.put("/collection")
async def update_collection(request: Request):
    data = await request.body()

    json_dict = json.loads(data)
    if json_dict["name"]:
        url_slug = json_dict["name"]["url-slug"]
        logger.info("Indexing %s", url_slug)
        status_code = await utils.put_item(
            "collection", data, {"f": ["$FQN:/**", "id:/name/url-slug"]}
        )
    else:
        logger.info("ERROR: Collection JSON does not seem to conform to expectations")
        status_code = utils.INTERNAL_ERROR_STATUS_CODE
    return status_code


@router.delete("/collection/{file_id}")
async def delete_collection(file_id: str):
    return await utils.delete_resource(
        "collection", f'id:"{urllib.parse.unquote_plus(file_id)}"'
    )
