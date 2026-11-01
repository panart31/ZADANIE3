"""Проверки SQLite-хранилища."""

from gallery.models import Artwork


def artwork(title, author, style="Живопись", status="В экспозиции"):
    return Artwork(title=title, author=author, year=2020, style=style,
                   technique="Печать", size="30×40 см", price=1000,
                   status=status, inventory="Ф-10")


def test_add_and_get(storage):
    new = artwork("Утро в сосновом лесу", "Иван Шишкин")
    artwork_id = storage.add_artwork(new)
    assert artwork_id == 1
    found = storage.get_artwork(artwork_id)
    assert found == new
    assert storage.get_artwork(999) is None


def test_list_filter(storage):
    storage.add_artwork(artwork("Работа 1", "Автор 1"))
    storage.add_artwork(artwork("Работа 2", "Автор 2", "Графика"))
    storage.add_artwork(artwork("Работа 3", "Автор 3"))
    assert len(storage.list_artworks()) == 3
    assert len(storage.list_artworks(style="Живопись")) == 2
    assert len(storage.list_artworks(style="Скульптура")) == 0


def test_search(storage):
    storage.add_artwork(artwork("Утро в сосновом лесу", "Иван Шишкин"))
    storage.add_artwork(artwork("Девочка с персиками", "Валентин Серов"))
    found = storage.list_artworks(search="шиш")
    assert len(found) == 1
    assert found[0].author == "Иван Шишкин"


def test_update_status(storage):
    artwork_id = storage.add_artwork(artwork("Работа", "Автор"))
    assert storage.update_status(artwork_id, "В запаснике")
    assert storage.get_artwork(artwork_id).status == "В запаснике"
    assert not storage.update_status(999, "В запаснике")


def test_delete(storage):
    artwork_id = storage.add_artwork(artwork("Работа", "Автор"))
    assert storage.delete_artwork(artwork_id)
    assert storage.get_artwork(artwork_id) is None
    assert not storage.delete_artwork(artwork_id)


def test_find_by_title_author(storage):
    storage.add_artwork(artwork("Утро в сосновом лесу", "Иван Шишкин"))
    found = storage.find_by_title_author("утро в сосновом лесу", "иван шишкин")
    assert found is not None
    assert found.title == "Утро в сосновом лесу"
    assert storage.find_by_title_author("Другая", "Автор") is None


def test_activities(storage):
    storage.add_activity("Добавление", "Работа 1")
    storage.add_activity("Удаление", "Работа 2")
    items = storage.list_activities()
    assert [item.action for item in items] == ["Добавление", "Удаление"]
    assert storage.list_activities(1)[0].action == "Удаление"
