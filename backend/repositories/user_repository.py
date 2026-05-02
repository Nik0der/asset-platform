from db import get_connection
from models import User, Role


class UserRepository:
    def _row_to_user(self, row) -> User:
        return User(
            id=row["id"],
            username=row["username"],
            password=row["password"],
            role=Role(row["role"]),
        )

    def get_by_username(self, username: str) -> User | None:
        conn = get_connection()
        row = conn.execute(
            "SELECT id, username, password, role FROM users WHERE username = ?",
            (username,),
        ).fetchone()
        conn.close()

        if not row:
            return None

        return self._row_to_user(row)

    def validate_credentials(self, username: str, password: str) -> User | None:
        user = self.get_by_username(username)

        if not user:
            return None

        if user.password != password:
            return None

        return user

    def set_role(self, username: str, role: Role) -> dict | None:
        conn = get_connection()

        row = conn.execute(
            "SELECT id, username, password, role FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        if not row:
            conn.close()
            return None

        conn.execute(
            "UPDATE users SET role = ? WHERE username = ?",
            (role.value, username),
        )
        conn.commit()

        updated = conn.execute(
            "SELECT id, username, password, role FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        conn.close()

        return {
            "id": updated["id"],
            "username": updated["username"],
            "role": updated["role"],
        }
