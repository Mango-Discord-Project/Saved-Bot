import os
import dotenv
from typing import override

from discord import (
    ApplicationContext as AppCtx,
    Message,
    Intents,
    TextChannel,
)
from discord.ext import commands

from core import database, startup_arg
from core.database.channel_route import ChannelRouteRepo

dotenv.load_dotenv()


class SavedBot(commands.Bot):
    def __init__(self, *args, **kwargs):
        super().__init__(
            intents=Intents.all(),
            debug_guilds=[581302303198281788] if startup_arg.DEBUG else [],
            *args,
            **kwargs,
        )

    @override
    async def on_connect(self):
        # 初始化資料庫（async）
        self.conn = await database.get_connection()
        await database.init_db(self.conn)
        self.repo = ChannelRouteRepo(self.conn)

        self._add_command()
        
        self.load_extensions("cog", recursive=True)

        await super().on_connect()

    async def on_ready(self):
        if startup_arg.DEBUG:
            print("(DEBUG MODE ACTIVE) Bot is ready!")
        else:
            print("Bot is ready!")

    async def close(self):
        print("Bot closing...")
        if self.conn:
            await self.conn.close()
        await super().close()

    def _add_command(self):
        @self.slash_command()
        @commands.is_owner()
        async def ping(ctx: AppCtx):
            await ctx.respond(f"Pong! ({self.latency:.2f}ms)", ephemeral=True)

        @self.message_command(name_localizations={"zh-TW": "儲存此訊息"})
        @commands.is_owner()
        async def save(ctx: AppCtx, msg: Message):
            await ctx.defer(ephemeral=True)

            targets = await self.repo.get_targets(  # type: ignore
                guild_id=getattr(msg.guild, "id", 0),
                category_id=getattr(msg.channel, "category_id", 0),
                channel_id=msg.channel.id,
            )

            finded: list[int] = []

            for target_id in targets:
                target_channel = self.get_channel(target_id)
                if target_channel and isinstance(target_channel, TextChannel):
                    await msg.forward_to(target_channel)
                    finded.append(target_channel.id)

            _len = len(finded)
            if _len:
                await ctx.respond(
                    f"Saved! Total {_len} channel{['', 's'][_len != 1]}", ephemeral=True
                )
            else:
                await ctx.respond(
                    "Couldn't find any channel can save...", ephemeral=True
                )

if __name__ == "__main__":
    bot = SavedBot()
    bot.run(os.environ["TOKEN"])
