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
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QColor, QFont, QPainter, QPalette, QPen
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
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
    QSizeGrip,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .exceptions import GalleryError
from .models import MAX_YEAR, MIN_YEAR, STYLES, STATUSES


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


# общий стиль: карточки со скруглением, тонкие полосы прокрутки,
# спокойные цвета в тон галерейной гамме
STYLE_SHEET = """
QMainWindow, QWidget {
    background: #f5f1e8;
    color: #2b2822;
    font-family: "Segoe UI";
    font-size: 10pt;
}
QLabel {
    background: transparent;
}
QMenuBar {
    background: #f5f1e8;
    padding: 2px 8px;
    border-bottom: 1px solid #e9e1d2;
}
QMenuBar::item {
    padding: 5px 10px;
    border-radius: 5px;
}
QMenuBar::item:selected {
    background: #e7dfd0;
}
QMenu {
    background: #fffdf8;
    border: 1px solid #ddd5c6;
    border-radius: 8px;
    padding: 5px;
}
QMenu::item {
    padding: 6px 24px 6px 12px;
    border-radius: 6px;
}
QMenu::item:selected {
    background: #dcebe2;
    color: #1f3d33;
}
QMenu::separator {
    height: 1px;
    background: #e9e1d2;
    margin: 5px 8px;
}
QGroupBox {
    background: #fffdf8;
    border: 1px solid #ddd5c6;
    border-radius: 10px;
    margin-top: 14px;
    padding: 14px 10px 10px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 6px;
    color: #6b6458;
}
QLineEdit, QComboBox {
    background: #fffdf8;
    border: 1px solid #d8d0c1;
    border-radius: 7px;
    padding: 6px 8px;
    selection-background-color: #cfe2d9;
}
QLineEdit:focus, QComboBox:focus {
    border: 1px solid #2f5d50;
}
QComboBox {
    padding-right: 26px;
}
QComboBox::drop-down {
    border: none;
    width: 26px;
}
QComboBox::down-arrow {
    image: none;
}
QPushButton {
    background: #fffdf8;
    border: 1px solid #d8d0c1;
    border-radius: 7px;
    padding: 7px 14px;
}
QPushButton:hover {
    background: #efe8db;
}
QPushButton:pressed {
    background: #e3d9c7;
}
QPushButton#addButton {
    background: #2f5d50;
    color: white;
    border: none;
}
QPushButton#addButton:hover {
    background: #35695a;
}
QTableWidget {
    background: #fffdf8;
    alternate-background-color: #f8f4ea;
    border: 1px solid #ddd5c6;
    border-radius: 10px;
    gridline-color: transparent;
}
QTableWidget::item {
    padding: 6px;
}
QTableWidget::item:selected {
    background: #d9e6df;
    color: #1f3d33;
}
QHeaderView::section {
    background: #f0eadd;
    color: #6b6458;
    border: none;
    padding: 8px 6px;
    font-weight: 600;
}
QPlainTextEdit {
    background: #fffdf8;
    border: 1px solid #ddd5c6;
    border-radius: 8px;
    padding: 6px;
}
QStatusBar {
    color: #6b6458;
}
QLabel#appTitle {
    font-family: "Georgia";
    font-size: 22pt;
    font-weight: 600;
    color: #2b2822;
}
QLabel#appSubtitle {
    color: #6b6458;
}
QLabel#statsLabel {
    font-size: 11pt;
    line-height: 150%;
}
QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 4px 2px 4px 0;
}
QScrollBar::handle:vertical {
    background: #cfc7b8;
    border-radius: 4px;
    min-height: 32px;
}
QScrollBar::handle:vertical:hover {
    background: #b9b0a0;
}
QScrollBar:horizontal {
    background: transparent;
    height: 10px;
    margin: 0 4px 2px 4px;
}
QScrollBar::handle:horizontal {
    background: #cfc7b8;
    border-radius: 4px;
    min-width: 32px;
}
QScrollBar::add-line, QScrollBar::sub-line {
    width: 0;
    height: 0;
}
QScrollBar::add-page, QScrollBar::sub-page {
    background: transparent;
}
QComboBox QAbstractItemView {
    background: #fffdf8;
    border: 1px solid #d8d0c1;
    border-radius: 8px;
    padding: 4px;
    outline: none;
    selection-background-color: #dcebe2;
    selection-color: #1f3d33;
}
QComboBox QAbstractItemView::item {
    padding: 6px 10px;
    border-radius: 6px;
    min-height: 22px;
}
QWidget#titleBar {
    background: #fffdf8;
    border-bottom: 1px solid #e3dbcc;
}
QLabel#titleMark {
    background: #2f5d50;
    color: #fffdf8;
    border-radius: 13px;
    font-family: "Georgia";
    font-size: 12pt;
}
QLabel#titleText {
    color: #4a4438;
    font-size: 10pt;
}
QPushButton#minBtn, QPushButton#maxBtn, QPushButton#closeBtn {
    background: transparent;
    border: none;
    border-radius: 6px;
    color: #4a4438;
    padding: 0;
}
QPushButton#minBtn:hover, QPushButton#maxBtn:hover {
    background: #efe8db;
}
QPushButton#closeBtn:hover {
    background: #e8c8c2;
    color: #7a2a1e;
}
QToolTip {
    background: #2b2822;
    color: #fffdf8;
    border: none;
    padding: 4px 8px;
}
"""


class ChoiceBox(QComboBox):
    """Список выбора со своей стрелкой: со стилями стандартная не рисуется."""

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor("#6b6458"), 1.4))
        x = self.width() - 17
        y = self.height() / 2 - 2
        # галочка из двух отрезков
        painter.drawLine(x, y, x + 4, y + 4)
        painter.drawLine(x + 4, y + 4, x + 8, y)
        painter.end()

    def wheelEvent(self, event):
        """Колесом год не переключаем, пока список не в фокусе."""
        if self.hasFocus():
            super().wheelEvent(event)
        else:
            event.ignore()


class TitleBar(QWidget):
    """Своя полоса заголовка вместо стандартной рамки Windows."""

    def __init__(self, window, title):
        super().__init__(window)
        self.window = window
        self._offset = None
        self.setObjectName("titleBar")
        self.setFixedHeight(44)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 0, 10, 0)
        layout.setSpacing(10)

        mark = QLabel("Г")
        mark.setObjectName("titleMark")
        mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mark.setFixedSize(26, 26)
        layout.addWidget(mark)

        text = QLabel(title)
        text.setObjectName("titleText")
        layout.addWidget(text)
        layout.addStretch(1)

        for symbol, slot, name in (("–", window.showMinimized, "minBtn"),
                                   ("□", window.toggle_max, "maxBtn"),
                                   ("✕", window.close, "closeBtn")):
            button = QPushButton(symbol)
            button.setObjectName(name)
            button.setFixedSize(34, 26)
            button.clicked.connect(slot)
            layout.addWidget(button)

    # окно перетаскивается за заголовок, как у обычных программ
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._offset = (event.globalPosition().toPoint()
                            - self.window.frameGeometry().topLeft())
            event.accept()

    def mouseMoveEvent(self, event):
        if self._offset is not None and not self.window.isMaximized():
            self.window.move(event.globalPosition().toPoint() - self._offset)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._offset = None

    def mouseDoubleClickEvent(self, event):
        self.window.toggle_max()


class MainWindow(QMainWindow):
    """Окно с формой, таблицей, графиком и журналом."""

    def __init__(self, service, parent=None):
        super().__init__(parent)
        self.service = service
        self.setWindowTitle("Виртуальная галерея искусства — вариант 16")
        # рисуем свою полосу заголовка, поэтому системная рамка не нужна
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
        self._normal_geometry = None
        self._place_window()
        self.setStyleSheet(STYLE_SHEET)
        self._build_menu()
        self._build_ui()
        self.refresh()

    def toggle_max(self):
        """Развернуть окно или вернуть прежний размер."""
        if self._normal_geometry is None:
            self._normal_geometry = self.geometry()
            self.setGeometry(QApplication.primaryScreen().availableGeometry())
        else:
            self.setGeometry(self._normal_geometry)
            self._normal_geometry = None

    def _place_window(self):
        """Подогнать окно под экран и поставить по центру."""
        screen = QApplication.primaryScreen().availableGeometry()
        width = min(max(1200, screen.width() - 120), 1420)
        height = min(max(760, screen.height() - 120), 880)
        self.resize(width, height)
        self.move(screen.x() + (screen.width() - width) // 2,
                  screen.y() + (screen.height() - height) // 2)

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
        # своя шапка вместе с меню: сначала заголовок, под ним «Файл / Вид / Справка»
        header = QWidget()
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(0)
        header_layout.addWidget(
            TitleBar(self, "Виртуальная галерея искусства — вариант 16"))
        header_layout.addWidget(self.menuBar())
        self.setMenuWidget(header)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        body = QVBoxLayout()
        body.setContentsMargins(16, 12, 16, 10)
        body.setSpacing(8)
        layout.addLayout(body)

        title = QLabel("Виртуальная галерея искусства")
        title.setObjectName("appTitle")
        body.addWidget(title)

        subtitle = QLabel("Каталог работ, экспозиция и журнал действий")
        subtitle.setObjectName("appSubtitle")
        body.addWidget(subtitle)

        body.addWidget(self._make_form())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._make_catalog())
        splitter.addWidget(self._make_side_panel())
        splitter.setSizes([790, 430])
        body.addWidget(splitter, 1)

        self.setCentralWidget(central)
        self.statusBar().showMessage("Готово")
        # уголок в правом нижнем углу — окно можно растянуть мышью
        self.statusBar().addPermanentWidget(QSizeGrip(self))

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
        self.inventory_edit = QLineEdit()
        self.inventory_edit.setPlaceholderText("например, Ж-1042")
        first.addRow("Название", self.title_edit)
        first.addRow("Автор", self.author_edit)
        first.addRow("Инв. номер", self.inventory_edit)
        row.addLayout(first)

        second = QFormLayout()
        second.setSpacing(6)
        self.year_combo = ChoiceBox()
        # в списке только реальные годы выставки, а не любые числа
        self.year_combo.addItems([str(y) for y in range(MAX_YEAR, MIN_YEAR - 1, -1)])
        self.year_combo.setCurrentText(str(MAX_YEAR))
        self.year_combo.setMaxVisibleItems(11)
        self.year_combo.setMinimumWidth(110)
        self.style_combo = ChoiceBox()
        self.style_combo.addItems(STYLES)
        self.style_combo.setMinimumWidth(160)
        self.technique_edit = QLineEdit()
        self.technique_edit.setPlaceholderText("холст, масло")
        self.technique_edit.setMinimumWidth(160)
        second.addRow("Год", self.year_combo)
        second.addRow("Стиль", self.style_combo)
        second.addRow("Техника", self.technique_edit)
        row.addLayout(second)

        third = QFormLayout()
        third.setSpacing(6)
        # сумма обычным полем ввода: стрелки у счётчика только мешают
        self.price_edit = QLineEdit()
        self.price_edit.setPlaceholderText("например, 1200000")
        self.price_edit.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.price_edit.setMinimumWidth(150)
        self.status_combo = ChoiceBox()
        self.status_combo.addItems(STATUSES)
        self.status_combo.setCurrentText("В запаснике")
        self.size_edit = QLineEdit()
        self.size_edit.setPlaceholderText("80×60 см")
        third.addRow("Размер", self.size_edit)
        third.addRow("Оценка, руб.", self.price_edit)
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
        return group

    def _make_catalog(self):
        """Таблица каталога, фильтр и кнопки статусов."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)

        filters = QHBoxLayout()
        filters.addWidget(QLabel("Стиль:"))
        self.filter_style = ChoiceBox()
        self.filter_style.addItem("Все стили")
        self.filter_style.addItems(STYLES)
        self.filter_style.currentTextChanged.connect(self.refresh_table)
        filters.addWidget(self.filter_style)
        filters.addSpacing(12)
        filters.addWidget(QLabel("Поиск:"))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("название или автор")
        # поиск срабатывает не на каждую букву, а после паузы
        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.setInterval(200)
        self._search_timer.timeout.connect(self.refresh_table)
        self.search_edit.textChanged.connect(lambda text: self._search_timer.start())
        filters.addWidget(self.search_edit, 1)
        layout.addLayout(filters)

        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Название", "Автор", "Год", "Стиль", "Техника",
            "Оценка, руб.", "Статус",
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
        widths = {0: 46, 3: 56, 4: 118, 5: 132, 6: 112, 7: 112}
        for column, width in widths.items():
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            self.table.setColumnWidth(column, width)
        # текст в заголовках по левому краю, числа — по правому, как в ячейках
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        for column in (0, 3, 6):
            item = self.table.horizontalHeaderItem(column)
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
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
        self.stats_label.setObjectName("statsLabel")
        self.stats_label.setWordWrap(True)
        stats_layout.addWidget(self.stats_label)
        layout.addWidget(stats_group)

        chart_group = QGroupBox("График активности")
        chart_layout = QVBoxLayout(chart_group)
        self.chart = QChart()
        self.chart.setTitle("Операции за последние 7 дней")
        self.chart.legend().setVisible(False)
        # фон графика прозрачный, чтобы просвечивала карточка
        self.chart.setBackgroundBrush(Qt.BrushStyle.NoBrush)
        self.chart.setBackgroundPen(Qt.PenStyle.NoPen)
        self.chart.setTitleBrush(QColor("#6b6458"))
        self.chart.setAnimationOptions(QChart.AnimationOption.SeriesAnimations)
        self.chart_view = QChartView(self.chart)
        self.chart_view.setStyleSheet("background: transparent;")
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
        total = f"{stats['total_price']:,.2f}".replace(",", " ").replace(".", ",")
        self.stats_label.setText(
            f"Всего работ: {stats['total']}\n"
            f"В экспозиции: {stats['exhibited']}\n"
            f"В запаснике: {stats['stored']}\n"
            f"Общая оценка: {total} руб."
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
                artwork.technique,
                artwork.price_text,
                artwork.status,
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column in (0, 3, 6):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                if column == 1:
                    # размер и номер видны во всплывающей подсказке
                    item.setToolTip(f"{artwork.size}, инв. номер {artwork.inventory or '—'}")
                if column == 7:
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
        axis_x.setLabelsColor(QColor("#6b6458"))
        axis_x.setGridLineVisible(False)
        self.chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        series.attachAxis(axis_x)

        axis_y = QValueAxis()
        axis_y.setRange(0, max(1, max(counts) + 1))
        axis_y.setLabelFormat("%d")
        axis_y.setLabelsColor(QColor("#6b6458"))
        axis_y.setGridLineColor(QColor("#efe7d8"))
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

    def read_price(self):
        """Сумма из поля ввода; пустое поле считаем нулём."""
        text = self.price_edit.text().replace(" ", "").replace("\u00a0", "").replace(",", ".")
        if not text:
            return 0.0
        try:
            return float(text)
        except ValueError:
            raise GalleryError("оценка должна быть числом")

    def add_artwork(self):
        """Прочитать форму и добавить работу в каталог."""
        try:
            price = self.read_price()
            artwork = self.service.add_artwork(
                self.title_edit.text(),
                self.author_edit.text(),
                int(self.year_combo.currentText()),
                self.style_combo.currentText(),
                self.technique_edit.text(),
                self.size_edit.text(),
                price,
                self.status_combo.currentText(),
                self.inventory_edit.text(),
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
        self.technique_edit.clear()
        self.size_edit.clear()
        self.inventory_edit.clear()
        self.year_combo.setCurrentText(str(MAX_YEAR))
        self.price_edit.clear()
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
