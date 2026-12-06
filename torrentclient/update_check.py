"""Логика проверки обновления без сети: версии и подписанный манифест."""
import json
import re
from dataclasses import dataclass

from torrentclient import ed25519

CHECK_INTERVAL = 86400
FIRST_CHECK_DELAY_MS = 60_000

_VERSION_RE = re.compile(r"[0-9]+(\.[0-9]+){1,3}")
_FILE_RE = re.compile(r"TorrentClient-Setup-[0-9]+(\.[0-9]+){1,3}\.exe")
_SHA256_RE = re.compile(r"[0-9a-f]{64}")
_MAX_SIZE = 300 * 2**20
_MANIFEST_KEYS = {"version", "file", "sha256", "size"}


class UpdateError(Exception):
    """Базовая ошибка обновления."""


class NetworkError(UpdateError):
    """Нет связи или ответ сервера не получен."""


class IntegrityError(UpdateError):
    """Данные не прошли проверку формата, подписи или хеша."""


class UpdateCancelled(UpdateError):
    """Пользователь отменил обновление."""


def parse_version(s: str) -> tuple[int, ...]:
    if not isinstance(s, str) or not _VERSION_RE.fullmatch(s):
        raise ValueError(f"Неверный формат версии: {s!r}")
    return tuple(int(part) for part in s.split("."))


def is_newer(candidate: str, current: str) -> bool:
    return parse_version(candidate) > parse_version(current)


@dataclass(frozen=True)
class Manifest:
    version: str
    file: str
    sha256: str
    size: int


def manifest_version(data: bytes) -> str:
    """Версия из ещё не проверенного манифеста; неверный формат — IntegrityError."""
    try:
        obj = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as e:
        raise IntegrityError("Манифест обновления повреждён") from e
    version = obj.get("version") if isinstance(obj, dict) else None
    if not (isinstance(version, str) and _VERSION_RE.fullmatch(version)):
        raise IntegrityError("Неверная версия в манифесте")
    return version


def verify_manifest(data: bytes, signature: bytes, public: bytes) -> Manifest:
    """Сначала подпись, потом JSON и формат каждого поля."""
    if not ed25519.verify(public, data, signature):
        raise IntegrityError("Подпись обновления неверна")
    try:
        obj = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as e:
        raise IntegrityError("Манифест обновления повреждён") from e
    if not isinstance(obj, dict) or set(obj) != _MANIFEST_KEYS:
        raise IntegrityError("Неверный состав манифеста обновления")
    version, file, sha256, size = obj["version"], obj["file"], obj["sha256"], obj["size"]
    if not (isinstance(version, str) and _VERSION_RE.fullmatch(version)):
        raise IntegrityError("Неверная версия в манифесте")
    if not (isinstance(file, str) and _FILE_RE.fullmatch(file)):
        raise IntegrityError("Неверное имя файла в манифесте")
    if not (isinstance(sha256, str) and _SHA256_RE.fullmatch(sha256)):
        raise IntegrityError("Неверная контрольная сумма в манифесте")
    if not (isinstance(size, int) and not isinstance(size, bool) and 1 <= size <= _MAX_SIZE):
        raise IntegrityError("Неверный размер в манифесте")
    return Manifest(version, file, sha256, size)


def check_due(enabled: bool, last_check: int, now: int) -> bool:
    # Часы переведены назад (last_check в будущем): проверка не должна застревать.
    return bool(enabled) and (now < last_check or now - last_check >= CHECK_INTERVAL)
