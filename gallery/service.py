# -*- coding: utf-8 -*-
"""Бизнес-логика галереи: добавление, статусы, статистика и экспорт."""

import csv
from datetime import date, timedelta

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
        self.storage = storage

    def add_artwork(self, title, author, year, style, technique, size, price,
                    status="В запаснике", inventory=""):
        """Добавить работу и записать действие в журнал."""
        artwork = Artwork(title=title, author=author, year=year, style=style,
                          technique=technique, size=size, price=price,
                          status=status, inventory=inventory)
        # одинаковые название и автор считаем дубликатом
        if self.storage.find_by_title_author(artwork.title, artwork.author):
            raise DuplicateArtworkError("такая работа уже есть в каталоге")
        artwork.artwork_id = self.storage.add_artwork(artwork)
        self.storage.add_activity("Добавление", f"{artwork.title} — {artwork.author}")
        return artwork

    def remove_artwork(self, artwork_id):
        """Удалить работу по id."""
        artwork = self.storage.get_artwork(artwork_id)
        if artwork is None:
            raise ArtworkNotFoundError("работа не найдена")
        if not self.storage.delete_artwork(artwork_id):
            raise ArtworkNotFoundError("работа не найдена")
        self.storage.add_activity("Удаление", f"{artwork.title} — {artwork.author}")

    def set_status(self, artwork_id, status):
        """Перевести работу в другой статус."""
        if status not in STATUSES:
            raise ValidationError("неизвестный статус работы")
        artwork = self.storage.get_artwork(artwork_id)
        if artwork is None:
            raise ArtworkNotFoundError("работа не найдена")
        if artwork.status == status:
            return artwork
        if not self.storage.update_status(artwork_id, status):
            raise ArtworkNotFoundError("работа не найдена")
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
        artworks = self.storage.list_artworks()
        return {
            "total": len(artworks),
            "exhibited": sum(1 for item in artworks if item.status == "В экспозиции"),
            "stored": sum(1 for item in artworks if item.status == "В запаснике"),
            "total_price": sum(item.price for item in artworks),
        }

    def style_counts(self):
        """Сколько работ в каждом стиле."""
        counts = {style: 0 for style in STYLES}
        for artwork in self.storage.list_artworks():
            counts[artwork.style] += 1
        return counts

    def activity_by_day(self, days=7):
        """Количество действий по дням для графика."""
        today = date.today()
        first_day = today - timedelta(days=days - 1)
        counts = {}
        # для недельного графика достаточно последних 1000 записей
        for activity in self.storage.list_activities(1000):
            day = activity.created[:10]
            counts[day] = counts.get(day, 0) + 1
        result = []
        for offset in range(days):
            day = first_day + timedelta(days=offset)
            key = day.strftime("%Y-%m-%d")
            result.append({
                "label": day.strftime("%d.%m"),
                "count": counts.get(key, 0),
            })
        return result

    def export_csv(self, path):
        """Сохранить каталог в CSV: все поля и строка с итогом."""
        artworks = self.storage.list_artworks()
        total = sum(artwork.price for artwork in artworks)
        try:
            # utf-8-sig нужен, чтобы excel правильно открыл русские буквы
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file, delimiter=";")
                writer.writerow([
                    "ID", "Название", "Автор", "Год", "Стиль", "Техника",
                    "Размер", "Инв. номер", "Оценка, руб.", "Статус",
                    "Добавлено",
                ])
                for artwork in artworks:
                    # число без пробелов между тысячами, иначе Excel
                    # посчитает столбец текстом
                    writer.writerow([
                        artwork.artwork_id, artwork.title, artwork.author,
                        artwork.year, artwork.style, artwork.technique,
                        artwork.size, artwork.inventory,
                        f"{artwork.price:.2f}".replace(".", ","),
                        artwork.status, artwork.created,
                    ])
                # итог отдельной строкой, чтобы не считать вручную
                writer.writerow(["", "Итого", "", "", "", "", "", "",
                                 f"{total:.2f}".replace(".", ","),
                                 f"работ: {len(artworks)}", ""])
        except OSError as error:
            raise ExportError(f"не удалось сохранить файл: {error}") from error
        self.storage.add_activity("Экспорт", f"CSV, работ: {len(artworks)}")

    def close(self):
        self.storage.close()
