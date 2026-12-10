import re

from fastapi import APIRouter

from frontend.custom.config import CORE_MAP
from frontend.custom.models.items import router as items_router

router = APIRouter()

router.include_router(items_router)


def get_core_name(resource_type: str) -> str | None:
    resource = re.sub(r"s$", "", resource_type.lower())
    return CORE_MAP.get(resource)
