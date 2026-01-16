from typing import List
import sqlite3

class ChannelRouteRepo:
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def add_route(
        self,
        source_guild_id: int | None,
        source_category_id: int | None,
        source_channel_id: int | None,
        target_channel_id: int
    ) -> None:
        self.conn.execute(
            """
            INSERT OR IGNORE INTO channel_route
            (source_guild_id, source_category_id, source_channel_id, target_channel_id)
            VALUES (?, ?, ?, ?)
            """,
            (source_guild_id, source_category_id, source_channel_id, target_channel_id)
        )
        self.conn.commit()

    def get_targets(
        self,
        guild_id: int,
        category_id: int | None = None,
        channel_id: int | None = None
    ) -> List[int]:
        """
        按優先順序查詢 target_channel_id：
        channel > category > guild
        """
        cursor = self.conn.execute(
            """
            SELECT target_channel_id
            FROM channel_route
            WHERE enabled = 1 AND (
                source_channel_id = ?
                OR source_category_id = ?
                OR source_guild_id = ?
            )
            ORDER BY
                source_channel_id IS NOT NULL DESC,
                source_category_id IS NOT NULL DESC,
                source_guild_id IS NOT NULL DESC
            """,
            (channel_id, category_id, guild_id)
        )
        return [row["target_channel_id"] for row in cursor.fetchall()]
