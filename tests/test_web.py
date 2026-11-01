"""Проверки веб-маршрутов."""

import pytest
from fastapi.testclient import TestClient

from gallery.storage import SQLiteStorage
from gallery.web.app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(SQLiteStorage(tmp_path / "web.db"))
    with TestClient(app) as test_client:
        yield test_client


def add_form(title="Утро в сосновом лесу", author="Иван Шишкин"):
    return {
        "title": title,
        "author": author,
        "year": "1889",
        "style": "Живопись",
        "technique": "Холст, масло",
        "size": "139×213 см",
        "price": "1200000,50",
        "status": "В экспозиции",
        "inventory": "Ж-1052",
    }


def test_index(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Виртуальная галерея искусства" in response.text
    assert "Пока нет работ" in response.text


def test_add_artwork(client):
    response = client.post("/artworks", data=add_form(), follow_redirects=True)
    assert response.status_code == 200
    assert "Утро в сосновом лесу" in response.text
    assert "1 200 000,50" in response.text


def test_add_invalid(client):
    bad_year = client.post("/artworks", data=add_form() | {"year": "abc"})
    assert bad_year.status_code == 400
    assert "год должен быть целым числом" in bad_year.text
    empty_title = client.post("/artworks", data=add_form(title=""))
    assert empty_title.status_code == 400
    assert "название не может быть пустым" in empty_title.text


def test_status_and_delete(client):
    client.app.state.service.add_artwork(
        "Работа", "Автор", 2020, "Графика", "Тушь", "30×40 см", 1000,
        "В запаснике", "Г-14"
    )
    response = client.post(
        "/artworks/1/status", data={"status": "В экспозиции"}, follow_redirects=True
    )
    assert "В экспозиции" in response.text
    response = client.post("/artworks/1/delete", follow_redirects=True)
    assert "Пока нет работ" in response.text


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
