from fastapi import FastAPI, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from sqlalchemy.ext.asyncio import AsyncSession

from .routers import auth, export
from .auth import get_current_user
from .dependencies import get_db_session
from ..bot.db.requests import (
    count_total_users,
    count_premium_users,
    count_total_files,
)

app = FastAPI(title="Telegram Auto-Filter Bot Admin Panel")

app.mount("/static", StaticFiles(directory="web/static"), name="static")
templates = Jinja2Templates(directory="web/templates")

app.include_router(auth.router)
app.include_router(export.router)


@app.get("/")
async def dashboard(
    request: Request,
    username: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
):
    total_users = await count_total_users(db)
    premium_users = await count_premium_users(db)
    total_files = await count_total_files(db)

    context = {
        "request": request,
        "username": username,
        "total_users": total_users,
        "premium_users": premium_users,
        "total_files": total_files,
    }
    return templates.TemplateResponse("dashboard.html", context)
