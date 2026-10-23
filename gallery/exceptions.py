# -*- coding: utf-8 -*-
"""Собственные исключения приложения."""


class GalleryError(Exception):
    """Общая ошибка галереи."""


class ValidationError(GalleryError):
    """Некорректные данные работы."""


class StorageError(GalleryError):
    """Ошибка при работе с базой данных."""


class ArtworkNotFoundError(GalleryError):
    """Работа не найдена в каталоге."""


class DuplicateArtworkError(GalleryError):
    """Работа с таким названием и автором уже есть."""


class ExportError(GalleryError):
    """Не удалось сохранить файл."""
