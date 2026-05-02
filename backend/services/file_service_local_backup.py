import os
import uuid
from fastapi import HTTPException, UploadFile, status
from models import PublicUser, Role
from repositories.asset_repository import AssetRepository
from repositories.file_repository import FileRepository


ALLOWED_TYPES = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
    "text/plain": ".txt",
}

MAX_FILE_SIZE = 2 * 1024 * 1024


class FileService:
    def __init__(self, files: FileRepository, assets: AssetRepository):
        self.files = files
        self.assets = assets
        self.storage_dir = os.path.join(os.getcwd(), "storage")
        os.makedirs(self.storage_dir, exist_ok=True)

    def _can_manage_asset_files(self, asset_id: int, user: PublicUser):
        asset = self.assets.get(asset_id)
        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")

        if user.role != Role.admin and asset.owner != user.username:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

        return asset

    async def upload_file(self, asset_id: int, upload: UploadFile, user: PublicUser):
        self._can_manage_asset_files(asset_id, user)

        content_type = upload.content_type or ""
        if content_type not in ALLOWED_TYPES:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported file type")

        data = await upload.read()
        size = len(data)

        if size > MAX_FILE_SIZE:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File too large")

        ext = ALLOWED_TYPES[content_type]
        stored_name = f"{uuid.uuid4().hex}{ext}"
        path = os.path.join(self.storage_dir, stored_name)

        with open(path, "wb") as f:
            f.write(data)

        return self.files.create(
            asset_id=asset_id,
            original_name=upload.filename or stored_name,
            stored_name=stored_name,
            content_type=content_type,
            size=size,
            owner=user.username,
        )

    def list_files(self, asset_id: int, user: PublicUser):
        asset = self.assets.get(asset_id)
        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")

        if user.role != Role.admin and asset.owner != user.username:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

        return self.files.list_by_asset(asset_id)

    def get_download_path(self, file_id: int, user: PublicUser):
        file = self.files.get(file_id)
        if not file:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

        asset = self.assets.get(file.asset_id)
        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")

        if user.role != Role.admin and asset.owner != user.username:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

        path = os.path.join(self.storage_dir, file.stored_name)

        if not os.path.exists(path):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File missing in storage")

        return file, path

    def delete_file(self, file_id: int, user: PublicUser):
        file = self.files.get(file_id)
        if not file:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

        asset = self.assets.get(file.asset_id)
        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")

        if user.role != Role.admin and asset.owner != user.username:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

        path = os.path.join(self.storage_dir, file.stored_name)
        if os.path.exists(path):
            os.remove(path)

        self.files.delete(file_id)
        return {"ok": True}
