from fastapi import HTTPException, status
from repositories.user_repository import UserRepository
from repositories.session_repository import SessionRepository
from core.security import create_access_token, create_refresh_token, decode_token
from schemas.auth import TokenPair
from models import PublicUser


class AuthService:
    def __init__(self, users: UserRepository, sessions: SessionRepository):
        self.users = users
        self.sessions = sessions

    def login(self, username: str, password: str) -> TokenPair:
        user = self.users.validate_credentials(username, password)
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bad credentials")

        access = create_access_token(user)
        refresh, jti = create_refresh_token(user)

        self.sessions.create(jti, user.username)

        return TokenPair(access_token=access, refresh_token=refresh)

    def refresh(self, refresh_token: str) -> TokenPair:
        payload = decode_token(refresh_token, "refresh")

        old_jti = payload.get("jti")
        username = payload.get("sub")

        if not old_jti or not username:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

        session = self.sessions.get(old_jti)
        if not session or session.revoked:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token revoked")

        user = self.users.get_by_username(username)
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

        new_access = create_access_token(user)
        new_refresh, new_jti = create_refresh_token(user)

        self.sessions.revoke(old_jti, replaced_by=new_jti)
        self.sessions.create(new_jti, user.username)

        return TokenPair(access_token=new_access, refresh_token=new_refresh)

    def logout(self, refresh_token: str) -> dict:
        payload = decode_token(refresh_token, "refresh")

        jti = payload.get("jti")
        if not jti:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

        self.sessions.revoke(jti)
        return {"ok": True}

    def me_from_username(self, username: str) -> PublicUser:
        user = self.users.get_by_username(username)
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

        return PublicUser(id=user.id, username=user.username, role=user.role)
