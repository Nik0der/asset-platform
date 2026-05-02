import math
from fastapi import HTTPException, status
from models import PublicUser, Role
from repositories.asset_repository import AssetRepository
from repositories.file_repository import FileRepository


class AssetService:
    def __init__(self, assets: AssetRepository, files: FileRepository):
        self.assets = assets
        self.files = files

    def list_assets(
        self,
        search: str = "",
        tag: str = "",
        owner: str = "",
        sort_by: str = "id",
        sort_dir: str = "asc",
        page: int = 1,
        page_size: int = 5,
    ):
        if page < 1:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="page must be >= 1")

        if page_size < 1 or page_size > 50:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="page_size must be 1..50")

        if sort_by not in ["id", "name", "owner", "tags"]:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="bad sort_by")

        if sort_dir not in ["asc", "desc"]:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="bad sort_dir")

        items = self.assets.list_all()

        if search:
            s = search.lower()
            items = [
                a for a in items
                if s in a.name.lower()
                or s in a.tags.lower()
                or s in a.description.lower()
            ]

        if tag:
            t = tag.lower()
            items = [a for a in items if t in [x.strip().lower() for x in a.tags.split(",")]]

        if owner:
            o = owner.lower()
            items = [a for a in items if a.owner.lower() == o]

        reverse = sort_dir == "desc"
        items = sorted(items, key=lambda a: getattr(a, sort_by), reverse=reverse)

        total = len(items)
        pages = max(1, math.ceil(total / page_size))
        start = (page - 1) * page_size
        end = start + page_size

        return {
            "items": items[start:end],
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": pages,
        }

    def get_asset(self, asset_id: int):
        asset = self.assets.get(asset_id)
        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")
        return asset

    def create_asset(self, name: str, tags: str, description: str, user: PublicUser):
        if user.role not in [Role.user, Role.admin]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
        return self.assets.create(name=name, owner=user.username, tags=tags, description=description)

    def update_asset(self, asset_id: int, name: str | None, tags: str | None, description: str | None, user: PublicUser):
        asset = self.assets.get(asset_id)
        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")

        if user.role != Role.admin and asset.owner != user.username:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

        return self.assets.update(asset_id, name=name, tags=tags, description=description)

    def delete_asset(self, asset_id: int, user: PublicUser):
        asset = self.assets.get(asset_id)
        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")

        if user.role != Role.admin and asset.owner != user.username:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

        self.files.delete_by_asset(asset_id)
        self.assets.delete(asset_id)
        return {"ok": True}
