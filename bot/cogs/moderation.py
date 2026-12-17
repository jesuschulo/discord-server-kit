"""Moderación básica: avisos con registro, expulsión y baneo.

Basic moderation: warnings with a persistent log, kick and ban. Every action
is also posted to a #mod-log channel when the server has one.
"""

from datetime import datetime, timezone

import discord
from discord.ext import commands


class ModerationCog(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @property
    def storage(self):
        return self.bot.storage  # inyectado en main.py / injected in main.py

    async def _mod_log(self, guild: discord.Guild, text: str) -> None:
        channel = discord.utils.get(guild.text_channels, name="mod-log")
        if channel is not None:
            await channel.send(text)

    @commands.command(name="warn")
    @commands.has_permissions(kick_members=True)
    @commands.guild_only()
    async def warn(self, ctx: commands.Context, member: discord.Member, *, reason: str = "Sin motivo / No reason") -> None:
        """Añade un aviso a un miembro y lo deja registrado. Uso: !warn @usuario motivo"""
        when = datetime.now(timezone.utc).isoformat(timespec="seconds")
        total = self.storage.add_warning(ctx.guild.id, member.id, ctx.author.id, reason, when)
        await ctx.send(f"⚠️ {member.mention} ha recibido un aviso (total: **{total}**). Motivo: {reason}")
        await self._mod_log(ctx.guild, f"⚠️ **Aviso** a {member} por {ctx.author}: {reason} (total {total})")

    @commands.command(name="warnings")
    @commands.guild_only()
    async def warnings(self, ctx: commands.Context, member: discord.Member) -> None:
        """Muestra los avisos registrados de un miembro. Uso: !warnings @usuario"""
        entries = self.storage.get_warnings(ctx.guild.id, member.id)
        if not entries:
            await ctx.send(f"{member.mention} no tiene avisos registrados. ✅")
            return
        lines = [f"**Avisos de {member} ({len(entries)}):**"]
        for i, entry in enumerate(entries, 1):
            lines.append(f"{i}. {entry['when'][:10]} — {entry['reason']} (por <@{entry['moderator']}>)")
        await ctx.send("\n".join(lines))

    @commands.command(name="clearwarnings")
    @commands.has_permissions(kick_members=True)
    @commands.guild_only()
    async def clear_warnings(self, ctx: commands.Context, member: discord.Member) -> None:
        """Borra los avisos de un miembro. Uso: !clearwarnings @usuario"""
        count = self.storage.clear_warnings(ctx.guild.id, member.id)
        await ctx.send(f"🧹 Borrados {count} aviso(s) de {member.mention}.")

    @commands.command(name="kick")
    @commands.has_permissions(kick_members=True)
    @commands.guild_only()
    async def kick(self, ctx: commands.Context, member: discord.Member, *, reason: str = "Sin motivo / No reason") -> None:
        """Expulsa a un miembro. Uso: !kick @usuario motivo"""
        await member.kick(reason=reason)
        await ctx.send(f"👢 {member} ha sido expulsado. Motivo: {reason}")
        await self._mod_log(ctx.guild, f"👢 **Expulsión** de {member} por {ctx.author}: {reason}")

    @commands.command(name="ban")
    @commands.has_permissions(ban_members=True)
    @commands.guild_only()
    async def ban(self, ctx: commands.Context, member: discord.Member, *, reason: str = "Sin motivo / No reason") -> None:
        """Banea a un miembro. Uso: !ban @usuario motivo"""
        await member.ban(reason=reason)
        await ctx.send(f"🔨 {member} ha sido baneado. Motivo: {reason}")
        await self._mod_log(ctx.guild, f"🔨 **Baneo** de {member} por {ctx.author}: {reason}")

    async def cog_command_error(self, ctx: commands.Context, error: Exception) -> None:
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("⛔ No tienes permisos para usar ese comando de moderación.")
        elif isinstance(error, commands.MemberNotFound):
            await ctx.send("⚠️ No encuentro a ese miembro en el servidor.")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("⚠️ Falta un argumento. Menciona al miembro: p. ej. `!warn @usuario motivo`.")
        else:
            raise error


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(ModerationCog(bot))
