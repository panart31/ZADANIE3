"""Проверки модели Artwork."""

import pytest

from gallery.exceptions import ValidationError
from gallery.models import Artwork


def make_artwork(**changes):
    data = {
        "title": "Утро в сосновом лесу",
        "author": "Иван Шишкин",
        "year": 1889,
        "style": "Живопись",
        "price": 1200000,
        "status": "В экспозиции",
    }
    data.update(changes)
    return Artwork(**data)


def test_valid_artwork():
    artwork = make_artwork()
    assert artwork.title == "Утро в сосновом лесу"
    assert artwork.author == "Иван Шишкин"
    assert artwork.year == 1889
    assert artwork.style == "Живопись"
    assert artwork.price == 1200000.0
    assert artwork.status == "В экспозиции"
    assert len(artwork.created) == 19


def test_str_and_price_text():
    artwork = make_artwork()
    assert "«Утро в сосновом лесу»" in str(artwork)
    assert "1 200 000,00" in str(artwork)
    assert artwork.price_text == "1 200 000,00"


def test_repr():
    artwork = make_artwork()
    artwork.artwork_id = 7
    text = repr(artwork)
    assert text.startswith("Artwork(id=7")
    assert "Утро в сосновом лесу" in text


def test_equality():
    first = make_artwork()
    second = make_artwork()
    assert first == second
    second.status = "В запаснике"
    assert first != second
    assert first != "Утро в сосновом лесу"


def test_empty_fields():
    for field in ("title", "author"):
        with pytest.raises(ValidationError):
            make_artwork(**{field: "   "})


def test_bad_year():
    for value in (999, 3000, "1889", True):
        with pytest.raises(ValidationError):
            make_artwork(year=value)


def test_bad_price():
    for value in (-1, float("nan"), float("inf"), "100"):
        with pytest.raises(ValidationError):
            make_artwork(price=value)


def test_unknown_style_and_status():
    with pytest.raises(ValidationError):
        make_artwork(style="Коллаж")
    with pytest.raises(ValidationError):
        make_artwork(status="Продана")
