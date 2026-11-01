"""Проверки бизнес-логики GalleryService."""

import pytest

from gallery.exceptions import (
    ArtworkNotFoundError,
    DuplicateArtworkError,
    ValidationError,
)


def add(service, title="Утро в сосновом лесу", author="Иван Шишкин",
        style="Живопись", price=1200000, status="В экспозиции"):
    return service.add_artwork(title, author, 1889, style, "Холст, масло",
                               "139×213 см", price, status, "Ж-1052")


def test_add_and_log(service):
    artwork = add(service)
    assert artwork.artwork_id == 1
    assert len(service.list_artworks()) == 1
    activities = service.activities()
    assert activities[-1].action == "Добавление"
    assert "Иван Шишкин" in activities[-1].details


def test_duplicate(service):
    add(service)
    with pytest.raises(DuplicateArtworkError):
        add(service, title="утро в сосновом лесу", author="иван шишкин")


def test_remove_and_missing(service):
    artwork = add(service)
    service.remove_artwork(artwork.artwork_id)
    assert service.list_artworks() == []
    with pytest.raises(ArtworkNotFoundError):
        service.remove_artwork(999)


def test_set_status(service):
    artwork = add(service, status="В запаснике")
    changed = service.set_status(artwork.artwork_id, "В экспозиции")
    assert changed.status == "В экспозиции"
    assert service.activities()[-1].action == "Статус"


def test_set_status_errors(service):
    with pytest.raises(ValidationError):
        service.set_status(1, "Продана")
    with pytest.raises(ArtworkNotFoundError):
        service.set_status(999, "В экспозиции")


def test_stats_and_styles(service):
    add(service, title="Работа 1", author="Автор 1", price=1000)
    add(service, title="Работа 2", author="Автор 2", style="Графика", price=2500)
    stats = service.stats()
    assert stats["total"] == 2
    assert stats["exhibited"] == 2
    assert stats["stored"] == 0
    assert stats["total_price"] == 3500
    counts = service.style_counts()
    assert counts["Живопись"] == 1
    assert counts["Графика"] == 1
    assert counts["Скульптура"] == 0


def test_activity_by_day(service):
    add(service)
    add(service, title="Работа 2", author="Автор 2")
    days = service.activity_by_day(7)
    assert len(days) == 7
    assert days[-1]["count"] == 2
    assert len(days[-1]["label"]) == 5


def test_export_csv(service, tmp_path):
    add(service)
    path = tmp_path / "gallery.csv"
    service.export_csv(path)
    assert path.exists()
    assert path.stat().st_size > 0
    text = path.read_text(encoding="utf-8-sig")
    assert "Название" in text
    assert "Утро в сосновом лесу" in text
    assert ";" in text
    assert service.activities()[-1].action == "Экспорт"


def test_export_csv_total(service, tmp_path):
    add(service, title="Работа 1", price=1000)
    add(service, title="Работа 2", price=2500)
    path = tmp_path / "gallery.csv"
    service.export_csv(path)
    lines = path.read_text(encoding="utf-8-sig").strip().splitlines()
    assert len(lines) == 4
    assert ";Итого;;;;;;;3500,00;работ: 2;" in lines[-1]
