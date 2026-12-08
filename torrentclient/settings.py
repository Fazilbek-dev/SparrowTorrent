"""Настройки программы."""

from __future__ import annotations

from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Any, Literal, get_args, get_origin, get_type_hints

from torrentclient.i18n import LANGUAGES

# Язык, если в settings.json его нет: такой файл записала 0.3.x, у которой был только русский.
LANGUAGE_BEFORE_0_4 = "ru"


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
    theme: Literal["dark", "light", "system"] = "dark"
    accent: Literal["teal", "blue", "purple", "orange", "pink"] = "teal"
    large_text: bool = False
    create_subfolder: bool = True
    sort_mode: Literal["newest", "name", "size", "progress", "priority"] = "newest"
    # Положение, размер, монитор и «развёрнуто» главного окна: base64 от saveGeometry().
    window_geometry: str = ""
    # Язык интерфейса: «system» (как в Windows) или код из `i18n.LANGUAGES`.
    language: str = "system"
    # «Скрыть мой адрес» (0.5.1): не скрывать, через VPN (подключение по GUID адаптера) или через
    # SOCKS5-прокси. Пароль прокси — только шифр DPAPI в base64 (`secret.protect`).
    hide_mode: Literal["off", "vpn", "proxy"] = "off"
    vpn_adapter: str = ""
    vpn_adapter_name: str = ""  # последнее известное имя — показать, когда подключения нет
    proxy_host: str = ""
    proxy_port: int = 0
    proxy_user: str = ""
    proxy_password: str = ""
    anonymous_mode: bool = False

    @classmethod
    def from_dict(cls, d: dict) -> Settings:
        """Неизвестные ключи игнорируются, значения неверного типа заменяются умолчанием.
        Нет языка — файл от 0.3.x: язык остаётся русским."""
        defaults = cls()
        values: dict[str, Any] = {}
        hints = get_type_hints(cls)
        for f in fields(cls):
            if f.name not in d:
                continue
            value = d[f.name]
            default = getattr(defaults, f.name)
            choices = get_args(hints[f.name]) if get_origin(hints[f.name]) is Literal else ()
            if choices:
                ok = isinstance(value, str) and value in choices
            elif f.name == "language":
                ok = value == "system" or value in LANGUAGES
            elif isinstance(default, bool):
                ok = isinstance(value, bool)
            elif isinstance(default, int):
                ok = isinstance(value, int) and not isinstance(value, bool)
            else:
                ok = isinstance(value, str)
            if ok:
                values[f.name] = value
        if "language" not in d:
            values["language"] = LANGUAGE_BEFORE_0_4
        return cls(**values)

    def to_dict(self) -> dict:
        return asdict(self)
