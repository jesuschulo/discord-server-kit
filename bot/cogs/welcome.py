"""Mensajes de bienvenida (y despedida) automáticos.

Automatic welcome (and goodbye) messages. The welcome goes to the first
channel named in WELCOME_CHANNEL_CANDIDATES that exists in the server, and
assigns the auto-role if the template's default role exists.
"""

import discord
from discord.ext import commands

WELCOME_CHANNEL_CANDIDATES = ("👋-bienvenida", "bienvenida", "welcome", "general")


class WelcomeCog(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @staticmethod
    def _welcome_channel(guild: discord.Guild):
        for name in WELCOME_CHANNEL_CANDIDATES:
            channel = discord.utils.get(guild.text_channels, name=name)
            if channel is not None:
                return channel
        return guild.system_channel

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member) -> None:
        # Rol automático si existe el rol "Miembro" creado por el setup.
        member_role = discord.utils.get(member.guild.roles, name="Miembro")
        if member_role is not None:
            try:
                await member.add_roles(member_role, reason="Discord Server Kit: rol de bienvenida")
            except discord.Forbidden:
                pass  # sin permisos para asignar roles: la bienvenida sigue

        channel = self._welcome_channel(member.guild)
        if channel is None:
            return
        rules_hint = ""
        rules = discord.utils.get(member.guild.text_channels, name="📜-normas")
        if rules is not None:
            rules_hint = f" Antes de nada, pásate por {rules.mention}."
        await channel.send(
            f"👋 ¡Bienvenido/a al servidor, {member.mention}! "
            f"Ya somos **{member.guild.member_count}**.{rules_hint} "
            "Preséntate en el chat general y ¡a disfrutar! 🎉"
        )

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member) -> None:
        channel = self._welcome_channel(member.guild)
        if channel is not None:
            await channel.send(f"👋 {member} ha salido del servidor. ¡Hasta pronto!")


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(WelcomeCog(bot))
