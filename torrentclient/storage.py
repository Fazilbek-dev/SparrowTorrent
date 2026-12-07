"""Хранение данных в папке TorrentClient внутри APPDATA. Не зависит от libtorrent."""

from __future__ import annotations

import json
import logging
import os
import tempfile
from pathlib import Path

from torrentclient import INTERNAL_NAME
from torrentclient.settings import Settings

log = logging.getLogger(__name__)


def atomic_write(path: Path, data: bytes) -> None:
    """Пишет во временный файл рядом, затем заменяет целевой."""
    path = Path(path)
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def default_root() -> Path:
    return Path(os.environ["APPDATA"]) / INTERNAL_NAME


def peek_settings(root: Path) -> Settings | None:
    """Настройки только для чтения — до окна, в том числе во второй копии программы и в
    служебных командах: ничего не создаёт, не переименовывает и не пишет. Файла нет — умолчания
    (первый запуск); прочитать или разобрать не удалось (файл занят записью основной копии,
    повреждён) — None. Повреждённый файл переименовывает только `Storage.load_settings`."""
    path = Path(root) / "settings.json"
    try:
        if not path.exists():
            return Settings()
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return Settings.from_dict(data) if isinstance(data, dict) else None


class Storage:
    def __init__(self, root: Path) -> None:
        self.root = Path(root)
        self._resume_dir = self.root / "resume"
        self._torrents_dir = self.root / "torrents"
        self.logs_dir = self.root / "logs"
        for d in (self.root, self._resume_dir, self._torrents_dir, self.logs_dir):
            d.mkdir(parents=True, exist_ok=True)

    @property
    def _settings_path(self) -> Path:
        return self.root / "settings.json"

    def load_settings(self) -> Settings:
        path = self._settings_path
        if not path.exists():
            return Settings()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("settings root is not an object")
        except (OSError, ValueError) as e:
            bad = path.with_name(path.name + ".bad")
            log.warning("Файл настроек повреждён (%s), переименован в %s", e, bad.name)
            try:
                os.replace(path, bad)
            except OSError:
                log.exception("Не удалось переименовать повреждённый файл настроек")
            return Settings()
        return Settings.from_dict(data)

    def save_settings(self, s: Settings) -> None:
        text = json.dumps(s.to_dict(), ensure_ascii=False, indent=2)
        atomic_write(self._settings_path, text.encode("utf-8"))

    @property
    def _meta_path(self) -> Path:
        return self.root / "meta.json"

    def load_meta(self) -> dict[str, dict]:
        """Данные по торрентам (приоритет, подпапка и т. п.): {tid: {...}}."""
        path = self._meta_path
        if not path.exists():
            return {}
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("meta.json root is not an object")
            if not all(isinstance(v, dict) for v in data.values()):
                raise ValueError("meta.json value is not an object")
        except (OSError, ValueError) as e:
            bad = path.with_name(path.name + ".bad")
            log.warning("Файл meta.json повреждён (%s), переименован в %s", e, bad.name)
            try:
                os.replace(path, bad)
            except OSError:
                log.exception("Не удалось переименовать повреждённый meta.json")
            return {}
        return data

    def save_meta(self, meta: dict[str, dict]) -> None:
        text = json.dumps(meta, ensure_ascii=False, indent=2)
        atomic_write(self._meta_path, text.encode("utf-8"))

    def save_resume(self, tid: str, data: bytes) -> None:
        atomic_write(self._resume_dir / f"{tid}.resume", data)

    def load_all_resume(self) -> list[tuple[str, bytes]]:
        """Содержимое всех `.resume`. Нечитаемый файл (занят, нет доступа) пропускается и не
        переименовывается: он не повреждён и прочитается при следующем запуске."""
        out = []
        for p in sorted(self._resume_dir.glob("*.resume")):
            try:
                out.append((p.stem, p.read_bytes()))
            except OSError as e:
                log.warning("Не удалось прочитать данные возобновления %s (%s), пропущены",
                            p.stem, e)
        return out

    def resume_tids(self) -> set[str]:
        """tid всех `.resume`, в том числе нечитаемых."""
        return {p.stem for p in self._resume_dir.glob("*.resume")}

    def mark_resume_bad(self, tid: str) -> None:
        """`<tid>.resume` → `<tid>.resume.bad`: при запуске такой файл больше не читается."""
        path = self._resume_dir / f"{tid}.resume"
        os.replace(path, path.with_name(path.name + ".bad"))

    def save_torrent_file(self, tid: str, data: bytes) -> None:
        atomic_write(self._torrents_dir / f"{tid}.torrent", data)

    def delete_torrent(self, tid: str) -> None:
        """Удаляет `.resume` и `.torrent`. Пробует оба файла; первая ошибка — после этого."""
        error: OSError | None = None
        for p in (self._resume_dir / f"{tid}.resume", self._torrents_dir / f"{tid}.torrent"):
            try:
                p.unlink(missing_ok=True)
            except OSError as e:
                error = error or e
        if error is not None:
            raise error

    def save_session(self, data: bytes) -> None:
        atomic_write(self.root / "session.dat", data)

    def load_session(self) -> bytes | None:
        """Состояние сессии; None, если файла нет или его не удалось прочитать."""
        path = self.root / "session.dat"
        if not path.exists():
            return None
        try:
            return path.read_bytes()
        except OSError as e:
            log.warning("Не удалось прочитать session.dat (%s), используется пустое состояние", e)
            return None
