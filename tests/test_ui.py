"""Проверки главного окна."""

from gallery.ui import MainWindow


def test_window_shows_artworks(qtbot, service):
    service.add_artwork("Утро в сосновом лесу", "Иван Шишкин", 1889,
                        "Живопись", "Холст, масло", "139×213 см", 1000)
    service.add_artwork("Работа 2", "Автор 2", 2020, "Графика", "Тушь",
                        "30×40 см", 2000)
    window = MainWindow(service)
    qtbot.addWidget(window)

    assert window.table.rowCount() == 2
    assert "Всего работ: 2" in window.stats_label.text()
    assert len(window.chart.series()) == 1

    window.filter_style.setCurrentText("Живопись")
    assert window.table.rowCount() == 1


def test_add_from_form(qtbot, service):
    window = MainWindow(service)
    qtbot.addWidget(window)
    window.title_edit.setText("Девочка с персиками")
    window.author_edit.setText("Валентин Серов")
    window.technique_edit.setText("Холст, масло")
    window.size_edit.setText("86×110 см")
    window.inventory_edit.setText("Ж-1053")
    window.year_combo.setCurrentText("1887")
    window.price_edit.setText("500000")
    window.add_artwork()

    assert service.list_artworks()[0].title == "Девочка с персиками"
    assert window.table.rowCount() == 1
    assert window.title_edit.text() == ""
