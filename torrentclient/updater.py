"""Сетевой модуль самообновления: единственное место, где программа ходит в сеть
(кроме BitTorrent). Только https и только хосты GitHub."""
import hashlib
import http.client
import os
import shutil
import ssl
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from torrentclient import DATA_DIR_NAME, INTERNAL_NAME, update_key
from torrentclient.i18n import LANGUAGES
from torrentclient.update_check import (
    IntegrityError, Manifest, NetworkError, UpdateCancelled, is_newer,
    manifest_version, verify_manifest,
)

# Без API GitHub: оно даёт без входа 60 запросов в час на адрес (общий адрес VPN или
# провайдера исчерпывает их чужими запросами), а скачивание файлов выпуска так не ограничено.
RELEASES_URL = "https://github.com/Fazilbek-dev/SparrowTorrent/releases"
LATEST_MANIFEST_URL = RELEASES_URL + "/latest/download/update.json"
USER_AGENT = "TorrentClient-updater"
TIMEOUT = 30
CHUNK = 64 * 1024

_MANIFEST_MAX = 64 * 1024
_SIGNATURE_MAX = 1024
_NOTES_MAX = 64 * 1024
_SIGNATURE_NAME = "update.json.sig"
_NOTES_NAME = "release-notes.md"  # русский; его читают и 0.3.x
_NOTES_FALLBACK = "en"
_HOSTS = {"github.com"}
_HOST_SUFFIX = ".githubusercontent.com"
# Сетевые сбои, которые не являются OSError (HTTPException, UnicodeError от неверного IDNA-хоста).
_NET_ERRORS = (urllib.error.URLError, http.client.HTTPException, TimeoutError,
               OSError, UnicodeError)


def _content_length(resp) -> int:
    headers = getattr(resp, "headers", None)
    try:
        return int(headers.get("Content-Length", 0)) if headers else 0
    except (ValueError, TypeError):
        return 0


def check_url(url: str) -> None:
    """Пропускает только https-адреса хостов GitHub, иначе NetworkError."""
    try:
        parts = urlsplit(url)
        host = parts.hostname
        port = parts.port
    except ValueError as e:
        raise NetworkError(f"Bad URL: {url!r}") from e
    if any(c in parts.netloc for c in ("@", "\\", "%")):
        raise NetworkError(f"URL not allowed: {url!r}")
    if parts.scheme != "https" or not host:
        raise NetworkError(f"Only https is allowed: {url!r}")
    if port not in (None, 443):
        raise NetworkError(f"Port not allowed: {url!r}")
    if ".." in host:
        raise NetworkError(f"Host not allowed: {host!r}")
    if host not in _HOSTS and not host.endswith(_HOST_SUFFIX):
        raise NetworkError(f"Host not allowed: {host!r}")


class _CheckedRedirect(urllib.request.HTTPRedirectHandler):
    """Проверяет белый список для каждого перенаправления."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class Http:
    """Настоящий HTTP-клиент: только GitHub, только https."""

    def __init__(self):
        self._opener = urllib.request.build_opener(
            _CheckedRedirect(),
            urllib.request.HTTPSHandler(context=ssl.create_default_context()),
        )

    def _open(self, url: str):
        check_url(url)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            return self._opener.open(req, timeout=TIMEOUT)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise FileNotFoundError(url) from e
            raise NetworkError(f"Server responded with code {e.code}") from e
        except _NET_ERRORS as e:
            raise NetworkError("No connection to the server") from e

    def get(self, url: str, *, max_bytes: int) -> bytes:
        with self._open(url) as resp:
            total = _content_length(resp)
            try:
                data = resp.read(max_bytes + 1)
            except _NET_ERRORS as e:
                raise NetworkError("Connection lost") from e
        if len(data) > max_bytes:
            raise IntegrityError("Server response is too large")
        if total and len(data) != total:
            raise NetworkError("Connection closed before the end of the response")
        return data

    def download(self, url: str, dest: Path, *, max_bytes: int,
                 progress: Callable[[int, int], None],
                 cancelled: Callable[[], bool]) -> None:
        part = dest.with_name(dest.name + ".part")
        try:
            with self._open(url) as resp:
                total = _content_length(resp)
                done = 0
                with open(part, "wb") as f:
                    while True:
                        try:
                            block = resp.read(CHUNK)
                        except _NET_ERRORS as e:
                            raise NetworkError("Connection lost") from e
                        if not block:
                            break
                        done += len(block)
                        if done > max_bytes:
                            raise IntegrityError("File is larger than its declared size")
                        f.write(block)
                        progress(done, total)
                        if cancelled():
                            raise UpdateCancelled("Update cancelled")
                if total and done != total:
                    raise NetworkError("Connection closed before the end of the file")
            os.replace(part, dest)
        except BaseException:
            part.unlink(missing_ok=True)
            raise


@dataclass(frozen=True)
class Update:
    version: str
    notes: str
    manifest: Manifest
    url: str


def update_dir() -> Path:
    """Папка для скачанного установщика (только путь, без создания)."""
    return Path(os.environ["LOCALAPPDATA"]) / DATA_DIR_NAME / "update"


def _release_file_url(version: str, name: str) -> str:
    return f"{RELEASES_URL}/download/v{version}/{name}"


def _notes_names(language: str) -> list[str]:
    """Файлы описания изменений по порядку: язык пользователя, английский, русский
    (`release-notes.md` — его же читают 0.3.x). Код языка попадает в адрес, поэтому
    берётся только из списка языков программы."""
    names = [f"release-notes.{language}.md"] if language in LANGUAGES else []
    names += [f"release-notes.{_NOTES_FALLBACK}.md", _NOTES_NAME]
    return list(dict.fromkeys(names))


def _notes(http: Http, version: str, language: str) -> str:
    """Список изменений — только для показа. Файла нет (или он слишком большой) — берётся
    следующий; не вышло ни с одним — пустой текст. Сбой сети — сразу пустой текст: ради
    описания окно обновления не ждёт новых попыток."""
    for name in _notes_names(language):
        try:
            raw = http.get(_release_file_url(version, name), max_bytes=_NOTES_MAX)
        except (FileNotFoundError, IntegrityError):
            continue
        except NetworkError:
            return ""
        return raw.decode("utf-8", errors="replace")
    return ""


def check_for_update(current: str, *, http: Http | None = None,
                     public_key: bytes = update_key.PUBLIC_KEY,
                     language: str = "ru") -> Update | None:
    """Возвращает проверенное обновление или None, если новее ничего нет. language — код
    языка программы: на нём (если есть) приходит описание изменений."""
    http = http or Http()
    try:
        manifest_bytes = http.get(LATEST_MANIFEST_URL, max_bytes=_MANIFEST_MAX)
    except FileNotFoundError:
        return None
    # Версия до проверки подписи нужна только чтобы решить, качать ли дальше:
    # подделка может лишь скрыть обновление, поставить ничего не сможет.
    version = manifest_version(manifest_bytes)
    if not is_newer(version, current):
        return None
    try:
        signature = http.get(_release_file_url(version, _SIGNATURE_NAME),
                             max_bytes=_SIGNATURE_MAX)
    except FileNotFoundError as e:
        raise IntegrityError("The release has no update signature") from e
    manifest = verify_manifest(manifest_bytes, signature, public_key)
    return Update(manifest.version, _notes(http, manifest.version, language), manifest,
                  _release_file_url(manifest.version, manifest.file))


def download_update(update: Update, dest_dir: Path, *, http: Http | None = None,
                    progress: Callable[[int, int], None] = lambda done, total: None,
                    cancelled: Callable[[], bool] = lambda: False) -> Path:
    """Очищает dest_dir, качает установщик и проверяет размер и SHA-256."""
    http = http or Http()
    shutil.rmtree(dest_dir, ignore_errors=True)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / update.manifest.file
    try:
        http.download(update.url, dest, max_bytes=update.manifest.size,
                      progress=progress, cancelled=cancelled)
    except FileNotFoundError as e:
        raise NetworkError("Installer not found on the server") from e
    digest = hashlib.sha256()
    with open(dest, "rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            digest.update(block)
    if dest.stat().st_size != update.manifest.size or digest.hexdigest() != update.manifest.sha256:
        dest.unlink(missing_ok=True)
        raise IntegrityError("Downloaded file failed verification")
    return dest
