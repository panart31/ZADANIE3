# -*- coding: utf-8 -*-
"""Хранение работ: SQLite для программы и PostgreSQL для веб-версии."""

import os
import sqlite3
from abc import ABC, abstractmethod
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from .exceptions import StorageError
from .models import Activity, Artwork

try:
    import psycopg
    from psycopg.rows import dict_row
except ImportError:
    psycopg = None
    dict_row = None


class Storage(ABC):
    """Общий интерфейс хранилища."""

    @abstractmethod
    def add_artwork(self, artwork):
        """Сохранить работу и вернуть её id."""

    @abstractmethod
    def get_artwork(self, artwork_id):
        """Найти работу по id."""

    @abstractmethod
    def find_by_title_author(self, title, author):
        """Найти работу с таким названием и автором."""

    @abstractmethod
    def list_artworks(self, style=None, search=""):
        """Список работ с необязательным фильтром."""

    @abstractmethod
    def update_status(self, artwork_id, status):
        """Изменить статус работы."""

    @abstractmethod
    def delete_artwork(self, artwork_id):
        """Удалить работу."""

    @abstractmethod
    def add_activity(self, action, details):
        """Записать действие в журнал."""

    @abstractmethod
    def list_activities(self, limit=50):
        """Последние записи журнала."""

    @abstractmethod
    def close(self):
        """Закрыть хранилище."""


class SQLiteStorage(Storage):
    """Хранилище на sqlite3 для настольной программы."""

    def __init__(self, path="gallery.db"):
        self.path = str(path)
        # папку создаём заранее, иначе sqlite не сможет создать файл
        folder = Path(self.path).parent
        if str(folder) not in ("", "."):
            folder.mkdir(parents=True, exist_ok=True)
        self._init_db()

    # соединение живёт одну операцию и всегда закрывается
    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except sqlite3.Error as error:
            conn.rollback()
            raise StorageError(f"ошибка базы данных: {error}") from error
        finally:
            conn.close()

    def _init_db(self):
        with self._connect() as conn:
            # executescript создаёт сразу обе таблицы
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS artworks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    year INTEGER NOT NULL,
                    style TEXT NOT NULL,
                    technique TEXT NOT NULL DEFAULT '',
                    size TEXT NOT NULL DEFAULT '',
                    price REAL NOT NULL,
                    status TEXT NOT NULL,
                    inventory TEXT NOT NULL DEFAULT '',
                    created TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS activities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action TEXT NOT NULL,
                    details TEXT NOT NULL,
                    created TEXT NOT NULL
                );
                """
            )
            self._add_missing_columns(conn)

    @staticmethod
    def _add_missing_columns(conn):
        """Добавить новые столбцы в базу, которую создали раньше."""
        columns = {row[1] for row in conn.execute("PRAGMA table_info(artworks)")}
        for name in ("technique", "size", "inventory"):
            if name not in columns:
                conn.execute(
                    f"ALTER TABLE artworks ADD COLUMN {name} TEXT NOT NULL DEFAULT ''"
                )

    @staticmethod
    def _to_artwork(row):
        return Artwork(
            title=row["title"],
            author=row["author"],
            year=row["year"],
            style=row["style"],
            technique=row["technique"],
            size=row["size"],
            price=row["price"],
            status=row["status"],
            inventory=row["inventory"],
            artwork_id=row["id"],
            created=row["created"],
        )

    @staticmethod
    def _to_activity(row):
        return Activity(
            action=row["action"],
            details=row["details"],
            created=row["created"],
            activity_id=row["id"],
        )

    def add_artwork(self, artwork):
        with self._connect() as conn:
            cursor = conn.execute(
                """INSERT INTO artworks
                   (title, author, year, style, technique, size, price,
                    status, inventory, created)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (artwork.title, artwork.author, artwork.year, artwork.style,
                 artwork.technique, artwork.size, artwork.price,
                 artwork.status, artwork.inventory, artwork.created),
            )
            return cursor.lastrowid

    def get_artwork(self, artwork_id):
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM artworks WHERE id = ?", (artwork_id,)
            ).fetchone()
        return self._to_artwork(row) if row else None

    def find_by_title_author(self, title, author):
        # sqlite не приводит кириллицу к нижнему регистру,
        # поэтому сравниваем названия и авторов в python
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM artworks").fetchall()
        for row in rows:
            artwork = self._to_artwork(row)
            if (artwork.title.casefold() == title.casefold()
                    and artwork.author.casefold() == author.casefold()):
                return artwork
        return None

    def list_artworks(self, style=None, search=""):
        query = "SELECT * FROM artworks"
        params = []
        if style:
            query += " WHERE style = ?"
            params.append(style)
        query += " ORDER BY id DESC"
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        artworks = [self._to_artwork(row) for row in rows]
        # поиск по русским буквам тоже делаем в python
        if search:
            term = search.casefold()
            artworks = [
                item for item in artworks
                if term in item.title.casefold() or term in item.author.casefold()
            ]
        return artworks

    def update_status(self, artwork_id, status):
        with self._connect() as conn:
            cursor = conn.execute(
                "UPDATE artworks SET status = ? WHERE id = ?",
                (status, artwork_id),
            )
            return cursor.rowcount > 0

    def delete_artwork(self, artwork_id):
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM artworks WHERE id = ?", (artwork_id,)
            )
            return cursor.rowcount > 0

    def add_activity(self, action, details):
        # для журнала достаточно строки с датой и временем
        created = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO activities (action, details, created) VALUES (?, ?, ?)",
                (action, details, created),
            )

    def list_activities(self, limit=50):
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM activities ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [self._to_activity(row) for row in reversed(rows)]

    def close(self):
        pass


class PostgresStorage(Storage):
    """Хранилище на PostgreSQL для веб-версии в Docker."""

    # запросы те же, что в sqlite, но с плейсхолдерами %s

    def __init__(self, dsn):
        if psycopg is None:
            raise StorageError("не установлен драйвер psycopg")
        self.dsn = dsn
        self._init_db()

    @contextmanager
    def _connect(self):
        try:
            conn = psycopg.connect(self.dsn, row_factory=dict_row)
        except psycopg.Error as error:
            raise StorageError(f"нет связи с PostgreSQL: {error}") from error
        try:
            yield conn
            conn.commit()
        except psycopg.Error as error:
            conn.rollback()
            raise StorageError(f"ошибка базы данных: {error}") from error
        finally:
            conn.close()

    def _init_db(self):
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS artworks (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    year INTEGER NOT NULL,
                    style TEXT NOT NULL,
                    technique TEXT NOT NULL DEFAULT '',
                    size TEXT NOT NULL DEFAULT '',
                    price DOUBLE PRECISION NOT NULL,
                    status TEXT NOT NULL,
                    inventory TEXT NOT NULL DEFAULT '',
                    created TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS activities (
                    id SERIAL PRIMARY KEY,
                    action TEXT NOT NULL,
                    details TEXT NOT NULL,
                    created TEXT NOT NULL
                )
                """
            )
            # база в docker-томе могла остаться от старой версии
            for name in ("technique", "size", "inventory"):
                conn.execute(
                    f"ALTER TABLE artworks ADD COLUMN IF NOT EXISTS "
                    f"{name} TEXT NOT NULL DEFAULT ''"
                )

    @staticmethod
    def _to_artwork(row):
        return Artwork(
            title=row["title"],
            author=row["author"],
            year=row["year"],
            style=row["style"],
            technique=row["technique"],
            size=row["size"],
            price=row["price"],
            status=row["status"],
            inventory=row["inventory"],
            artwork_id=row["id"],
            created=row["created"],
        )

    @staticmethod
    def _to_activity(row):
        return Activity(
            action=row["action"],
            details=row["details"],
            created=row["created"],
            activity_id=row["id"],
        )

    def add_artwork(self, artwork):
        with self._connect() as conn:
            row = conn.execute(
                """INSERT INTO artworks
                   (title, author, year, style, technique, size, price,
                    status, inventory, created)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
                (artwork.title, artwork.author, artwork.year, artwork.style,
                 artwork.technique, artwork.size, artwork.price,
                 artwork.status, artwork.inventory, artwork.created),
            ).fetchone()
        return row["id"]

    def get_artwork(self, artwork_id):
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM artworks WHERE id = %s", (artwork_id,)
            ).fetchone()
        return self._to_artwork(row) if row else None

    def find_by_title_author(self, title, author):
        with self._connect() as conn:
            row = conn.execute(
                """SELECT * FROM artworks
                   WHERE lower(title) = lower(%s) AND lower(author) = lower(%s)""",
                (title, author),
            ).fetchone()
        return self._to_artwork(row) if row else None

    def list_artworks(self, style=None, search=""):
        query = "SELECT * FROM artworks WHERE 1 = 1"
        params = []
        if style:
            query += " AND style = %s"
            params.append(style)
        if search:
            query += " AND (lower(title) LIKE %s OR lower(author) LIKE %s)"
            pattern = f"%{search.lower()}%"
            params.extend([pattern, pattern])
        query += " ORDER BY id DESC"
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._to_artwork(row) for row in rows]

    def update_status(self, artwork_id, status):
        with self._connect() as conn:
            cursor = conn.execute(
                "UPDATE artworks SET status = %s WHERE id = %s",
                (status, artwork_id),
            )
            return cursor.rowcount > 0

    def delete_artwork(self, artwork_id):
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM artworks WHERE id = %s", (artwork_id,)
            )
            return cursor.rowcount > 0

    def add_activity(self, action, details):
        created = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO activities (action, details, created) VALUES (%s, %s, %s)",
                (action, details, created),
            )

    def list_activities(self, limit=50):
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM activities ORDER BY id DESC LIMIT %s", (limit,)
            ).fetchall()
        return [self._to_activity(row) for row in reversed(rows)]

    def close(self):
        pass


def create_storage():
    """Выбрать хранилище по переменным окружения."""
    # в docker compose задаётся DATABASE_URL, локально остаётся sqlite
    url = os.getenv("DATABASE_URL", "").strip()
    if url:
        return PostgresStorage(url)
    return SQLiteStorage(os.getenv("GALLERY_DB", "gallery.db"))
