"""Спокойная работа в движке: тихие ограничения, «Раздавать до…», просмотр во время загрузки."""

from torrentclient.engine import _settings_pack
from torrentclient.settings import Settings

KIB = 1024


# --- тихий режим ---

def test_quiet_limits_replace_normal_ones():
    s = Settings(listen_port=50000, download_limit_kib=500, upload_limit_kib=100,
                 quiet_down_kib=1024, quiet_up_kib=205)
    p = _settings_pack(s, quiet=True)
    assert (p["download_rate_limit"], p["upload_rate_limit"]) == (1024 * KIB, 205 * KIB)
    p = _settings_pack(s)
    assert (p["download_rate_limit"], p["upload_rate_limit"]) == (500 * KIB, 100 * KIB)


def test_quiet_zero_means_no_limit():
    s = Settings(listen_port=50000, download_limit_kib=500, quiet_down_kib=0)
    assert _settings_pack(s, quiet=True)["download_rate_limit"] == 0


def test_engine_set_quiet(make_engine):
    e = make_engine("data", Settings(quiet_down_kib=1024, quiet_up_kib=205,
                                     download_limit_kib=300))
    assert e.quiet is False
    e.set_quiet(True)
    assert e.quiet is True
    assert e._ses.get_settings()["download_rate_limit"] == 1024 * KIB
    e.apply_settings(Settings(listen_port=e._settings.listen_port, quiet_down_kib=2048))
    assert e._ses.get_settings()["download_rate_limit"] == 2048 * KIB
    e.set_quiet(False)
    assert e._ses.get_settings()["download_rate_limit"] == 0
