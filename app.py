import os

from discord import (
    ApplicationContext as AppCtx,
    Message, Intents, TextChannel
)
from discord.ext import commands
import dotenv

from core import database
from core.database.channel_route import ChannelRouteRepo


dotenv.load_dotenv()

class SavedBot(commands.Bot):
    def __init__(self, *args, **kwargs):
        super().__init__(
            intents=Intents.all(),
            # debug_guilds=[581302303198281788],
            *args, **kwargs)
        
        self.conn = database.get_connection()
        database.init_db(self.conn)
        self.repo = ChannelRouteRepo(self.conn)
        
        self._add_command()
        
    async def on_ready(self):
        print("Bot is ready!")
        
    def _add_command(self):    
        @self.message_command(name="save", name_localizations={
            "zh-TW": "儲存此訊息"
        })
        async def save(ctx: AppCtx, msg: Message):
            await ctx.defer(ephemeral=True)
            
            targets = self.repo.get_targets(
            guild_id=getattr(msg.guild, "id", 0),
            category_id=getattr(msg.channel, "category_id", 0),
            channel_id=msg.channel.id
        )
            finded = []
            for target_id in targets:
                target_channel = self.get_channel(target_id)
                if target_channel and isinstance(target_channel, TextChannel):
                    await msg.forward_to(target_channel)
                    finded.append(target_channel.id)
            
            if (_len:=len(finded)) != 0:
                await ctx.respond(f"Saved! Total {len(finded)} channel{['', 's'][_len != 1]}", ephemeral=True)
            else:
                await ctx.respond("Couldn't find any channel can save...", ephemeral=True)
            
        
        @self.slash_command(name="ping")
        async def ping(ctx: AppCtx):
            await ctx.respond(f"Pong! ({self.latency:.2f}ms)", ephemeral=True)


if __name__ == "__main__":
    savedBot = SavedBot()
    savedBot.run(os.environ.get("TOKEN"))