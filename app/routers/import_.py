from fastapi import APIRouter, Depends, Request, UploadFile, File
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.dependencies import get_db, get_current_user
from app.models import User
from app.services.import_csv import import_entries_csv

router = APIRouter()


@router.get("/import")
def import_page(request: Request, user: User = Depends(get_current_user)):
    from app.main import templates
    return templates.TemplateResponse(
        request=request, name="import.html",
        context={"user": user, "report": None, "error": None}
    )


@router.post("/import")
async def import_post(request: Request,
                      file: UploadFile = File(...),
                      db: Session = Depends(get_db),
                      user: User = Depends(get_current_user)):
    from app.main import templates
    if not file.filename or not file.filename.lower().endswith(".csv"):
        return templates.TemplateResponse(
            request=request, name="import.html",
            context={"user": user, "report": None, "error": "Нужен файл .csv"},
            status_code=400
        )
    data = await file.read()
    if len(data) > 5 * 1024 * 1024:  # 5 MB
        return templates.TemplateResponse(
            request=request, name="import.html",
            context={"user": user, "report": None, "error": "Файл больше 5 МБ"},
            status_code=400
        )
    report = import_entries_csv(db, user.id, data)
    return templates.TemplateResponse(
        request=request, name="import.html",
        context={"user": user, "report": report, "error": None}
    )