from fastapi import Depends, HTTPException, status, Header
from models import Role, User

fake_users = {
    "admin": {"id": 1, "role": Role.admin},
    "user1": {"id": 2, "role": Role.user},
}

def get_current_user(x_user: str | None = Header(default=None)) -> User:
    if x_user is None:
        return User(id=0, username="guest", role=Role.guest)

    data = fake_users.get(x_user)

    if data is None:
        return User(id=0, username="guest", role=Role.guest)

    return User(id=data["id"], username=x_user, role=data["role"])

def require_role(*allowed_roles: Role):
    def checker(user: User = Depends(get_current_user)):
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Forbidden for role: {user.role}"
            )
        return user

    return checker
