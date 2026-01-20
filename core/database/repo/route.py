from ._global_var import *


class SourceRepo:
    def __init__(self, conn: aiosqlite.Connection):
        self.conn = conn

    async def create_source(
        self, guild_id: ID = None, category_id: ID = None, channel_id: ID = None
    ): ...

    async def read_source(
        self,
        id: ID = None,
        guild_id: ID = None,
        category_id: ID = None,
        channel_id: ID = None,
    ): ...

    async def update_source(
        self,
        id: ID = None,
        guild_id: ID = None,
        category_id: ID = None,
        channel_id: ID = None,
    ): ...

    async def delete_source(
        self,
        id: ID = None,
        guild_id: ID = None,
        category_id: ID = None,
        channel_id: ID = None,
    ): ...
