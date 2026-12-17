"""Setup: monta la estructura completa del servidor desde una plantilla.

Setup: builds the whole server structure (roles, categories, channels,
welcome and rules messages) from a template file. It is idempotent: anything
that already exists (by name) is skipped, so the command can be re-run safely.
"""

import discord
from discord.ext import commands

from ..templates_loader import list_templates, load_template

# Permisos que se pueden nombrar en las plantillas -> objetos de discord.py
_PERMISSION_FLAGS = {
    "administrator": discord.Permissions.administrator,
    "manage_guild": discord.Permissions.manage_guild,
    "manage_roles": discord.Permissions.manage_roles,
    "manage_channels": discord.Permissions.manage_channels,
    "manage_messages": discord.Permissions.manage_messages,
    "kick_members": discord.Permissions.kick_members,
    "ban_members": discord.Permissions.ban_members,
    "mute_members": discord.Permissions.mute_members,
    "move_members": discord.Permissions.move_members,
    "mention_everyone": discord.Permissions.mention_everyone,
}


def _build_permissions(names) -> discord.Permissions:
    perms = discord.Permissions.none()
    for name in names or []:
        flag = _PERMISSION_FLAGS.get(name)
        if flag is not None:
            perms.value |= flag.value
    return perms


def _parse_color(value) -> discord.Color:
    if not value:
        return discord.Color.default()
    try:
        return discord.Color(int(str(value).lstrip("#"), 16))
    except (ValueError, TypeError):
        return discord.Color.default()


class SetupCog(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.command(name="templates")
    async def templates(self, ctx: commands.Context) -> None:
        """Lista las plantillas disponibles."""
        names = list_templates()
        if not names:
            await ctx.send("No hay plantillas en la carpeta `templates/`.")
            return
        listing = "\n".join(f"• `{n}`" for n in names)
        await ctx.send(f"**Plantillas disponibles / Available templates:**\n{listing}")

    @commands.command(name="setup")
    @commands.has_permissions(administrator=True)
    @commands.guild_only()
    async def setup(self, ctx: commands.Context, template_name: str = "comunidad-general") -> None:
        """Aplica una plantilla: roles, categorías, canales y mensajes base.

        Uso: !setup gaming-streamer   |   !setup comunidad-general
        """
        try:
            template = load_template(template_name)
        except (FileNotFoundError, ValueError, RuntimeError) as exc:
            await ctx.send(f"⚠️ {exc}")
            return

        guild = ctx.guild
        created = {"roles": 0, "categories": 0, "channels": 0}
        skipped = 0

        # --- Roles (de abajo arriba: el orden de la plantilla es jerárquico) ---
        existing_roles = {r.name: r for r in guild.roles}
        role_objects = {}
        for role_def in reversed(template["roles"]):
            name = role_def["name"]
            if name in existing_roles:
                role_objects[name] = existing_roles[name]
                skipped += 1
                continue
            role = await guild.create_role(
                name=name,
                permissions=_build_permissions(role_def.get("permissions")),
                color=_parse_color(role_def.get("color")),
                hoist=bool(role_def.get("hoist", False)),
                mentionable=bool(role_def.get("mentionable", False)),
                reason="Discord Server Kit: setup",
            )
            role_objects[name] = role
            created["roles"] += 1

        # --- Categorías y canales ---
        existing_categories = {c.name: c for c in guild.categories}
        channel_objects = {}
        for cat_def in template["categories"]:
            category = existing_categories.get(cat_def["name"])
            if category is None:
                overwrites = self._category_overwrites(cat_def, role_objects, guild)
                category = await guild.create_category(
                    cat_def["name"], overwrites=overwrites, reason="Discord Server Kit: setup"
                )
                created["categories"] += 1
            for ch_def in cat_def.get("channels", []):
                ch_name = ch_def["name"]
                if any(c.name == ch_name for c in category.channels):
                    channel_objects[ch_name] = discord.utils.get(category.channels, name=ch_name)
                    skipped += 1
                    continue
                ch_type = ch_def.get("type", "text")
                if ch_type == "voice":
                    channel = await category.create_voice_channel(ch_name, reason="Discord Server Kit: setup")
                elif ch_type == "announcement" and hasattr(category, "create_news_channel"):
                    channel = await category.create_news_channel(
                        ch_name, topic=ch_def.get("topic"), reason="Discord Server Kit: setup"
                    )
                else:
                    channel = await category.create_text_channel(
                        ch_name, topic=ch_def.get("topic"), reason="Discord Server Kit: setup"
                    )
                channel_objects[ch_name] = channel
                created["channels"] += 1

        # --- Mensajes base (bienvenida/normas) definidos en la plantilla ---
        for post in template.get("starter_messages", []):
            channel = channel_objects.get(post.get("channel", ""))
            if channel is not None and isinstance(channel, discord.TextChannel):
                await channel.send(post["content"])

        summary = (
            f"✅ **Setup completado** con la plantilla **{template.get('name', template_name)}**.\n"
            f"Creados: {created['roles']} roles, {created['categories']} categorías, "
            f"{created['channels']} canales. Omitidos por existir ya: {skipped}."
        )
        await ctx.send(summary)

    @staticmethod
    def _category_overwrites(cat_def, role_objects, guild) -> dict:
        """Sobreescrituras de permisos por categoría (p. ej. solo staff)."""
        overwrites = {}
        for rule in cat_def.get("overwrites", []):
            role = role_objects.get(rule.get("role", ""))
            target = role if role is not None else guild.default_role
            overwrites[target] = discord.PermissionOverwrite(
                view_channel=rule.get("view_channel"),
                send_messages=rule.get("send_messages"),
            )
        return overwrites

    @setup.error
    async def setup_error(self, ctx: commands.Context, error: Exception) -> None:
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("⛔ Necesitas permisos de **administrador** para usar `!setup`.")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("Uso: `!setup <plantilla>` — mira `!templates` para ver las disponibles.")
        else:
            raise error


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(SetupCog(bot))
