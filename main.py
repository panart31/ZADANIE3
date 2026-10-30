# -*- coding: utf-8 -*-
"""ЛР №3, вариант 16. Запуск приложения «Виртуальная галерея искусства»."""

import sys

from PySide6.QtWidgets import QApplication

from gallery.service import GalleryService
from gallery.storage import create_storage
from gallery.ui import MainWindow, apply_theme


def main():
    """Создать окно приложения и запустить цикл событий."""
    app = QApplication(sys.argv)
    app.setApplicationName("Виртуальная галерея искусства")
    # тему задаём до создания окна, чтобы её сразу получили все элементы
    apply_theme(app)
    service = GalleryService(create_storage())
    window = MainWindow(service)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
