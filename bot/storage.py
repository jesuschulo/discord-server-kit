"""Persistencia sencilla en JSON local: niveles (XP) y registro de avisos.

Simple local JSON persistence: levels (XP) and the warnings log. Kept in one
small class so it can later be swapped for a real database without touching
the cogs.
"""

import json
import os
import threading


class Storage:
    def __init__(self, path: str) -> None:
        self.path = path
        self._lock = threading.Lock()
        self._data = {"levels": {}, "warnings": {}}
        self._load()

    # ---------- infraestructura / plumbing ----------

    def _load(self) -> None:
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as fh:
                    loaded = json.load(fh)
                if isinstance(loaded, dict):
                    self._data.update(loaded)
            except (json.JSONDecodeError, OSError):
                # Archivo corrupto: se arranca limpio en vez de tumbar el bot.
                self._data = {"levels": {}, "warnings": {}}

    def _save(self) -> None:
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self._data, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)  # escritura atómica / atomic write

    # ---------- niveles / levels ----------

    def add_xp(self, guild_id: int, user_id: int, amount: int) -> dict:
        """Suma XP y devuelve el registro actualizado del usuario."""
        with self._lock:
            guild = self._data["levels"].setdefault(str(guild_id), {})
            entry = guild.setdefault(str(user_id), {"xp": 0, "level": 1})
            entry["xp"] += amount
            # Nivel: cada nivel pide 100 * nivel de XP acumulada (curva simple).
            needed = 100 * entry["level"]
            leveled_up = False
            while entry["xp"] >= needed:
                entry["xp"] -= needed
                entry["level"] += 1
                needed = 100 * entry["level"]
                leveled_up = True
            entry["leveled_up"] = leveled_up
            self._save()
            return dict(entry)

    def get_user_level(self, guild_id: int, user_id: int) -> dict:
        guild = self._data["levels"].get(str(guild_id), {})
        return guild.get(str(user_id), {"xp": 0, "level": 1})

    def leaderboard(self, guild_id: int, limit: int = 10) -> list:
        guild = self._data["levels"].get(str(guild_id), {})
        rows = [
            (int(uid), data.get("level", 1), data.get("xp", 0))
            for uid, data in guild.items()
        ]
        rows.sort(key=lambda r: (r[1], r[2]), reverse=True)
        return rows[:limit]

    # ---------- avisos / warnings ----------

    def add_warning(self, guild_id: int, user_id: int, moderator_id: int, reason: str, when_iso: str) -> int:
        """Añade un aviso y devuelve cuántos acumula el usuario."""
        with self._lock:
            guild = self._data["warnings"].setdefault(str(guild_id), {})
            entries = guild.setdefault(str(user_id), [])
            entries.append(
                {"moderator": moderator_id, "reason": reason, "when": when_iso}
            )
            self._save()
            return len(entries)

    def get_warnings(self, guild_id: int, user_id: int) -> list:
        guild = self._data["warnings"].get(str(guild_id), {})
        return guild.get(str(user_id), [])

    def clear_warnings(self, guild_id: int, user_id: int) -> int:
        with self._lock:
            guild = self._data["warnings"].get(str(guild_id), {})
            count = len(guild.pop(str(user_id), []))
            self._save()
            return count
