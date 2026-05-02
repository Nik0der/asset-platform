from pydantic import BaseModel, Field
from typing import Literal
from models import Asset, AssetFile


class AssetCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    tags: str = ""
    description: str = ""


class AssetUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=80)
    tags: str | None = None
    description: str | None = None


class AssetListResponse(BaseModel):
    items: list[Asset]
    total: int
    page: int
    page_size: int
    pages: int


SortBy = Literal["id", "name", "owner", "tags"]
SortDir = Literal["asc", "desc"]


class FileListResponse(BaseModel):
    items: list[AssetFile]
    total: int
