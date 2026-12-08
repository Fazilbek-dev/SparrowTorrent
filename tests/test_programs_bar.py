"""Полоса «в торренте есть программы» (окно добавления и вкладка «Файлы»)."""

from torrentclient.ui.programs_bar import ProgramsBar


def _bar(qtbot):
    bar = ProgramsBar()
    qtbot.addWidget(bar)
    return bar


def test_hidden_without_programs(qtbot):
    bar = _bar(qtbot)
    bar.set_state([], [], pending=True, offer_button=True)
    assert bar.isHidden()


def test_names_capped_at_three(qtbot):
    bar = _bar(qtbot)
    bar.set_state(["a.exe", "b.exe", "c.exe", "d.exe", "e.exe"], [], True, True)
    text = bar.programs_label.text()
    assert "a.exe, b.exe, c.exe" in text and "d.exe" not in text and "ещё 2" in text
    assert not bar.isHidden() and not bar.download_button.isHidden()
    assert bar.property("role") == "notice-warn"


def test_not_pending_says_will_download_without_button(qtbot):
    bar = _bar(qtbot)
    bar.set_state(["a.exe"], [], pending=False, offer_button=False)
    assert "будут скачаны" in bar.programs_label.text()
    assert bar.download_button.isHidden()


def test_disguised_is_red_and_named(qtbot):
    bar = _bar(qtbot)
    bar.set_state([], ["фильм.mp4.exe"], pending=False, offer_button=False)
    assert not bar.isHidden()
    assert bar.programs_label.isHidden()
    assert "фильм.mp4.exe" in bar.disguised_label.text()
    assert bar.property("role") == "notice-bad"


def test_button_emits(qtbot):
    bar = _bar(qtbot)
    bar.set_state(["a.exe"], [], True, True)
    with qtbot.waitSignal(bar.download_requested, timeout=1000):
        bar.download_button.click()
