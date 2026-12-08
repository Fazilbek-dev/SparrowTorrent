"""Пароль прокси: шифрование Windows для текущего пользователя (DPAPI). Без Qt.

В `settings.json` лежит только шифр в base64; расшифровать его может только эта учётная запись
на этом компьютере. Пустой текст — пустой шифр (пароля нет).
"""

from __future__ import annotations

import base64
import binascii
import ctypes
from ctypes import wintypes

CRYPTPROTECT_UI_FORBIDDEN = 0x1


class _Blob(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]


def _crypt(name: str, data: bytes) -> bytes | None:
    """CryptProtectData или CryptUnprotectData; None — Windows отказала."""
    fn = getattr(ctypes.WinDLL("crypt32", use_last_error=True), name)
    fn.argtypes = [ctypes.POINTER(_Blob), ctypes.c_void_p, ctypes.POINTER(_Blob),
                   ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(_Blob)]
    fn.restype = wintypes.BOOL
    buf = ctypes.create_string_buffer(data, len(data))
    src = _Blob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    out = _Blob()
    if not fn(ctypes.byref(src), None, None, None, None, CRYPTPROTECT_UI_FORBIDDEN,
              ctypes.byref(out)):
        return None
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(ctypes.cast(out.pbData, ctypes.c_void_p))


def protect(text: str) -> str:
    """Шифр текста в base64 (пустой текст — пустая строка)."""
    if not text:
        return ""
    data = _crypt("CryptProtectData", text.encode("utf-8"))
    if data is None:
        raise OSError(ctypes.get_last_error(), "CryptProtectData failed")
    return base64.b64encode(data).decode("ascii")


def unprotect(blob: str) -> str | None:
    """Текст из шифра; пустой шифр — пустая строка; None — расшифровать не удалось (другая
    учётная запись или компьютер, повреждённые данные)."""
    if not blob:
        return ""
    try:
        data = base64.b64decode(blob, validate=True)
    except (binascii.Error, ValueError):
        return None
    plain = _crypt("CryptUnprotectData", data)
    if plain is None:
        return None
    try:
        return plain.decode("utf-8")
    except UnicodeDecodeError:
        return None
