from db import get_connection
from models import RefreshSession


class SessionRepository:
    def create(self, jti: str, username: str) -> RefreshSession:
        conn = get_connection()

        conn.execute(
            "INSERT INTO refresh_sessions (jti, username, revoked, replaced_by) VALUES (?, ?, 0, NULL)",
            (jti, username),
        )

        conn.commit()
        conn.close()

        return RefreshSession(
            jti=jti,
            username=username,
            revoked=False,
            replaced_by=None,
        )

    def get(self, jti: str) -> RefreshSession | None:
        conn = get_connection()

        row = conn.execute(
            "SELECT jti, username, revoked, replaced_by FROM refresh_sessions WHERE jti = ?",
            (jti,),
        ).fetchone()

        conn.close()

        if not row:
            return None

        return RefreshSession(
            jti=row["jti"],
            username=row["username"],
            revoked=bool(row["revoked"]),
            replaced_by=row["replaced_by"],
        )

    def revoke(self, jti: str, replaced_by: str | None = None):
        conn = get_connection()

        conn.execute(
            "UPDATE refresh_sessions SET revoked = 1, replaced_by = ? WHERE jti = ?",
            (replaced_by, jti),
        )

        conn.commit()
        conn.close()

    def replace(self, old_jti: str, new_jti: str):
        self.revoke(old_jti, replaced_by=new_jti)
