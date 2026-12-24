from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, JSONResponse
from app.database import Base, engine
import app.models
from app.routers import auth as auth_router
from app.exceptions import AppError, NotAuthenticatedError, AccessDeniedError
from app.dependencies import optional_user
from app.routers import entries as entries_router
from app.routers import import_ as import_router
from app.routers import api as api_router
from app.routers import titles as titles_router
from app.routers import admin as admin_router

app = FastAPI(title="Media Tracker")
Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="app/templates")

app.include_router(auth_router.router)

@app.exception_handler(NotAuthenticatedError)
async def not_auth_handler(request: Request, exc: NotAuthenticatedError):
    if request.url.path.startswith("/api"):
        return JSONResponse({"detail": exc.detail}, status_code=401)
    return RedirectResponse("/login", status_code=303)

@app.exception_handler(AccessDeniedError)
async def access_denied_handler(request: Request, exc: AccessDeniedError):
    if request.url.path.startswith("/api"):
        return JSONResponse({"detail": exc.detail}, status_code=403)
    return templates.TemplateResponse(
        request=request, name="error.html",
        context={"message": exc.detail, "code": 403}, status_code=403
    )

@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)

@app.get("/")
def index(request: Request, user=Depends(optional_user)):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"user": user},
    )

app.include_router(entries_router.router)
app.include_router(import_router.router)
app.include_router(api_router.router)
app.include_router(titles_router.router)
app.include_router(admin_router.router)
#uvicorn app.main:app --reload --port 8000
#source .venv/bin/activate