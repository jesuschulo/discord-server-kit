"""Sistema de niveles sencillo: XP por mensaje, con enfriamiento anti-spam.

Simple level system: XP per message with an anti-spam cooldown, level-up
announcements, !rank and !leaderboard.
"""

import time

import discord
from discord.ext import commands

XP_PER_MESSAGE = 15
COOLDOWN_SECONDS = 60


class LevelsCog(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self._cooldowns: dict = {}

    @property
    def storage(self):
        return self.bot.storage

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot or message.guild is None:
            return
        if message.content.startswith(self.bot.command_prefix):
            return  # los comandos no dan XP / commands give no XP

        key = (message.guild.id, message.author.id)
        now = time.monotonic()
        if now - self._cooldowns.get(key, 0.0) < COOLDOWN_SECONDS:
            return
        self._cooldowns[key] = now

        entry = self.storage.add_xp(message.guild.id, message.author.id, XP_PER_MESSAGE)
        if entry.get("leveled_up"):
            await message.channel.send(
                f"🎉 {message.author.mention} ha subido al **nivel {entry['level']}**. ¡Enhorabuena!"
            )

    @commands.command(name="rank")
    @commands.guild_only()
    async def rank(self, ctx: commands.Context, member: discord.Member = None) -> None:
        """Tu nivel y XP (o el de otro miembro). Uso: !rank [@usuario]"""
        member = member or ctx.author
        entry = self.storage.get_user_level(ctx.guild.id, member.id)
        await ctx.send(
            f"🏅 {member.mention}: **nivel {entry['level']}**, "
            f"{entry['xp']} XP hacia el siguiente nivel."
        )

    @commands.command(name="leaderboard")
    @commands.guild_only()
    async def leaderboard(self, ctx: commands.Context) -> None:
        """Top 10 del servidor por nivel y XP."""
        rows = self.storage.leaderboard(ctx.guild.id, limit=10)
        if not rows:
            await ctx.send("Todavía no hay actividad registrada. ¡Escribe el primer mensaje!")
            return
        lines = ["🏆 **Top del servidor / Leaderboard:**"]
        for i, (user_id, level, xp) in enumerate(rows, 1):
            lines.append(f"{i}. <@{user_id}> — nivel {level} ({xp} XP)")
        await ctx.send("\n".join(lines))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(LevelsCog(bot))
