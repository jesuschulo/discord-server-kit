"""Carga y validación de plantillas de servidor (JSON o YAML).

Loads and validates server templates (JSON or YAML). This module deliberately
does NOT import discord.py, so templates can be validated offline (tests, CI)
without a bot token.
"""

import json
import os

try:
    import yaml
except ImportError:  # pragma: no cover - PyYAML viene en requirements.txt
    yaml = None

TEMPLATES_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")

REQUIRED_KEYS = ("name", "roles", "categories")


def list_templates(directory: str = TEMPLATES_DIR) -> list:
    """Nombres de plantilla disponibles (sin extensión)."""
    names = []
    if os.path.isdir(directory):
        for fname in sorted(os.listdir(directory)):
            if fname.endswith((".json", ".yaml", ".yml")):
                names.append(os.path.splitext(fname)[0])
    return names


def _find_file(name: str, directory: str) -> str:
    for ext in (".json", ".yaml", ".yml"):
        path = os.path.join(directory, name + ext)
        if os.path.exists(path):
            return path
    raise FileNotFoundError(
        f"Plantilla no encontrada / template not found: {name!r}. "
        f"Disponibles / available: {', '.join(list_templates(directory)) or '(ninguna)'}"
    )


def load_template(name: str, directory: str = TEMPLATES_DIR) -> dict:
    """Lee una plantilla por nombre y valida su estructura mínima."""
    path = _find_file(name, directory)
    with open(path, "r", encoding="utf-8") as fh:
        if path.endswith(".json"):
            data = json.load(fh)
        else:
            if yaml is None:
                raise RuntimeError("PyYAML no está instalado / PyYAML is not installed")
            data = yaml.safe_load(fh)

    if not isinstance(data, dict):
        raise ValueError(f"La plantilla {name!r} no es un objeto válido")
    for key in REQUIRED_KEYS:
        if key not in data:
            raise ValueError(f"A la plantilla {name!r} le falta la clave {key!r}")
    for role in data["roles"]:
        if "name" not in role:
            raise ValueError(f"Un rol sin nombre en la plantilla {name!r}")
    for category in data["categories"]:
        if "name" not in category:
            raise ValueError(f"Una categoría sin nombre en la plantilla {name!r}")
        for channel in category.get("channels", []):
            if "name" not in channel or channel.get("type", "text") not in ("text", "voice", "announcement"):
                raise ValueError(f"Canal inválido en la plantilla {name!r}: {channel!r}")
    return data
