import os
import uuid
import boto3
from dotenv import load_dotenv
from fastapi import HTTPException, UploadFile, status
from botocore.exceptions import ClientError
from models import PublicUser, Role
from repositories.asset_repository import AssetRepository
from repositories.file_repository import FileRepository


load_dotenv()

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

        self.endpoint_url = os.getenv("S3_ENDPOINT_URL")
        self.access_key = os.getenv("S3_ACCESS_KEY")
        self.secret_key = os.getenv("S3_SECRET_KEY")
        self.bucket = os.getenv("S3_BUCKET")
        self.region = os.getenv("S3_REGION", "us-east-1")

        if not self.endpoint_url or not self.access_key or not self.secret_key or not self.bucket:
            raise RuntimeError("S3 settings are missing")

        self.client = boto3.client(
            "s3",
            endpoint_url=self.endpoint_url,
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            region_name=self.region,
        )

        self._ensure_bucket()

    def _ensure_bucket(self):
        try:
            self.client.head_bucket(Bucket=self.bucket)
        except ClientError:
            try:
                self.client.create_bucket(Bucket=self.bucket)
            except ClientError:
                raise RuntimeError("Cannot create or access MinIO bucket")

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
        object_key = f"assets/{asset_id}/{uuid.uuid4().hex}{ext}"

        try:
            self.client.put_object(
                Bucket=self.bucket,
                Key=object_key,
                Body=data,
                ContentType=content_type,
            )
        except ClientError as e:
            print("MinIO upload error:", e)
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="MinIO upload failed",
            )

        return self.files.create(
            asset_id=asset_id,
            original_name=upload.filename or object_key,
            stored_name=object_key,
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

    def get_download_stream(self, file_id: int, user: PublicUser):
        file = self.files.get(file_id)

        if not file:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

        asset = self.assets.get(file.asset_id)

        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")

        if user.role != Role.admin and asset.owner != user.username:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

        try:
            response = self.client.get_object(
                Bucket=self.bucket,
                Key=file.stored_name,
            )
        except ClientError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found in MinIO",
            )

        return {
            "file": file,
            "body": response["Body"],
        }

    def delete_file(self, file_id: int, user: PublicUser):
        file = self.files.get(file_id)

        if not file:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

        asset = self.assets.get(file.asset_id)

        if not asset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Asset not found")

        if user.role != Role.admin and asset.owner != user.username:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

        try:
            self.client.delete_object(
                Bucket=self.bucket,
                Key=file.stored_name,
            )
        except ClientError:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="MinIO delete failed",
            )

        self.files.delete(file_id)

        return {"ok": True}
