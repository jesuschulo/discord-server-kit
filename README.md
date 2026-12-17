# Discord Server Kit 🤖

**Spin up a complete, well-organised Discord server in minutes — roles, channels, welcome messages, moderation and levels, all from a single command.**

Discord Server Kit is a Python bot (built on [discord.py](https://discordpy.readthedocs.io/)) that applies ready-made **server templates** to a fresh Discord server: it creates the role hierarchy with sane permissions, every category and channel, posts the rules and welcome messages, and then keeps the community running with basic moderation (warnings with a log, kick, ban) and a simple level system.

> 🇪🇸 **Resumen en español:** Bot en Python que monta un servidor de Discord completo desde plantillas (roles, canales, bienvenida, normas), con moderación básica (avisos registrados, expulsión, baneo) y sistema de niveles. Un solo comando — `!setup` — y el servidor queda listo. Instalación y comandos, más abajo.

---

## ✨ Features

- **One-command server setup** — `!setup <template>` builds roles, categories, channels and starter messages. Safe to re-run: anything that already exists is skipped.
- **Two ready-made templates** (JSON & YAML, easy to edit or extend):
  - `gaming-streamer` — gaming/streaming community: info, community, gaming rooms, stream & clips, support, private staff area.
  - `comunidad-general` — general-purpose community layout.
- **Sane role permissions** — Admin, Mod, Member and community roles with least-privilege permissions; staff category is private by default.
- **Automatic welcome & goodbye messages**, plus an auto-assigned *Miembro* role for new members.
- **Moderation with memory** — warnings are stored and can be listed or cleared; kicks and bans are mirrored to a `#mod-log` channel.
- **Simple level system** — XP per message (with anti-spam cooldown), level-up announcements, `!rank` and `!leaderboard`.
- **No secrets in code** — the token lives in an `.env` file (see `.env.example`).

## 📸 Screenshots

<!-- TODO: add real screenshots after running the bot -->
- `[SCREENSHOT: server structure after !setup]` — the channel tree created by the gaming/streamer template.
- `[SCREENSHOT: welcome message]` — automatic welcome in `#👋-bienvenida`.
- `[SCREENSHOT: !leaderboard output]` — top members by level.

## 🚀 Installation

**Requirements:** Python 3.10+ and a Discord account.

```bash
git clone https://github.com/jesuschulo/discord-server-kit.git
cd discord-server-kit
python -m venv venv
# Windows: venv\Scripts\activate   ·   Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
```

### 1. Create your bot and get its token

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications) → **New Application** → give it a name.
2. In the **Bot** section, click **Reset Token** and copy the token. **Treat it like a password.**
3. Still under **Bot**, enable the privileged intents **Server Members Intent** and **Message Content Intent**.
4. Invite the bot to your server: **OAuth2 → URL Generator** → scopes `bot`, bot permissions `Administrator` (for the setup; you can reduce them later) → open the generated URL and pick your server.

### 2. Configure and run

```bash
cp .env.example .env   # then paste your token into DISCORD_TOKEN
python run.py
```

### 3. Build your server

In any channel of your server, run:

```
!templates            → list the available templates
!setup gaming-streamer
```

Done — roles, categories, channels, rules and welcome messages are in place. Want it running 24/7? See the [deployment guide](docs/despliegue.md) (PC or a cheap VPS, with a systemd unit).

## ⌨️ Commands

| Command | Who | What it does |
|---|---|---|
| `!setup <template>` | Admin | Builds the server structure from a template |
| `!templates` | Everyone | Lists available templates |
| `!warn @user reason` | Mod | Records a warning for a member |
| `!warnings @user` | Everyone | Shows a member's recorded warnings |
| `!clearwarnings @user` | Mod | Clears a member's warnings |
| `!kick @user reason` | Mod | Kicks a member |
| `!ban @user reason` | Admin/Mod | Bans a member |
| `!rank [@user]` | Everyone | Shows level and XP |
| `!leaderboard` | Everyone | Top 10 by level |
| `!help` | Everyone | Lists all commands |

*(Default prefix is `!`; change it with `COMMAND_PREFIX` in `.env`.)*

## 🗂️ Project structure

```
discord-server-kit/
├── run.py                  # Entry point
├── requirements.txt
├── .env.example            # Configuration template (no real tokens)
├── bot/
│   ├── main.py             # Bootstrap, intents, cog loading, !help
│   ├── config.py           # Environment-based configuration
│   ├── storage.py          # Local JSON persistence (levels & warnings)
│   ├── templates_loader.py # Template loading/validation (JSON & YAML)
│   └── cogs/
│       ├── setup_cog.py    # !setup / !templates
│       ├── moderation.py   # !warn, !warnings, !kick, !ban
│       ├── levels.py       # XP, !rank, !leaderboard
│       └── welcome.py      # Welcome/goodbye messages, auto-role
├── templates/
│   ├── gaming-streamer.json
│   └── comunidad-general.yaml
├── docs/
│   └── despliegue.md       # Deployment guide (PC / VPS + systemd)
└── .github/
    └── FUNDING.yml         # GitHub Sponsors
```

## 🧩 Making your own template

Copy any file in `templates/`, rename it, and edit the roles, categories and channels. Run `!setup <your-template-name>` and the bot applies it. Templates can be JSON or YAML and are validated before anything is created.

## 📄 License

MIT — see [LICENSE](LICENSE).

---

## 💼 Don't want to set it up yourself?

**I can build and customise it for you.** Complete Discord servers, set up and tailored to your community or business — structure, roles, bots, moderation and levels, ready to invite your people:

- **Basic — 19 €** · **Pro — 39 €** · **Premium — 79 €**

— **Jesús, Madrid (Spain)** · Contact:[reformas1975romero@gmail.com](mailto:reformas1975romero@gmail.com)

> 🇪🇸 ¿Quieres que te lo monte y personalice yo? Servidores de Discord completos por **19 / 39 / 79 €** — Jesús, Madrid. Contacto: [reformas1975romero@gmail.com](mailto:reformas1975romero@gmail.com)
