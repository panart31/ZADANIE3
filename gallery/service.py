# -*- coding: utf-8 -*-
"""Бизнес-логика галереи: добавление, статусы, статистика и экспорт."""

import csv  # запись каталога в файл с разделителями
from datetime import date, timedelta  # нужны для графика по дням

from .exceptions import (
    ArtworkNotFoundError,
    DuplicateArtworkError,
    ExportError,
    ValidationError,
)
from .models import STYLES, STATUSES, Artwork


class GalleryService:
    """Операции над каталогом работ."""

    def __init__(self, storage):
        # Хранилище передаётся снаружи: так его можно подменить на тестовое.
        self.storage = storage

    def add_artwork(self, title, author, year, style, technique, size, price,
                    status="В запаснике", inventory=""):
        """Добавить работу и записать действие в журнал."""
        # Artwork сам проверит все поля в своих сеттерах.
        artwork = Artwork(title=title, author=author, year=year, style=style,
                          technique=technique, size=size, price=price,
                          status=status, inventory=inventory)
        # Одинаковые название и автор считаю дубликатом.
        if self.storage.find_by_title_author(artwork.title, artwork.author):
            raise DuplicateArtworkError("такая работа уже есть в каталоге")
        # После сохранения база возвращает номер, записываю его в объект.
        artwork.artwork_id = self.storage.add_artwork(artwork)
        # Каждое изменение каталога попадает в журнал действий.
        self.storage.add_activity("Добавление", f"{artwork.title} — {artwork.author}")
        return artwork

    def remove_artwork(self, artwork_id):
        """Удалить работу по id."""
        # Сначала проверяю, что работа вообще есть: без неё удалять нечего.
        artwork = self.storage.get_artwork(artwork_id)
        if artwork is None:
            raise ArtworkNotFoundError("работа не найдена")
        # delete_artwork возвращает True, если строка действительно удалилась.
        if not self.storage.delete_artwork(artwork_id):
            raise ArtworkNotFoundError("работа не найдена")
        self.storage.add_activity("Удаление", f"{artwork.title} — {artwork.author}")

    def set_status(self, artwork_id, status):
        """Перевести работу в другой статус."""
        # Статус должен быть из справочника, иначе в базе появится мусор.
        if status not in STATUSES:
            raise ValidationError("неизвестный статус работы")
        artwork = self.storage.get_artwork(artwork_id)
        if artwork is None:
            raise ArtworkNotFoundError("работа не найдена")
        # Если статус уже такой, ничего не меняю и не пишу лишнюю запись в журнал.
        if artwork.status == status:
            return artwork
        if not self.storage.update_status(artwork_id, status):
            raise ArtworkNotFoundError("работа не найдена")
        # Обновляю поле у объекта, чтобы вернуть актуальные данные.
        artwork.status = status
        self.storage.add_activity("Статус", f"{artwork.title}: {status}")
        return artwork

    def get_artwork(self, artwork_id):
        """Получить работу по id."""
        return self.storage.get_artwork(artwork_id)

    def list_artworks(self, style=None, search=""):
        """Список работ с фильтром по стилю и поиском."""
        return self.storage.list_artworks(style, search)

    def activities(self, limit=50):
        """Последние действия для журнала."""
        return self.storage.list_activities(limit)

    def stats(self):
        """Количество работ и общая оценка."""
        # Беру весь каталог и считаю сводку прямо в Python.
        artworks = self.storage.list_artworks()
        return {
            "total": len(artworks),
            # sum(1 for ...) считает, сколько работ подходит под условие.
            "exhibited": sum(1 for item in artworks if item.status == "В экспозиции"),
            "stored": sum(1 for item in artworks if item.status == "В запаснике"),
            "total_price": sum(item.price for item in artworks),
        }

    def style_counts(self):
        """Сколько работ в каждом стиле."""
        # Начинаю со всех стилей по нулям, чтобы в ответе не было пропусков.
        counts = {style: 0 for style in STYLES}
        for artwork in self.storage.list_artworks():
            # +1 к счётчику того стиля, который указан у работы.
            counts[artwork.style] += 1
        return counts

    def activity_by_day(self, days=7):
        """Количество действий по дням для графика."""
        today = date.today()
        # Первый день периода: например, для 7 дней это сегодня минус 6.
        first_day = today - timedelta(days=days - 1)
        counts = {}
        # Для недельного графика достаточно последних 1000 записей журнала.
        for activity in self.storage.list_activities(1000):
            # Дата хранится как «2026-12-05 14:20:11», беру первые 10 символов.
            day = activity.created[:10]
            counts[day] = counts.get(day, 0) + 1
        result = []
        # Иду по дням периода по порядку, чтобы на графике не было дыр.
        for offset in range(days):
            day = first_day + timedelta(days=offset)
            key = day.strftime("%Y-%m-%d")
            result.append({
                "label": day.strftime("%d.%m"),  # подпись по-русски: 05.12
                "count": counts.get(key, 0),  # в этот день действий не было
            })
        return result

    def export_csv(self, path):
        """Сохранить каталог в CSV: все поля и строка с итогом."""
        artworks = self.storage.list_artworks()
        total = sum(artwork.price for artwork in artworks)
        try:
            # utf-8-sig нужен, чтобы Excel правильно открыл русские буквы.
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                # В русском Excel разделитель — точка с запятой, а не запятая.
                writer = csv.writer(file, delimiter=";")
                # Первая строка файла — заголовки столбцов.
                writer.writerow([
                    "ID", "Название", "Автор", "Год", "Стиль", "Техника",
                    "Размер", "Инв. номер", "Оценка, руб.", "Статус",
                    "Добавлено",
                ])
                for artwork in artworks:
                    # Число пишу без пробелов между тысячами, иначе Excel
                    # посчитает столбец текстом.
                    writer.writerow([
                        artwork.artwork_id, artwork.title, artwork.author,
                        artwork.year, artwork.style, artwork.technique,
                        artwork.size, artwork.inventory,
                        f"{artwork.price:.2f}".replace(".", ","),
                        artwork.status, artwork.created,
                    ])
                # Итог отдельной строкой, чтобы не считать сумму вручную.
                writer.writerow(["", "Итого", "", "", "", "", "", "",
                                 f"{total:.2f}".replace(".", ","),
                                 f"работ: {len(artworks)}", ""])
        except OSError as error:
            # Если папка недоступна или файл занят, сообщаю понятным текстом.
            raise ExportError(f"не удалось сохранить файл: {error}") from error
        self.storage.add_activity("Экспорт", f"CSV, работ: {len(artworks)}")

    def close(self):
        """Закрыть хранилище, когда приложение завершилось."""
        self.storage.close()
