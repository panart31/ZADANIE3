# -*- coding: utf-8 -*-
"""Веб-версия галереи на FastAPI."""

from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from ..exceptions import GalleryError
from ..models import MAX_YEAR, STYLES, STATUSES, format_price
from ..service import GalleryService
from ..storage import create_storage

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def create_app(storage=None):
    """Создать приложение с указанным или выбранным хранилищем."""
    storage = storage or create_storage()
    service = GalleryService(storage)

    @asynccontextmanager
    async def lifespan(app):
        # при остановке приложения закрываем хранилище
        yield
        service.close()

    app = FastAPI(title="Виртуальная галерея искусства", lifespan=lifespan)
    app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
    app.state.service = service

    def render(request, error="", status_code=200, form=None):
        """Собрать страницу с текущими данными."""
        artworks = service.list_artworks()
        stats = service.stats()
        activities = service.activities(20)
        chart = service.activity_by_day(7)
        max_count = max([item["count"] for item in chart] + [1])
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "request": request,
                "artworks": artworks,
                "stats": stats,
                "total_price": format_price(stats["total_price"]),
                "styles": STYLES,
                "statuses": STATUSES,
                "style_counts": service.style_counts(),
                "activities": activities,
                "chart": chart,
                "max_count": max_count,
                "error": error,
                "form": form or {},
                "max_year": MAX_YEAR,
            },
            status_code=status_code,
        )

    @app.get("/")
    def index(request: Request, error: str = ""):
        """Главная страница каталога."""
        return render(request, error)

    @app.post("/artworks")
    def add_artwork(
        request: Request,
        title: str = Form(""),
        author: str = Form(""),
        year: str = Form(""),
        style: str = Form(""),
        technique: str = Form(""),
        size: str = Form(""),
        price: str = Form(""),
        status: str = Form("В запаснике"),
        inventory: str = Form(""),
    ):
        """Добавить работу из HTML-формы."""
        form = {
            "title": title, "author": author, "year": year, "style": style,
            "technique": technique, "size": size, "price": price,
            "status": status, "inventory": inventory,
        }
        # форма приходит строками, поэтому числа переводим отдельно
        try:
            year_value = int(year)
        except ValueError:
            return render(request, "год должен быть целым числом", 400, form)
        try:
            price_value = float(price.replace(",", "."))
        except ValueError:
            return render(request, "оценка должна быть числом", 400, form)
        try:
            service.add_artwork(title, author, year_value, style, technique,
                               size, price_value, status, inventory)
        except GalleryError as error:
            # ошибку показываем на той же странице, введённые поля сохраняем
            return render(request, str(error), 400, form)
        # после POST перенаправляем, чтобы форма не отправлялась повторно
        return RedirectResponse("/", status_code=303)

    @app.post("/artworks/{artwork_id}/status")
    def change_status(artwork_id: int, status: str = Form(...)):
        """Сменить статус работы из веб-формы."""
        try:
            service.set_status(artwork_id, status)
        except GalleryError as error:
            return RedirectResponse(f"/?error={quote(str(error))}", status_code=303)
        return RedirectResponse("/", status_code=303)

    @app.post("/artworks/{artwork_id}/delete")
    def delete_artwork(artwork_id: int):
        """Удалить работу из веб-каталога."""
        try:
            service.remove_artwork(artwork_id)
        except GalleryError as error:
            return RedirectResponse(f"/?error={quote(str(error))}", status_code=303)
        return RedirectResponse("/", status_code=303)

    @app.get("/health")
    def health():
        """Проверка, что веб-сервис запущен."""
        return {"status": "ok"}

    return app
