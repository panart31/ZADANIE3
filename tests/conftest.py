"""Общие фикстуры для тестов."""

import os

# тесты интерфейса запускаются без реального экрана
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from gallery.service import GalleryService
from gallery.storage import SQLiteStorage


@pytest.fixture
def storage(tmp_path):
    db = SQLiteStorage(tmp_path / "gallery.db")
    yield db
    db.close()


@pytest.fixture
def service(storage):
    return GalleryService(storage)
