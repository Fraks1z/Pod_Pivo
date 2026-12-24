from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.dependencies import get_db, get_current_user
from app.models import User
from app.services import titles as svc
from app.exceptions import ValidationAppError

router = APIRouter(prefix="/titles")


@router.get("")
def titles_list(request: Request, q: str | None = None,
                db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    from app.main import templates
    items = svc.list_titles(db, q)
    return templates.TemplateResponse(
        request=request, name="titles/list.html",
        context={"user": user, "titles": items, "q": q}
    )


@router.get("/new")
def title_new(request: Request, user: User = Depends(get_current_user)):
    from app.main import templates
    return templates.TemplateResponse(
        request=request, name="titles/form.html",
        context={"user": user, "title": None, "error": None}
    )


@router.post("/new")
def title_create(request: Request,
                 name: str = Form(...), kind: str = Form("movie"),
                 year: str = Form(""), description: str = Form(""),
                 genres: str = Form(""),
                 db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    from app.main import templates
    try:
        if kind not in ("movie", "series", "anime"):
            raise ValidationAppError("Неверный тип")
        y = int(year) if year.strip().isdigit() else None
        if y and not (1888 <= y <= 2100):
            raise ValidationAppError("Неверный год")
        genre_list = [g.strip() for g in genres.split(",") if g.strip()]
        t = svc.create_title(db, user.id, name, kind, y,
                             description or None, genre_list)
        # после создания тайтла — сразу редирект в форму новой записи медиатеки
        return RedirectResponse(f"/entries/new?title_id={t.id}", status_code=303)
    except Exception as e:
        return templates.TemplateResponse(
            request=request, name="titles/form.html",
            context={"user": user, "title": None,
                     "error": getattr(e, "detail", str(e))}, status_code=422
        )


@router.get("/{title_id}/edit")
def title_edit(title_id: int, request: Request,
               db: Session = Depends(get_db),
               user: User = Depends(get_current_user)):
    from app.main import templates
    t = svc.get_title(db, title_id)
    return templates.TemplateResponse(
        request=request, name="titles/form.html",
        context={"user": user, "title": t, "error": None}
    )


@router.post("/{title_id}/edit")
def title_update(title_id: int, request: Request,
                 name: str = Form(...), kind: str = Form("movie"),
                 year: str = Form(""), description: str = Form(""),
                 db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    from app.main import templates
    try:
        y = int(year) if year.strip().isdigit() else None
        svc.update_title(db, title_id, user.id, user.role == "admin",
                         {"name": name, "kind": kind, "year": y,
                          "description": description or None})
    except Exception as e:
        t = db.get(svc.Title, title_id)
        return templates.TemplateResponse(
            request=request, name="titles/form.html",
            context={"user": user, "title": t,
                     "error": getattr(e, "detail", str(e))}, status_code=422
        )
    return RedirectResponse("/titles", status_code=303)


@router.post("/{title_id}/delete")
def title_delete(title_id: int, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    svc.delete_title(db, title_id, user.id, user.role == "admin")
    return RedirectResponse("/titles", status_code=303)