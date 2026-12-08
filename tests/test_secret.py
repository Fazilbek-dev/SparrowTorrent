"""Пароль прокси через DPAPI Windows: шифр в base64, расшифровать может только эта учётная запись."""

import base64
import os

from torrentclient.secret import protect, unprotect


def test_roundtrip():
    assert unprotect(protect("пароль 🔑")) == "пароль 🔑"


def test_not_plain():
    blob = protect("secret")
    assert "secret" not in blob
    assert b"secret" not in base64.b64decode(blob)


def test_empty():
    assert protect("") == ""
    assert unprotect("") == ""


def test_garbage_gives_none():
    assert unprotect("not base64!") is None
    assert unprotect(base64.b64encode(os.urandom(64)).decode()) is None
