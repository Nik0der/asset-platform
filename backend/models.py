from enum import Enum
from pydantic import BaseModel
from typing import Optional


class Role(str, Enum):
    guest = "guest"
    user = "user"
    admin = "admin"


class User(BaseModel):
    id: int
    username: str
    password: str
    role: Role


class PublicUser(BaseModel):
    id: int
    username: str
    role: Role


class Asset(BaseModel):
    id: int
    name: str
    owner: str
    tags: str = ""
    description: str = ""


class AssetFile(BaseModel):
    id: int
    asset_id: int
    original_name: str
    stored_name: str
    content_type: str
    size: int
    owner: str


class RefreshSession(BaseModel):
    jti: str
    username: str
    revoked: bool = False
    replaced_by: Optional[str] = None
