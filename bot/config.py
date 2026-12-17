"""Configuración del bot a partir de variables de entorno (.env).

Bot configuration from environment variables (.env). No real tokens live in
the code: everything sensitive comes from the environment.
"""

import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    """Valores de configuración leídos una sola vez al arrancar."""

    def __init__(self) -> None:
        self.token: str = os.getenv("DISCORD_TOKEN", "").strip()
        self.prefix: str = os.getenv("COMMAND_PREFIX", "!").strip() or "!"
        self.data_file: str = os.getenv("DATA_FILE", "data/bot_data.json").strip()

    def validate(self) -> None:
        """Falla con un mensaje claro si falta el token."""
        if not self.token or self.token == "pon_aqui_el_token_de_tu_bot":
            raise RuntimeError(
                "Falta DISCORD_TOKEN. Copia .env.example como .env y pon el token "
                "de tu bot / Missing DISCORD_TOKEN. Copy .env.example to .env "
                "and set your bot token."
            )


config = Config()
