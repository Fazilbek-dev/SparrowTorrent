"""Сетевой модуль самообновления: единственное место, где программа ходит в сеть
(кроме BitTorrent). Только https и только хосты GitHub."""
import hashlib
import http.client
import json
import os
import shutil
import ssl
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from torrentclient import update_key
from torrentclient.update_check import (
    IntegrityError, Manifest, NetworkError, UpdateCancelled, is_newer,
    parse_release, verify_manifest,
)

API_URL = "https://api.github.com/repos/Fazilbek-dev/TorrentClient/releases/latest"
USER_AGENT = "TorrentClient-updater"
TIMEOUT = 30
CHUNK = 64 * 1024

_API_MAX = 2**20
_MANIFEST_MAX = 64 * 1024
_SIGNATURE_MAX = 1024
_MANIFEST_NAME = "update.json"
_SIGNATURE_NAME = "update.json.sig"
_HOSTS = {"api.github.com", "github.com"}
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
        raise NetworkError(f"Неверный адрес: {url!r}") from e
    if any(c in parts.netloc for c in ("@", "\\", "%")):
        raise NetworkError(f"Недопустимый адрес: {url!r}")
    if parts.scheme != "https" or not host:
        raise NetworkError(f"Разрешён только https: {url!r}")
    if port not in (None, 443):
        raise NetworkError(f"Недопустимый порт: {url!r}")
    if ".." in host:
        raise NetworkError(f"Недопустимый хост: {host!r}")
    if host not in _HOSTS and not host.endswith(_HOST_SUFFIX):
        raise NetworkError(f"Недопустимый хост: {host!r}")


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
            raise NetworkError(f"Сервер ответил кодом {e.code}") from e
        except _NET_ERRORS as e:
            raise NetworkError("Нет связи с сервером") from e

    def get(self, url: str, *, max_bytes: int) -> bytes:
        with self._open(url) as resp:
            total = _content_length(resp)
            try:
                data = resp.read(max_bytes + 1)
            except _NET_ERRORS as e:
                raise NetworkError("Обрыв связи") from e
        if len(data) > max_bytes:
            raise IntegrityError("Ответ сервера слишком большой")
        if total and len(data) != total:
            raise NetworkError("Соединение оборвано до конца ответа")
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
                            raise NetworkError("Обрыв связи") from e
                        if not block:
                            break
                        done += len(block)
                        if done > max_bytes:
                            raise IntegrityError("Файл больше заявленного размера")
                        f.write(block)
                        progress(done, total)
                        if cancelled():
                            raise UpdateCancelled("Обновление отменено")
                if total and done != total:
                    raise NetworkError("Соединение оборвано до конца файла")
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
    return Path(os.environ["LOCALAPPDATA"]) / "TorrentClient" / "update"


def check_for_update(current: str, *, http: Http | None = None,
                     public_key: bytes = update_key.PUBLIC_KEY) -> Update | None:
    """Возвращает проверенное обновление или None, если новее ничего нет."""
    http = http or Http()
    try:
        raw = http.get(API_URL, max_bytes=_API_MAX)
    except FileNotFoundError:
        return None
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as e:
        raise IntegrityError("Неверный ответ о выпуске") from e
    if not isinstance(data, dict):
        raise IntegrityError("Неверный ответ о выпуске")
    release = parse_release(data)
    if not is_newer(release.version, current):
        return None

    try:
        manifest_asset = release.assets[_MANIFEST_NAME]
        signature_asset = release.assets[_SIGNATURE_NAME]
    except KeyError as e:
        raise IntegrityError("В выпуске нет манифеста или подписи") from e
    try:
        manifest_bytes = http.get(manifest_asset.url, max_bytes=_MANIFEST_MAX)
        signature = http.get(signature_asset.url, max_bytes=_SIGNATURE_MAX)
    except FileNotFoundError as e:
        raise IntegrityError("Файлы манифеста недоступны") from e
    manifest = verify_manifest(manifest_bytes, signature, public_key)
    if manifest.version != release.version:
        raise IntegrityError("Версия манифеста не совпадает с тегом выпуска")
    installer = release.assets.get(manifest.file)
    if installer is None or installer.size != manifest.size:
        raise IntegrityError("Файл из манифеста не найден в выпуске")
    return Update(release.version, release.notes, manifest, installer.url)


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
        raise NetworkError("Установщик не найден на сервере") from e
    digest = hashlib.sha256()
    with open(dest, "rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            digest.update(block)
    if dest.stat().st_size != update.manifest.size or digest.hexdigest() != update.manifest.sha256:
        dest.unlink(missing_ok=True)
        raise IntegrityError("Скачанный файл не прошёл проверку")
    return dest
