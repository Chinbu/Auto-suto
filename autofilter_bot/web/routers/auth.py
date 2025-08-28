from fastapi import APIRouter, Depends, HTTPException, status, Form, Response, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from ..auth import create_access_token
from ...bot.config import WEB_ADMIN_USERNAME, WEB_ADMIN_PASSWORD

router = APIRouter(tags=["Authentication"])
templates = Jinja2Templates(directory="web/templates")


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.post("/login")
async def login_for_access_token(
    response: Response, username: str = Form(...), password: str = Form(...)
):
    # In a real app, you would look up the user in the DB. Here we use config vars.
    is_username_correct = username == WEB_ADMIN_USERNAME
    is_password_correct = password == WEB_ADMIN_PASSWORD

    if not (is_username_correct and is_password_correct):
        # Redirect back to login with an error message
        return RedirectResponse(
            url="/login?error=1", status_code=status.HTTP_302_FOUND
        )

    access_token = create_access_token(data={"sub": username})

    # Set the token in an HTTP-only cookie and redirect to the dashboard
    response = RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    response.set_cookie(
        key="access_token", value=f"Bearer {access_token}", httponly=True
    )
    return response


@router.get("/logout")
async def logout(response: Response):
    response = RedirectResponse(url="/login")
    response.delete_cookie(key="access_token")
    return response
