from db import get_connection
from models import AssetFile


class FileRepository:
    def _row_to_file(self, row) -> AssetFile:
        return AssetFile(
            id=row["id"],
            asset_id=row["asset_id"],
            original_name=row["original_name"],
            stored_name=row["stored_name"],
            content_type=row["content_type"],
            size=row["size"],
            owner=row["owner"],
        )

    def list_by_asset(self, asset_id: int) -> list[AssetFile]:
        conn = get_connection()
        rows = conn.execute(
            """
            SELECT id, asset_id, original_name, stored_name, content_type, size, owner
            FROM asset_files
            WHERE asset_id = ?
            ORDER BY id DESC
            """,
            (asset_id,),
        ).fetchall()
        conn.close()

        return [self._row_to_file(row) for row in rows]

    def get(self, file_id: int) -> AssetFile | None:
        conn = get_connection()
        row = conn.execute(
            """
            SELECT id, asset_id, original_name, stored_name, content_type, size, owner
            FROM asset_files
            WHERE id = ?
            """,
            (file_id,),
        ).fetchone()
        conn.close()

        if not row:
            return None

        return self._row_to_file(row)

    def create(
        self,
        asset_id: int,
        original_name: str,
        stored_name: str,
        content_type: str,
        size: int,
        owner: str,
    ) -> AssetFile:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO asset_files (asset_id, original_name, stored_name, content_type, size, owner)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (asset_id, original_name, stored_name, content_type, size, owner),
        )

        file_id = cur.lastrowid
        conn.commit()

        row = conn.execute(
            """
            SELECT id, asset_id, original_name, stored_name, content_type, size, owner
            FROM asset_files
            WHERE id = ?
            """,
            (file_id,),
        ).fetchone()

        conn.close()

        return self._row_to_file(row)

    def delete(self, file_id: int) -> bool:
        conn = get_connection()
        cur = conn.execute(
            "DELETE FROM asset_files WHERE id = ?",
            (file_id,),
        )
        conn.commit()
        deleted = cur.rowcount > 0
        conn.close()

        return deleted

    def delete_by_asset(self, asset_id: int):
        conn = get_connection()
        conn.execute(
            "DELETE FROM asset_files WHERE asset_id = ?",
            (asset_id,),
        )
        conn.commit()
        conn.close()
