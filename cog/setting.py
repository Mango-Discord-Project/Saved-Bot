from typing import TYPE_CHECKING, Optional

from discord import (
    SlashCommandGroup,
    ChannelType,
    option as Option,
    SlashCommandOptionType,
    ApplicationContext as AppCtx,
    CategoryChannel,
)
from discord.abc import GuildChannel
from discord.ext import commands

if TYPE_CHECKING:
    from app import SavedBot

settings = SlashCommandGroup("settings", name_localizations={"zh-TW": "設定"})

channel_type_filter = [
    ChannelType.directory,
    ChannelType.forum,
    ChannelType.group,
    ChannelType.news,
    ChannelType.news_thread,
    ChannelType.private,
    ChannelType.private_thread,
    ChannelType.public_thread,
    ChannelType.stage_voice,
    ChannelType.text,
    ChannelType.voice,
]


def source_channel():
    return Option(
        "channel",
        SlashCommandOptionType.channel,
        channel_types=channel_type_filter,
        required=False,
        name_localizations={"zh-TW": "頻道"},
    )


def source_category():
    return Option(
        "category",
        SlashCommandOptionType.channel,
        channel_types=[ChannelType.category],
        required=False,
        name_localizations={"zh-TW": "類別"},
    )


def source_guild_id():
    return Option(
        "guild_id",
        SlashCommandOptionType.integer,
        required=False,
        name_localizations={"zh-TW": "伺服器ID"},
    )


def target_channel():
    return Option(
        "target",
        SlashCommandOptionType.channel,
        channel_types=channel_type_filter,
        required=True,
        name_localizations={"zh-TW": "目標頻道"},
    )


def route_id():
    return Option(
        "route_id",
        SlashCommandOptionType.integer,
        required=True,
        name_localizations={"zh-TW": "規則ID"},
    )


class SettingCog(commands.Cog):
    def __init__(self, bot: "SavedBot"):
        self.bot = bot
        print("SettingCog Loaded")

    @settings.command(name_localizations={"zh-TW": "新增"})
    @source_channel()
    @source_category()
    @source_guild_id()
    @target_channel()
    async def add(
        self,
        ctx: AppCtx,
        channel: Optional[GuildChannel],
        category: Optional[CategoryChannel],
        guild_id: Optional[int],
        target: GuildChannel,
    ):
        await ctx.defer(ephemeral=True)

        ok = await self.bot.repo.add_route(
            source_guild_id=guild_id,
            source_category_id=category.id if category else None,
            source_channel_id=channel.id if channel else None,
            target_channel_id=target.id,
        )

        await ctx.respond(
            "✅ 已新增規則" if ok else "⚠️ 規則已存在",
            ephemeral=True,
        )

    @settings.command(name_localizations={"zh-TW": "刪除"})
    @route_id()
    async def remove(self, ctx: AppCtx, route_id: int):
        await ctx.defer(ephemeral=True)

        ok = await self.bot.repo.remove_route(route_id)

        await ctx.respond(
            "🗑️ 已刪除規則" if ok else "❌ 找不到該規則",
            ephemeral=True,
        )

    # @settings.command(name_localizations={"zh-TW": "搜尋"})
    # @source_channel()
    # @source_category()
    # @source_guild_id()
    # async def search(
    #     self,
    #     ctx: AppCtx,
    #     channel: Optional[GuildChannel],
    #     category: Optional[CategoryChannel],
    #     guild_id: Optional[int],
    # ):
    #     await ctx.defer(ephemeral=True)

    #     routes = await self.bot.repo.search_routes(
    #         channel_id=channel.id if channel else None,
    #         category_id=category.id if category else None,
    #         guild_id=guild_id,
    #     )

    #     if not routes:
    #         return await ctx.respond("🔍 找不到相關規則", ephemeral=True)

    #     await ctx.respond(
    #         "\n".join(f"- **`#{r['id']}`** → {r['target_channel_id']}" for r in routes),
    #         ephemeral=True,
    #     )

    @settings.command(name_localizations={"zh-TW": "編輯"})
    @route_id()
    @source_channel()
    @source_category()
    @source_guild_id()
    @target_channel()
    @Option(
        "enabled",
        SlashCommandOptionType.boolean,
        required=False,
        name_localizations={"zh-TW": "啟用"},
    )
    async def edit(
        self,
        ctx: AppCtx,
        route_id: int,
        channel: Optional[GuildChannel],
        category: Optional[CategoryChannel],
        guild_id: Optional[int],
        target: GuildChannel,
        enabled: Optional[bool],
    ):
        await ctx.defer(ephemeral=True)

        # 檢查來源只能選一個
        sources = [bool(channel), bool(category), bool(guild_id)]
        if sum(sources) > 1:
            return await ctx.respond(
                "❌ 來源只能指定一個（頻道、類別或伺服器）", ephemeral=True
            )

        # 將來源欄位設成 None 或指定值
        source_channel_id = channel.id if channel else None
        source_category_id = category.id if category else None
        source_guild_id = guild_id if guild_id else None

        ok = await self.bot.repo.update_route(
            route_id,
            source_channel_id=source_channel_id,
            source_category_id=source_category_id,
            source_guild_id=source_guild_id,
            target_channel_id=target.id if target else None,
            enabled=enabled,
        )

        await ctx.respond(
            "✏️ 規則已更新" if ok else "❌ 更新失敗或規則不存在",
            ephemeral=True,
        )


def setup(bot: "SavedBot"):
    bot.add_cog(SettingCog(bot))
