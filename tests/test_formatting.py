from torrentclient.ui.formatting import format_eta, format_ratio, format_size, format_speed


def test_format_size():
    assert format_size(0) == "0 Б"
    assert format_size(1023) == "1023 Б"
    assert format_size(1536) == "1.5 КБ"
    assert format_size(6_549_825_126) == "6.1 ГБ"


def test_format_speed():
    assert format_speed(0) == "—"
    assert format_speed(8_598_323) == "8.2 МБ/с"


def test_format_eta():
    assert format_eta(None) == "—"
    assert format_eta(45) == "< 1 мин"
    assert format_eta(180) == "3 мин"
    assert format_eta(3_900) == "1 ч 5 мин"
    assert format_eta(183_600) == "2 д 3 ч"


def test_format_ratio():
    assert format_ratio(1.254) == "1.25"
