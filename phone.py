"""Нормализация и проверка телефонов РФ."""
from __future__ import annotations

import re

PHONE_PROMPT = (
    "Введите номер в формате +7XXXXXXXXXX "
    "(можно 8XXXXXXXXXX или 9XXXXXXXXX — приведу сам)."
)


def normalize_phone(raw: str) -> str | None:
    """Вернуть +7XXXXXXXXXX или None, если номер мусорный."""
    text = (raw or "").strip()
    if not text:
        return None

    digits = re.sub(r"\D", "", text)
    if len(digits) == 11 and digits.startswith("8"):
        digits = "7" + digits[1:]
    elif len(digits) == 10:
        digits = "7" + digits
    elif len(digits) == 11 and digits.startswith("7"):
        pass
    else:
        return None

    if len(digits) != 11 or digits[0] != "7":
        return None

    # Мобильный/городской РФ: после 7 — 10 цифр, первая не 0
    if digits[1] == "0":
        return None

    return f"+{digits}"
