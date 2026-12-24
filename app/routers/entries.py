from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.dependencies import get_db, get_current_user
from app.models import User, Title
from app.services import entries as svc
from app.schemas import EntryCreate, EntryUpdate

router = APIRouter(prefix="/entries")


@router.get("")
def entries_list(request: Request, status: str | None = None,
                 db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    from app.main import templates
    items = svc.list_entries(db, user.id, status)
    return templates.TemplateResponse(
        request=request, name="entries/list.html",
        context={"user": user, "entries": items, "status": status}
    )


@router.get("/new")
def entry_new(request: Request, title_id: int | None = None,
              db: Session = Depends(get_db),
              user: User = Depends(get_current_user)):
    from app.main import templates
    titles = db.query(Title).order_by(Title.name).all()
    return templates.TemplateResponse(
        request=request, name="entries/form.html",
        context={"user": user, "entry": None, "titles": titles,
                 "preselected_title_id": title_id, "error": None}
    )


@router.post("/new")
def entry_create(request: Request, title_id: int = Form(...),
                 status: str = Form("planned"), rating: str = Form(""),
                 review: str = Form(""), db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    from app.main import templates
    try:
        data = EntryCreate(
            title_id=title_id, status=status,
            rating=int(rating) if rating else None,
            review=review or None,
        )
        svc.create_entry(db, user.id, data.title_id, data.status, data.rating, data.review)
    except Exception as e:
        titles = db.query(Title).order_by(Title.name).all()
        return templates.TemplateResponse(
            request=request, name="entries/form.html",
            context={"user": user, "entry": None, "titles": titles,
                     "error": getattr(e, "detail", str(e))}, status_code=422
        )
    return RedirectResponse("/entries", status_code=303)


@router.get("/{entry_id}")
def entry_detail(entry_id: int, request: Request,
                 db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    from app.main import templates
    e = svc.get_entry(db, entry_id, user.id)
    return templates.TemplateResponse(
        request=request, name="entries/detail.html",
        context={"user": user, "entry": e}
    )


@router.get("/{entry_id}/edit")
def entry_edit(entry_id: int, request: Request,
               db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    from app.main import templates
    e = svc.get_entry(db, entry_id, user.id)
    return templates.TemplateResponse(
        request=request, name="entries/form.html",
        context={"user": user, "entry": e, "titles": None, "error": None}
    )


@router.post("/{entry_id}/edit")
def entry_update(entry_id: int, request: Request,
                 status: str = Form("planned"), rating: str = Form(""),
                 review: str = Form(""), db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    from app.main import templates
    try:
        data = EntryUpdate(
            status=status, rating=int(rating) if rating else None,
            review=review or None,
        )
        svc.update_entry(db, entry_id, user.id, data.model_dump())
    except Exception as e:
        e_obj = db.get(svc.UserEntry, entry_id)
        return templates.TemplateResponse(
            request=request, name="entries/form.html",
            context={"user": user, "entry": e_obj, "titles": None,
                     "error": getattr(e, "detail", str(e))}, status_code=422
        )
    return RedirectResponse(f"/entries/{entry_id}", status_code=303)


@router.post("/{entry_id}/delete")
def entry_delete(entry_id: int, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    svc.delete_entry(db, entry_id, user.id, is_admin=(user.role == "admin"))
    return RedirectResponse("/entries", status_code=303)