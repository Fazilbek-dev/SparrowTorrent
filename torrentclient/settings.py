"""Настройки программы."""

from __future__ import annotations

from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Any, Literal


@dataclass
class Settings:
    download_dir: str = str(Path.home() / "Downloads")
    download_limit_kib: int = 0
    upload_limit_kib: int = 0
    listen_port: int = 0
    encryption: Literal["prefer", "require"] = "prefer"
    enable_dht: bool = True
    enable_lsd: bool = False
    enable_upnp: bool = True
    close_to_tray: bool = True
    max_active_downloads: int = 3
    max_active_seeds: int = 3
    max_active_total: int = 5
    last_save_dir: str = ""
    auto_check_updates: bool = False
    last_update_check: int = 0  # unix-секунды
    skipped_version: str = ""

    @classmethod
    def from_dict(cls, d: dict) -> Settings:
        """Неизвестные ключи игнорируются, значения неверного типа заменяются умолчанием."""
        defaults = cls()
        values: dict[str, Any] = {}
        for f in fields(cls):
            if f.name not in d:
                continue
            value = d[f.name]
            default = getattr(defaults, f.name)
            if f.name == "encryption":
                ok = value in ("prefer", "require")
            elif isinstance(default, bool):
                ok = isinstance(value, bool)
            elif isinstance(default, int):
                ok = isinstance(value, int) and not isinstance(value, bool)
            else:
                ok = isinstance(value, str)
            if ok:
                values[f.name] = value
        return cls(**values)

    def to_dict(self) -> dict:
        return asdict(self)
