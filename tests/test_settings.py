from torrentclient.settings import Settings
from torrentclient.storage import Storage


def test_settings_roundtrip(tmp_path):
    st = Storage(tmp_path)
    s = Settings(upload_limit_kib=512, enable_lsd=True)
    st.save_settings(s)
    assert st.load_settings() == s


def test_settings_unknown_and_bad_types_fall_back():
    s = Settings.from_dict({"upload_limit_kib": "много", "encryption": "xor", "zzz": 1})
    assert s.upload_limit_kib == 0 and s.encryption == "prefer"


def test_bool_is_not_accepted_as_int():
    assert Settings.from_dict({"listen_port": True}).listen_port == 0


def test_corrupt_settings_file_renamed_and_defaults_used(tmp_path):
    (tmp_path / "settings.json").write_text('{"upload_lim', encoding="utf-8")
    assert Storage(tmp_path).load_settings() == Settings()
    assert (tmp_path / "settings.json.bad").exists()


def test_non_object_settings_file_uses_defaults(tmp_path):
    (tmp_path / "settings.json").write_text("[1, 2]", encoding="utf-8")
    assert Storage(tmp_path).load_settings() == Settings()
    assert (tmp_path / "settings.json.bad").exists()


def test_missing_settings_file_gives_defaults(tmp_path):
    assert Storage(tmp_path).load_settings() == Settings()


def test_update_settings_defaults_and_bad_types():
    assert Settings().auto_check_updates is False
    s = Settings.from_dict({"auto_check_updates": "yes", "last_update_check": 1.5})
    assert s.auto_check_updates is False and s.last_update_check == 0
    assert s.skipped_version == ""


def test_new_settings_defaults_and_old_file(tmp_path):
    s = Settings.from_dict({"download_dir": "D:\\x"})  # как settings.json от 0.2.1
    assert (s.theme, s.accent, s.large_text, s.create_subfolder, s.sort_mode) == \
        ("dark", "teal", False, True, "newest")


def test_literal_fields_reject_unknown_values():
    s = Settings.from_dict({"theme": "neon", "accent": "red", "sort_mode": 3, "theme2": 1})
    assert (s.theme, s.accent, s.sort_mode) == ("dark", "teal", "newest")
    assert Settings.from_dict({"theme": "system"}).theme == "system"


def test_language_defaults():
    assert Settings.from_dict({"download_dir": "D:\\x"}).language == "ru"  # обновление с 0.3.x
    assert Settings().language == "system"                                # первый запуск
    assert Settings.from_dict({"language": "xx"}).language == "system"
    assert Settings.from_dict({"language": 3}).language == "system"
    assert Settings.from_dict({"language": "de"}).language == "de"
    assert Settings.from_dict({"language": "system"}).language == "system"


def test_language_roundtrip_and_first_run(tmp_path):
    st = Storage(tmp_path)
    assert st.load_settings().language == "system"  # файла нет — первый запуск
    st.save_settings(Settings(language="ja"))
    assert st.load_settings().language == "ja"


def test_hide_address_defaults_and_bad_mode():
    s = Settings()
    assert (s.hide_mode, s.vpn_adapter, s.vpn_adapter_name) == ("off", "", "")
    assert (s.proxy_host, s.proxy_port, s.proxy_user, s.proxy_password) == ("", 0, "", "")
    assert s.anonymous_mode is False
    assert Settings.from_dict({"hide_mode": "bad"}).hide_mode == "off"
    assert Settings.from_dict({"hide_mode": "vpn", "proxy_port": 1080}).hide_mode == "vpn"
    assert Settings.from_dict({"proxy_password": "QUJD"}).to_dict()["proxy_password"] == "QUJD"


def test_calm_work_defaults_and_bad_values():
    s = Settings()
    assert (s.quiet_down_kib, s.quiet_up_kib) == (1024, 205)
    assert (s.quiet_schedule, s.quiet_from, s.quiet_to, s.quiet_days) == (False, "09:00", "18:00", 31)
    assert (s.quiet_manual, s.quiet_manual_until) == ("", 0)
    assert (s.seed_limit, s.seed_after) == ("none", "pause")
    bad = Settings.from_dict({"quiet_manual": "bad", "seed_limit": "bad", "seed_after": "x"})
    assert (bad.quiet_manual, bad.seed_limit, bad.seed_after) == ("", "none", "pause")


def test_import_offered_roundtrip(tmp_path):
    assert Settings().import_offered is False
    st = Storage(tmp_path)
    st.save_settings(Settings(import_offered=True))
    assert st.load_settings().import_offered is True
    assert Settings.from_dict({"import_offered": "да"}).import_offered is False
