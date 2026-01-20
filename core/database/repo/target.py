from ._global_var import *


class TargetRepo:
    def __init__(self, conn: aiosqlite.Connection):
        self.conn = conn

    async def create_target(self, channel_id: ID = None): ...

    async def read_target(
        self,
        id: ID = None,
        channel_id: ID = None,
    ): ...

    async def update_target(
        self,
        id: ID = None,
        channel_id: ID = None,
    ): ...

    async def delete_target(
        self,
        id: ID = None,
        channel_id: ID = None,
    ): ...
