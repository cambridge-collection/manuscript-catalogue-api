from typing import Any

import httpx
from fastapi import HTTPException

from frontend.defaults import *


def stringify(p: Any) -> str:
    if isinstance(p, list):
        return " ".join(map(str, p))
    return str(p)


def listify(p: Any) -> list[Any]:
    return p if isinstance(p, list) else [p]


def http_exception_from_request_error(e: httpx.HTTPError) -> HTTPException:
    response = getattr(e, "response", None)
    if response is None:
        status_code = 504 if isinstance(e, httpx.TimeoutException) else 502
        return HTTPException(
            status_code=status_code, detail=str(e).split(":")[-1] or type(e).__name__
        )
    try:
        results = response.json()
    except ValueError:
        results = {}
    status_code = (
        results.get("responseHeader", {}).get("status") or response.status_code
    )
    detail = results.get("error", {}).get("msg") or response.reason_phrase or str(e)
    return HTTPException(status_code=status_code, detail=detail)


async def delete_resource(resource_type: str, delete_query: str) -> int:
    core = implementation.get_core_name(resource_type)
    if not core:
        raise HTTPException(
            status_code=INTERNAL_ERROR_STATUS_CODE, detail="Invalid resource type"
        )
    delete_cmd = {"delete": {"query": delete_query}}
    async with httpx.AsyncClient(timeout=60) as client:
        try:
            response = await client.post(
                f"{SOLR_URL}/solr/{core}/update",
                headers={"Content-Type": "application/json; charset=UTF-8"},
                json=delete_cmd,
            )
            response.raise_for_status()
        except httpx.HTTPError as e:
            raise http_exception_from_request_error(e)
    return response.status_code


async def get_request(resource_type: str, **kwargs):
    core = implementation.get_core_name(resource_type)
    if not core:
        raise HTTPException(
            status_code=INTERNAL_ERROR_STATUS_CODE, detail="Invalid resource type"
        )
    async with httpx.AsyncClient(timeout=SOLR_SEARCH_TIMEOUT) as client:
        try:
            response = await client.get(f"{SOLR_URL}/solr/{core}/spell", params=kwargs)
            response.raise_for_status()
        except httpx.HTTPError as e:
            raise http_exception_from_request_error(e)
    return response.json()


async def put_item(resource_type: str, data, params):
    core = implementation.get_core_name(resource_type)
    if not core:
        raise HTTPException(
            status_code=INTERNAL_ERROR_STATUS_CODE, detail="Invalid resource type"
        )
    async with httpx.AsyncClient(timeout=60) as client:
        try:
            response = await client.post(
                f"{SOLR_URL}/solr/{core}/update/json/docs",
                params=params,
                headers={"Content-Type": "application/json; charset=UTF-8"},
                content=data,
            )
            response.raise_for_status()
        except httpx.HTTPError as e:
            raise http_exception_from_request_error(e)
    return response.status_code
