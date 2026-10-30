# -*- coding: utf-8 -*-
"""Главное окно галереи на PySide6."""

from PySide6.QtCharts import (
    QBarCategoryAxis,
    QBarSeries,
    QBarSet,
    QChart,
    QChartView,
    QValueAxis,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QColor, QFont, QPainter, QPalette
from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .exceptions import GalleryError
from .models import MAX_YEAR, STYLES, STATUSES


def light_palette():
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor("#f5f1e8"))
    palette.setColor(QPalette.ColorRole.WindowText, QColor("#2b2822"))
    palette.setColor(QPalette.ColorRole.Base, QColor("#fffdf8"))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor("#f7f1e6"))
    palette.setColor(QPalette.ColorRole.Text, QColor("#2b2822"))
    palette.setColor(QPalette.ColorRole.Button, QColor("#f5f1e8"))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor("#2b2822"))
    palette.setColor(QPalette.ColorRole.Highlight, QColor("#cfe2d9"))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#1f3d33"))
    return palette


def apply_theme(app):
    """Светлая тема для окон и таблиц."""
    app.setStyle("Fusion")
    app.setPalette(light_palette())


class MainWindow(QMainWindow):
    """Окно с формой, таблицей, графиком и журналом."""

    def __init__(self, service, parent=None):
        super().__init__(parent)
        self.service = service
        self.setWindowTitle("Виртуальная галерея искусства — вариант 16")
        self.resize(1280, 820)
        self._build_menu()
        self._build_ui()
        self.refresh()

    def _build_menu(self):
        """Создать меню «Файл», «Вид» и «Справка»."""
        file_menu = self.menuBar().addMenu("Файл")
        export_action = QAction("Экспорт в CSV...", self)
        export_action.triggered.connect(self.export_csv)
        file_menu.addAction(export_action)
        file_menu.addSeparator()
        exit_action = QAction("Выход", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        view_menu = self.menuBar().addMenu("Вид")
        refresh_action = QAction("Обновить", self)
        refresh_action.triggered.connect(self.refresh)
        view_menu.addAction(refresh_action)

        help_menu = self.menuBar().addMenu("Справка")
        about_action = QAction("О программе", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def _build_ui(self):
        """Собрать заголовок, форму, таблицу и боковую панель."""
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(8)

        title = QLabel("Виртуальная галерея искусства")
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        layout.addWidget(title)

        subtitle = QLabel("Каталог работ, экспозиция и журнал действий")
        subtitle.setStyleSheet("color: #6b6458;")
        layout.addWidget(subtitle)

        layout.addWidget(self._make_form())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._make_catalog())
        splitter.addWidget(self._make_side_panel())
        splitter.setSizes([790, 430])
        layout.addWidget(splitter, 1)

        self.setCentralWidget(central)
        self.statusBar().showMessage("Готово")

    def _make_form(self):
        """Форма для добавления новой работы."""
        group = QGroupBox("Новая работа")
        row = QHBoxLayout(group)
        row.setSpacing(14)

        first = QFormLayout()
        first.setSpacing(6)
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Например, «Утро в сосновом лесу»")
        self.title_edit.setMinimumWidth(230)
        self.author_edit = QLineEdit()
        self.author_edit.setPlaceholderText("Фамилия и имя художника")
        self.author_edit.setMinimumWidth(190)
        first.addRow("Название", self.title_edit)
        first.addRow("Автор", self.author_edit)
        row.addLayout(first)

        second = QFormLayout()
        second.setSpacing(6)
        self.year_spin = QSpinBox()
        self.year_spin.setRange(1000, MAX_YEAR)
        self.year_spin.setValue(2024)
        self.style_combo = QComboBox()
        self.style_combo.addItems(STYLES)
        self.style_combo.setMinimumWidth(160)
        second.addRow("Год", self.year_spin)
        second.addRow("Стиль", self.style_combo)
        row.addLayout(second)

        third = QFormLayout()
        third.setSpacing(6)
        self.price_spin = QDoubleSpinBox()
        self.price_spin.setRange(0, 1_000_000_000)
        self.price_spin.setDecimals(2)
        self.price_spin.setSingleStep(1000)
        self.price_spin.setSuffix(" руб.")
        self.price_spin.setGroupSeparatorShown(True)
        self.price_spin.setMinimumWidth(150)
        self.status_combo = QComboBox()
        self.status_combo.addItems(STATUSES)
        self.status_combo.setCurrentText("В запаснике")
        third.addRow("Оценка", self.price_spin)
        third.addRow("Статус", self.status_combo)
        row.addLayout(third)

        buttons = QVBoxLayout()
        self.add_button = QPushButton("Добавить")
        self.add_button.setObjectName("addButton")
        self.add_button.clicked.connect(self.add_artwork)
        clear_button = QPushButton("Очистить")
        clear_button.clicked.connect(self.clear_form)
        buttons.addWidget(self.add_button)
        buttons.addWidget(clear_button)
        row.addLayout(buttons)

        # общий стиль формы и кнопки добавления
        self.setStyleSheet(
            """
            QGroupBox {
                border: 1px solid #c9c2b4;
                border-radius: 5px;
                margin-top: 8px;
                padding-top: 10px;
                font-weight: bold;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 4px;
            }
            QPushButton {
                padding: 6px 12px;
            }
            QPushButton#addButton {
                background: #2f5d50;
                color: white;
                border: none;
                border-radius: 4px;
            }
            """
        )
        return group

    def _make_catalog(self):
        """Таблица каталога, фильтр и кнопки статусов."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)

        filters = QHBoxLayout()
        filters.addWidget(QLabel("Стиль:"))
        self.filter_style = QComboBox()
        self.filter_style.addItem("Все стили")
        self.filter_style.addItems(STYLES)
        self.filter_style.currentTextChanged.connect(self.refresh_table)
        filters.addWidget(self.filter_style)
        filters.addSpacing(12)
        filters.addWidget(QLabel("Поиск:"))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("название или автор")
        self.search_edit.textChanged.connect(self.refresh_table)
        filters.addWidget(self.search_edit, 1)
        layout.addLayout(filters)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Название", "Автор", "Год", "Стиль", "Оценка, руб.", "Статус",
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        # служебные колонки фиксированы, название и автор растягиваются
        widths = {0: 46, 3: 60, 4: 145, 5: 120, 6: 140}
        for column, width in widths.items():
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            self.table.setColumnWidth(column, width)
        layout.addWidget(self.table, 1)

        buttons = QHBoxLayout()
        self.exhibit_button = QPushButton("В экспозицию")
        self.exhibit_button.clicked.connect(lambda: self.change_status("В экспозиции"))
        self.store_button = QPushButton("В запасник")
        self.store_button.clicked.connect(lambda: self.change_status("В запаснике"))
        delete_button = QPushButton("Удалить")
        delete_button.clicked.connect(self.delete_artwork)
        refresh_button = QPushButton("Обновить")
        refresh_button.clicked.connect(self.refresh)
        buttons.addWidget(self.exhibit_button)
        buttons.addWidget(self.store_button)
        buttons.addStretch(1)
        buttons.addWidget(refresh_button)
        buttons.addWidget(delete_button)
        layout.addLayout(buttons)
        return widget

    def _make_side_panel(self):
        """Сводка, график активности и журнал действий."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)

        stats_group = QGroupBox("Сводка")
        stats_layout = QVBoxLayout(stats_group)
        self.stats_label = QLabel()
        self.stats_label.setWordWrap(True)
        stats_layout.addWidget(self.stats_label)
        layout.addWidget(stats_group)

        chart_group = QGroupBox("График активности")
        chart_layout = QVBoxLayout(chart_group)
        self.chart = QChart()
        self.chart.setTitle("Операции за последние 7 дней")
        self.chart.legend().setVisible(False)
        self.chart.setAnimationOptions(QChart.AnimationOption.SeriesAnimations)
        self.chart_view = QChartView(self.chart)
        self.chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.chart_view.setMinimumHeight(220)
        chart_layout.addWidget(self.chart_view)
        layout.addWidget(chart_group)

        log_group = QGroupBox("Журнал действий")
        log_layout = QVBoxLayout(log_group)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumBlockCount(200)
        self.log_view.setFont(QFont("Consolas", 9))
        log_layout.addWidget(self.log_view)
        layout.addWidget(log_group, 1)
        return widget

    def refresh(self):
        """Обновить все части окна после изменения данных."""
        self.refresh_table()
        stats = self.service.stats()
        self.stats_label.setText(
            f"Всего работ: {stats['total']}\n"
            f"В экспозиции: {stats['exhibited']}\n"
            f"В запаснике: {stats['stored']}\n"
            f"Общая оценка: {stats['total_price']:,.2f} руб.".replace(",", " ")
        )
        self.update_chart()
        self.update_log()

    def refresh_table(self):
        """Перечитать работы и заполнить таблицу."""
        selected = self.selected_id()
        style = self.filter_style.currentText()
        if style == "Все стили":
            style = None
        artworks = self.service.list_artworks(style, self.search_edit.text().strip())

        self.table.setRowCount(0)
        for row, artwork in enumerate(artworks):
            self.table.insertRow(row)
            values = [
                str(artwork.artwork_id),
                artwork.title,
                artwork.author,
                str(artwork.year),
                artwork.style,
                artwork.price_text,
                artwork.status,
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column in (0, 3, 5):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                if column == 6:
                    # статусы различаем цветом, чтобы таблица читалась быстрее
                    color = "#2f6b4f" if artwork.status == "В экспозиции" else "#8a6d3b"
                    item.setForeground(QColor(color))
                self.table.setItem(row, column, item)

        if selected is not None:
            for row in range(self.table.rowCount()):
                if self.table.item(row, 0).text() == str(selected):
                    self.table.selectRow(row)
                    break
        self.statusBar().showMessage(f"Показано работ: {len(artworks)}", 3000)

    def update_chart(self):
        """Перестроить столбчатый график за последние семь дней."""
        data = self.service.activity_by_day(7)
        counts = [item["count"] for item in data]

        # старые серии и оси удаляем, иначе они будут накапливаться
        self.chart.removeAllSeries()
        for axis in self.chart.axes():
            self.chart.removeAxis(axis)

        bar_set = QBarSet("Операции")
        bar_set.append(counts)
        bar_set.setColor(QColor("#2f5d50"))
        series = QBarSeries()
        series.append(bar_set)
        series.setLabelsVisible(True)
        self.chart.addSeries(series)

        axis_x = QBarCategoryAxis()
        axis_x.append([item["label"] for item in data])
        self.chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        series.attachAxis(axis_x)

        axis_y = QValueAxis()
        axis_y.setRange(0, max(1, max(counts) + 1))
        axis_y.setLabelFormat("%d")
        axis_y.applyNiceNumbers()
        self.chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series.attachAxis(axis_y)

    def update_log(self):
        """Показать последние действия в журнале."""
        self.log_view.clear()
        for activity in self.service.activities(50):
            date_text = f"{activity.created[8:10]}.{activity.created[5:7]}"
            time_text = activity.created[-8:]
            self.log_view.appendPlainText(
                f"{date_text} {time_text}  {activity.action}: {activity.details}"
            )
        scroll = self.log_view.verticalScrollBar()
        scroll.setValue(scroll.maximum())

    def selected_id(self):
        """Вернуть id выбранной работы или None."""
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 0)
        return int(item.text()) if item else None

    def add_artwork(self):
        """Прочитать форму и добавить работу в каталог."""
        try:
            artwork = self.service.add_artwork(
                self.title_edit.text(),
                self.author_edit.text(),
                self.year_spin.value(),
                self.style_combo.currentText(),
                self.price_spin.value(),
                self.status_combo.currentText(),
            )
        except GalleryError as error:
            QMessageBox.warning(self, "Ошибка", str(error))
            return
        self.title_edit.clear()
        self.author_edit.clear()
        self.refresh()
        self.statusBar().showMessage(f"Добавлено: {artwork.title}", 5000)

    def change_status(self, status):
        """Сменить статус выбранной работы."""
        artwork_id = self.selected_id()
        if artwork_id is None:
            QMessageBox.information(self, "Статус", "Сначала выберите работу в таблице")
            return
        try:
            self.service.set_status(artwork_id, status)
        except GalleryError as error:
            QMessageBox.warning(self, "Ошибка", str(error))
            return
        self.refresh()

    def delete_artwork(self):
        """Удалить выбранную работу после подтверждения."""
        artwork_id = self.selected_id()
        if artwork_id is None:
            QMessageBox.information(self, "Удаление", "Сначала выберите работу в таблице")
            return
        artwork = self.service.get_artwork(artwork_id)
        if artwork is None:
            QMessageBox.warning(self, "Ошибка", "работа не найдена")
            self.refresh()
            return
        answer = QMessageBox.question(
            self,
            "Удаление",
            f"Удалить работу «{artwork.title}»?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            self.service.remove_artwork(artwork_id)
        except GalleryError as error:
            QMessageBox.warning(self, "Ошибка", str(error))
            return
        self.refresh()

    def export_csv(self):
        """Выбрать файл и выгрузить туда каталог."""
        path, _ = QFileDialog.getSaveFileName(
            self, "Экспорт в CSV", "gallery.csv", "CSV (*.csv)"
        )
        if not path:
            return
        if not path.lower().endswith(".csv"):
            path += ".csv"
        try:
            self.service.export_csv(path)
        except GalleryError as error:
            QMessageBox.warning(self, "Ошибка", str(error))
            return
        QMessageBox.information(self, "Экспорт", f"Файл сохранён:\n{path}")

    def clear_form(self):
        """Очистить поля формы."""
        self.title_edit.clear()
        self.author_edit.clear()
        self.year_spin.setValue(2024)
        self.price_spin.setValue(0)
        self.title_edit.setFocus()

    def show_about(self):
        """Показать сведения о программе."""
        QMessageBox.about(
            self,
            "О программе",
            "Виртуальная галерея искусства\n"
            "Лабораторная работа №3, вариант 16\n"
            "Панов Артём Андреевич, Б.ПИН.РИС-24.06",
        )

    def closeEvent(self, event):
        """Закрыть хранилище вместе с окном."""
        self.service.close()
        super().closeEvent(event)
