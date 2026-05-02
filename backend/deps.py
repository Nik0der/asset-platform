from fastapi import Depends, Header, HTTPException, status
from models import Role, PublicUser
from repositories.user_repository import UserRepository
from repositories.session_repository import SessionRepository
from repositories.asset_repository import AssetRepository
from repositories.file_repository import FileRepository
from services.auth_service import AuthService
from services.asset_service import AssetService
from services.file_service import FileService
from core.security import decode_token


user_repository = UserRepository()
session_repository = SessionRepository()
asset_repository = AssetRepository()
file_repository = FileRepository()


def get_user_repository() -> UserRepository:
    return user_repository


def get_session_repository() -> SessionRepository:
    return session_repository


def get_asset_repository() -> AssetRepository:
    return asset_repository


def get_file_repository() -> FileRepository:
    return file_repository


def get_auth_service(
    users: UserRepository = Depends(get_user_repository),
    sessions: SessionRepository = Depends(get_session_repository),
) -> AuthService:
    return AuthService(users, sessions)


def get_asset_service(
    assets: AssetRepository = Depends(get_asset_repository),
    files: FileRepository = Depends(get_file_repository),
) -> AssetService:
    return AssetService(assets, files)


def get_file_service(
    files: FileRepository = Depends(get_file_repository),
    assets: AssetRepository = Depends(get_asset_repository),
) -> FileService:
    return FileService(files, assets)


def get_current_user(
    authorization: str | None = Header(default=None),
    users: UserRepository = Depends(get_user_repository),
) -> PublicUser:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing access token")

    token = authorization.removeprefix("Bearer ").strip()
    payload = decode_token(token, "access")

    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token")

    user = users.get_by_username(username)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    return PublicUser(id=user.id, username=user.username, role=user.role)


def require_roles(*roles: Role):
    def guard(user: PublicUser = Depends(get_current_user)) -> PublicUser:
        if user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
        return user

    return guard
from services.external_weather_service import ExternalWeatherService


def get_external_weather_service() -> ExternalWeatherService:
    return ExternalWeatherService()
