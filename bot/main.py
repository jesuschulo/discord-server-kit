"""Arranque del bot: intents, carga de cogs y comando de ayuda.

Bot bootstrap: intents, cog loading and a help command.
"""

import asyncio
import logging

import discord
from discord.ext import commands

from .config import config
from .storage import Storage

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("discord-server-kit")

COGS = (
    "bot.cogs.setup_cog",
    "bot.cogs.moderation",
    "bot.cogs.levels",
    "bot.cogs.welcome",
)


def create_bot() -> commands.Bot:
    intents = discord.Intents.default()
    intents.members = True        # necesario para bienvenidas / needed for welcomes
    intents.message_content = True  # necesario para comandos de texto / needed for text commands

    bot = commands.Bot(command_prefix=config.prefix, intents=intents, help_command=None)
    # Almacenamiento compartido por los cogs / shared storage for the cogs
    bot.storage = Storage(config.data_file)

    @bot.event
    async def on_ready() -> None:
        log.info("Bot conectado como %s (id %s)", bot.user, bot.user.id)
        await bot.change_presence(activity=discord.Game(name=f"{config.prefix}help · Discord Server Kit"))

    @bot.command(name="help")
    async def help_command(ctx: commands.Context) -> None:
        p = config.prefix
        await ctx.send(
            "**Discord Server Kit — comandos / commands**\n"
            f"`{p}setup <plantilla>` — Monta el servidor desde una plantilla (solo administradores)\n"
            f"`{p}templates` — Lista las plantillas disponibles\n"
            f"`{p}warn @usuario motivo` — Aviso registrado (moderación)\n"
            f"`{p}warnings @usuario` — Ver los avisos de un miembro\n"
            f"`{p}clearwarnings @usuario` — Borrar los avisos de un miembro\n"
            f"`{p}kick @usuario motivo` — Expulsar (moderación)\n"
            f"`{p}ban @usuario motivo` — Banear (moderación)\n"
            f"`{p}rank [@usuario]` — Nivel y XP\n"
            f"`{p}leaderboard` — Top 10 del servidor\n"
        )

    return bot


async def _run() -> None:
    config.validate()
    bot = create_bot()
    for cog in COGS:
        await bot.load_extension(cog)
        log.info("Cog cargado: %s", cog)
    await bot.start(config.token)


def main() -> None:
    asyncio.run(_run())


if __name__ == "__main__":
    main()
