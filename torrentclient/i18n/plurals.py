"""Правила выбора формы слова по числу, общие для нескольких словарей."""
from __future__ import annotations


def slavic(n: int) -> int:
    """Три формы (русский, украинский): 0 — 1, 21, 101…; 1 — 2–4, 22–24…; 2 — остальные,
    в том числе 11–14."""
    n = abs(n)
    if n % 10 == 1 and n % 100 != 11:
        return 0
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return 1
    return 2


def one_other(n: int) -> int:
    """Две формы (английский, испанский, португальский, немецкий): 0 — ровно один; 1 —
    остальные, в том числе 0 («0 files»)."""
    return 0 if abs(n) == 1 else 1


def zero_one_other(n: int) -> int:
    """Две формы (французский): 0 — ноль и один («0 fichier», «1 fichier»); 1 — остальные."""
    return 0 if abs(n) <= 1 else 1
