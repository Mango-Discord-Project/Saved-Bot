from typing import List, Optional
import aiosqlite


class ChannelRouteRepo:
    def __init__(self, conn: aiosqlite.Connection):
        self.conn = conn

    async def get_targets(
        self,
        guild_id: int,
        category_id: int | None = None,
        channel_id: int | None = None,
    ) -> List[int]:
        cursor = await self.conn.execute(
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
            (channel_id, category_id, guild_id),
        )

        rows = await cursor.fetchall()
        await cursor.close()

        return [row["target_channel_id"] for row in rows]

    async def add_route(
        self,
        *,
        source_guild_id: Optional[int],
        source_category_id: Optional[int],
        source_channel_id: Optional[int],
        target_channel_id: int,
    ) -> bool:
        cursor = await self.conn.execute(
            """
            INSERT OR IGNORE INTO channel_route
            (
                source_guild_id,
                source_category_id,
                source_channel_id,
                target_channel_id
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                source_guild_id,
                source_category_id,
                source_channel_id,
                target_channel_id,
            ),
        )
        await self.conn.commit()

        return cursor.rowcount > 0

    async def remove_route(self, route_id: int) -> bool:
        cursor = await self.conn.execute(
            "DELETE FROM channel_route WHERE id = ?",
            (route_id,),
        )
        await self.conn.commit()

        return cursor.rowcount > 0

    async def list_routes(self, guild_id: int) -> List[aiosqlite.Row]:
        async with self.conn.execute(
            """
            SELECT *
            FROM channel_route
            WHERE source_guild_id = ?
               OR source_guild_id IS NULL
            ORDER BY created_at DESC
            """,
            (guild_id,),
        ) as cursor:
            return [*await cursor.fetchall()]

    async def search_routes(
        self,
        *,
        channel_id: Optional[int] = None,
        category_id: Optional[int] = None,
        guild_id: Optional[int] = None,
    ) -> List[aiosqlite.Row]:
        async with self.conn.execute(
            """
            SELECT *
            FROM channel_route
            WHERE (? IS NULL OR source_channel_id = ?)
              AND (? IS NULL OR source_category_id = ?)
              AND (? IS NULL OR source_guild_id = ?)
            ORDER BY created_at DESC
            """,
            (
                channel_id,
                channel_id,
                category_id,
                category_id,
                guild_id,
                guild_id,
            ),
        ) as cursor:
            return [*await cursor.fetchall()]

    async def update_route(
        self,
        route_id: int,
        *,
        source_guild_id: int | None = None,
        source_category_id: int | None = None,
        source_channel_id: int | None = None,
        target_channel_id: int | None = None,
        enabled: bool | None = None,
    ) -> bool:
        fields = []
        values = []

        if source_guild_id is not None:
            fields.append("source_guild_id = ?")
            values.append(source_guild_id)
        if source_category_id is not None:
            fields.append("source_category_id = ?")
            values.append(source_category_id)
        if source_channel_id is not None:
            fields.append("source_channel_id = ?")
            values.append(source_channel_id)
        if target_channel_id is not None:
            fields.append("target_channel_id = ?")
            values.append(target_channel_id)
        if enabled is not None:
            fields.append("enabled = ?")
            values.append(1 if enabled else 0)

        if not fields:
            return False  # 沒有欄位可更新

        values.append(route_id)

        cursor = await self.conn.execute(
            f"UPDATE channel_route SET {', '.join(fields)} WHERE id = ?",
            tuple(values),
        )
        await self.conn.commit()

        return cursor.rowcount > 0
