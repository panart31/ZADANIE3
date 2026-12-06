# -*- coding: utf-8 -*-
"""Модели галереи: работа, запись журнала и проверка полей."""

import math  # math.isfinite отсекает NaN и бесконечность в цене
from dataclasses import dataclass  # удобный класс для простой записи журнала
from datetime import datetime  # текущая дата нужна годам и журналу

from .exceptions import ValidationError

# Справочник стилей: работа может иметь только один из этих стилей.
STYLES = (
    "Живопись",
    "Графика",
    "Скульптура",
    "Фотография",
    "Цифровое искусство",
)

# Работа либо в экспозиции, либо в запаснике.
STATUSES = ("В экспозиции", "В запаснике")
MIN_YEAR = 1000  # раньше этого года работ не бывает
MAX_YEAR = datetime.now().year  # будущие годы тоже не принимаю


def format_price(value):
    """Стоимость с пробелами между тысячами и запятой в дробной части."""
    # :,.2f сначала ставит запятые, потом заменяю их на пробелы, а точку на запятую.
    return f"{value:,.2f}".replace(",", " ").replace(".", ",")


class Artwork:
    """Работа в галерее."""

    def __init__(self, title, author, year, style, technique, size, price,
                 status="В запаснике", inventory="", artwork_id=None,
                 created=None):
        # Каждое присваивание проходит через property и проверку значения.
        self.title = title
        self.author = author
        self.year = year
        self.style = style
        self.technique = technique
        self.size = size
        self.price = price
        self.status = status
        self.inventory = inventory
        # id появляется только после записи в базу, поэтому по умолчанию None.
        self.artwork_id = artwork_id
        # Дата создания берётся из базы, а для новой работы — текущая.
        self.created = created or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # все текстовые поля проверяются одной функцией
    @property
    def title(self):
        """Название работы."""
        return self._title

    @title.setter
    def title(self, value):
        # Название обязательно и не длиннее 120 символов.
        self._title = self._check_text(value, "название")

    @property
    def author(self):
        """Автор работы."""
        return self._author

    @author.setter
    def author(self, value):
        self._author = self._check_text(value, "автор")

    @property
    def year(self):
        """Год создания."""
        return self._year

    @year.setter
    def year(self, value):
        # bool в python тоже считается int, поэтому его проверяю отдельно.
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValidationError("год должен быть целым числом")
        # Год не может быть раньше 1000 и позже текущего года.
        if not (MIN_YEAR <= value <= MAX_YEAR):
            raise ValidationError(f"год должен быть от {MIN_YEAR} до {MAX_YEAR}")
        self._year = value

    @property
    def technique(self):
        """Техника исполнения: масло, акварель и так далее."""
        return self._technique

    @technique.setter
    def technique(self, value):
        # Поле необязательное, поэтому проверка отдельная — без требования заполнить.
        self._technique = self._check_optional(value, "техника", 80)

    @property
    def size(self):
        """Размер работы в сантиметрах."""
        return self._size

    @size.setter
    def size(self, value):
        self._size = self._check_optional(value, "размер", 40)

    @property
    def inventory(self):
        """Инвентарный номер."""
        return self._inventory

    @inventory.setter
    def inventory(self, value):
        # Номер может быть пустым, если работа ещё не поставлена на учёт.
        self._inventory = self._check_optional(value, "инвентарный номер", 30)

    @property
    def style(self):
        """Стиль работы из справочника STYLES."""
        return self._style

    @style.setter
    def style(self, value):
        # Стиль выбирается только из справочника, произвольный текст не принимаю.
        if value not in STYLES:
            raise ValidationError("неизвестный стиль")
        self._style = value

    @property
    def price(self):
        """Оценочная стоимость в рублях."""
        return self._price

    @price.setter
    def price(self, value):
        # bool и строки не являются ценой.
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValidationError("оценка должна быть числом")
        # NaN и бесконечность не дадут нормально посчитать сумму по каталогу.
        if not math.isfinite(value) or value < 0:
            raise ValidationError("оценка должна быть неотрицательным числом")
        self._price = float(value)

    @property
    def status(self):
        """Статус: в экспозиции или в запаснике."""
        return self._status

    @status.setter
    def status(self, value):
        if value not in STATUSES:
            raise ValidationError("неизвестный статус работы")
        self._status = value

    @property
    def price_text(self):
        """Цена в виде строки с пробелами между тысячами."""
        # Это вычисляемое свойство, его нельзя присвоить.
        return format_price(self.price)

    # общая проверка текстовых полей
    @staticmethod
    def _check_text(value, field, limit=120):
        """Проверяю обязательное текстовое поле и обрезаю пробелы по краям."""
        # Поле должно быть строкой, иначе получится непонятная запись.
        if not isinstance(value, str):
            raise ValidationError(f"{field} должен быть строкой")
        # strip убирает пробелы по краям: « Роза» и «Роза» — одно и то же.
        value = value.strip()
        # Пустое значение не пропускаю.
        if not value:
            raise ValidationError(f"{field} не может быть пустым")
        # Слишком длинный текст не влезет в базу и в интерфейс.
        if len(value) > limit:
            raise ValidationError(f"{field} длиннее {limit} символов")
        return value

    @staticmethod
    def _check_optional(value, field, limit):
        """Проверяю необязательное поле: пустое можно, слишком длинное нельзя."""
        # None считаю пустой строкой, чтобы не хранить в базе null.
        if value is None:
            value = ""
        if not isinstance(value, str):
            raise ValidationError(f"{field} должен быть строкой")
        value = value.strip()
        if len(value) > limit:
            raise ValidationError(f"{field} длиннее {limit} символов")
        return value

    def __str__(self):
        """Строка для печати в списке работ."""
        # Пустые технику и размер в строку не вывожу, чтобы не было лишних запятых.
        extra = ", ".join(part for part in (self.technique, self.size) if part)
        if extra:
            extra = ", " + extra
        return (f"«{self.title}» — {self.author}, {self.year}, {self.style}"
                f"{extra}, {self.price_text} руб. ({self.status})")

    def __repr__(self):
        """Короткое представление для отладки: только главные поля."""
        return (f"Artwork(id={self.artwork_id}, title={self.title!r}, "
                f"author={self.author!r}, year={self.year})")

    def __eq__(self, other):
        """Сравниваю работы по всем содержательным полям, кроме id и даты."""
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

    action: str  # что сделали: добавление, удаление, смена статуса
    details: str  # подробности: название работы и автор
    created: str  # когда это произошло
    activity_id: int | None = None  # номер записи, появляется после сохранения

    def __str__(self):
        # Одна строка журнала: время, действие и подробности.
        return f"{self.created} {self.action}: {self.details}"
