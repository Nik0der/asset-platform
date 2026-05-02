from db import get_connection
from models import Asset


class AssetRepository:
    def _row_to_asset(self, row) -> Asset:
        return Asset(
            id=row["id"],
            name=row["name"],
            owner=row["owner"],
            tags=row["tags"] or "",
            description=row["description"] or "",
        )

    def list_all(self) -> list[Asset]:
        conn = get_connection()
        rows = conn.execute(
            "SELECT id, name, owner, tags, description FROM assets"
        ).fetchall()
        conn.close()

        return [self._row_to_asset(row) for row in rows]

    def get(self, asset_id: int) -> Asset | None:
        conn = get_connection()
        row = conn.execute(
            "SELECT id, name, owner, tags, description FROM assets WHERE id = ?",
            (asset_id,),
        ).fetchone()
        conn.close()

        if not row:
            return None

        return self._row_to_asset(row)

    def create(self, name: str, owner: str, tags: str = "", description: str = "") -> Asset:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO assets (name, owner, tags, description) VALUES (?, ?, ?, ?)",
            (name, owner, tags, description),
        )

        asset_id = cur.lastrowid
        conn.commit()

        row = conn.execute(
            "SELECT id, name, owner, tags, description FROM assets WHERE id = ?",
            (asset_id,),
        ).fetchone()

        conn.close()

        return self._row_to_asset(row)

    def update(self, asset_id: int, name: str | None, tags: str | None, description: str | None) -> Asset | None:
        asset = self.get(asset_id)

        if not asset:
            return None

        new_name = name if name is not None else asset.name
        new_tags = tags if tags is not None else asset.tags
        new_description = description if description is not None else asset.description

        conn = get_connection()
        conn.execute(
            "UPDATE assets SET name = ?, tags = ?, description = ? WHERE id = ?",
            (new_name, new_tags, new_description, asset_id),
        )
        conn.commit()
        conn.close()

        return self.get(asset_id)

    def delete(self, asset_id: int) -> bool:
        conn = get_connection()
        cur = conn.execute(
            "DELETE FROM assets WHERE id = ?",
            (asset_id,),
        )
        conn.commit()
        deleted = cur.rowcount > 0
        conn.close()

        return deleted
