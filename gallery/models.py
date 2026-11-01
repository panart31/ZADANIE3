# -*- coding: utf-8 -*-
"""Модели галереи: работа, запись журнала и проверка полей."""

import math
from dataclasses import dataclass
from datetime import datetime

from .exceptions import ValidationError

STYLES = (
    "Живопись",
    "Графика",
    "Скульптура",
    "Фотография",
    "Цифровое искусство",
)

STATUSES = ("В экспозиции", "В запаснике")
MIN_YEAR = 1000
MAX_YEAR = datetime.now().year


def format_price(value):
    """Стоимость с пробелами между тысячами и запятой в дробной части."""
    return f"{value:,.2f}".replace(",", " ").replace(".", ",")


class Artwork:
    """Работа в галерее."""

    def __init__(self, title, author, year, style, technique, size, price,
                 status="В запаснике", inventory="", artwork_id=None,
                 created=None):
        self.title = title
        self.author = author
        self.year = year
        self.style = style
        self.technique = technique
        self.size = size
        self.price = price
        self.status = status
        self.inventory = inventory
        self.artwork_id = artwork_id
        self.created = created or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # все текстовые поля проверяются одной функцией
    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        self._title = self._check_text(value, "название")

    @property
    def author(self):
        return self._author

    @author.setter
    def author(self, value):
        self._author = self._check_text(value, "автор")

    @property
    def year(self):
        return self._year

    @year.setter
    def year(self, value):
        # bool в python тоже считается int, поэтому его проверяем отдельно
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValidationError("год должен быть целым числом")
        # год не может быть раньше 1000 и позже текущего года
        if not (MIN_YEAR <= value <= MAX_YEAR):
            raise ValidationError(f"год должен быть от {MIN_YEAR} до {MAX_YEAR}")
        self._year = value

    @property
    def technique(self):
        return self._technique

    @technique.setter
    def technique(self, value):
        self._technique = self._check_optional(value, "техника", 80)

    @property
    def size(self):
        return self._size

    @size.setter
    def size(self, value):
        self._size = self._check_optional(value, "размер", 40)

    @property
    def inventory(self):
        return self._inventory

    @inventory.setter
    def inventory(self, value):
        # номер может быть пустым, если работа ещё не поставлена на учёт
        self._inventory = self._check_optional(value, "инвентарный номер", 30)

    @property
    def style(self):
        return self._style

    @style.setter
    def style(self, value):
        # стиль выбирается только из справочника
        if value not in STYLES:
            raise ValidationError("неизвестный стиль")
        self._style = value

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        # nan и бесконечность не дадут нормально посчитать сумму
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValidationError("оценка должна быть числом")
        if not math.isfinite(value) or value < 0:
            raise ValidationError("оценка должна быть неотрицательным числом")
        self._price = float(value)

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        if value not in STATUSES:
            raise ValidationError("неизвестный статус работы")
        self._status = value

    @property
    def price_text(self):
        return format_price(self.price)

    # общая проверка текстовых полей
    @staticmethod
    def _check_text(value, field, limit=120):
        if not isinstance(value, str):
            raise ValidationError(f"{field} должен быть строкой")
        value = value.strip()
        if not value:
            raise ValidationError(f"{field} не может быть пустым")
        if len(value) > limit:
            raise ValidationError(f"{field} длиннее {limit} символов")
        return value

    @staticmethod
    def _check_optional(value, field, limit):
        # техника, размер и номер могут быть пустыми, но длину всё равно смотрим
        if value is None:
            value = ""
        if not isinstance(value, str):
            raise ValidationError(f"{field} должен быть строкой")
        value = value.strip()
        if len(value) > limit:
            raise ValidationError(f"{field} длиннее {limit} символов")
        return value

    def __str__(self):
        # пустые технику и размер в строку не выводим
        extra = ", ".join(part for part in (self.technique, self.size) if part)
        if extra:
            extra = ", " + extra
        return (f"«{self.title}» — {self.author}, {self.year}, {self.style}"
                f"{extra}, {self.price_text} руб. ({self.status})")

    def __repr__(self):
        return (f"Artwork(id={self.artwork_id}, title={self.title!r}, "
                f"author={self.author!r}, year={self.year})")

    def __eq__(self, other):
        if not isinstance(other, Artwork):
            return NotImplemented
        return (self.title == other.title and self.author == other.author
                and self.year == other.year and self.style == other.style
                and self.technique == other.technique
                and self.size == other.size
                and self.inventory == other.inventory
                and self.price == other.price and self.status == other.status)


@dataclass
class Activity:
    """Запись журнала действий."""

    action: str
    details: str
    created: str
    activity_id: int | None = None

    def __str__(self):
        return f"{self.created} {self.action}: {self.details}"
