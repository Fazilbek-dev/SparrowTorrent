"""Окно «Скачиваем торрент…» (0.6.2): скачивание в фоне, отмена."""

import threading

from torrentclient.link_fetch import FetchCancelled, FetchError, Fetched, Route
from torrentclient.ui.link_fetch_dialog import LinkFetchDialog

URL = "https://example.com/a.torrent"


def test_result_arrives_and_dialog_closes(qtbot):
    calls = []

    def fetch(url, route, cancel=None):
        calls.append((url, route))
        return Fetched(torrent=b"d4:infodee")

    dlg = LinkFetchDialog(URL, Route("direct"), None, fetch=fetch)
    qtbot.addWidget(dlg)
    assert dlg.exec() == dlg.DialogCode.Accepted
    assert dlg.result == Fetched(torrent=b"d4:infodee")
    assert dlg.error is None
    assert calls == [(URL, Route("direct"))]


def test_error_closes_dialog(qtbot):
    def fetch(url, route, cancel=None):
        raise FetchError("HTTP 404")

    dlg = LinkFetchDialog(URL, Route("direct"), None, fetch=fetch)
    qtbot.addWidget(dlg)
    assert dlg.exec() == dlg.DialogCode.Rejected
    assert dlg.result is None
    assert dlg.error.reason == "HTTP 404"


def test_unexpected_error_becomes_fetch_error(qtbot):
    def fetch(url, route, cancel=None):
        raise ValueError("boom")

    dlg = LinkFetchDialog(URL, Route("direct"), None, fetch=fetch)
    qtbot.addWidget(dlg)
    dlg.exec()
    assert isinstance(dlg.error, FetchError)


def test_cancel_stops_the_download(qtbot):
    started = threading.Event()
    seen_cancel = []

    def fetch(url, route, cancel=None):
        started.set()
        cancel.wait(10)
        seen_cancel.append(cancel.is_set())
        raise FetchCancelled("cancelled")

    dlg = LinkFetchDialog(URL, Route("direct"), None, fetch=fetch)
    qtbot.addWidget(dlg)
    dlg.show()
    assert started.wait(5)
    dlg.cancel_button.click()
    assert isinstance(dlg.error, FetchCancelled)
    assert dlg.result is None
    dlg.join(5)
    assert seen_cancel == [True]
