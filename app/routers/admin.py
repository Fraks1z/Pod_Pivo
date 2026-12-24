from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.dependencies import get_db, require_admin
from app.models import User, Title, User as UserModel
from app.services import titles as titles_svc
from app.models import User

router = APIRouter(prefix="/admin")


@router.get("")
def admin_index(request: Request, user: User = Depends(require_admin)):
    from app.main import templates
    return templates.TemplateResponse(
        request=request, name="admin/index.html",
        context={"user": user}
    )


@router.get("/titles")
def admin_titles(request: Request, q: str | None = None,
                 db: Session = Depends(get_db),
                 user: User = Depends(require_admin)):
    from app.main import templates
    items = titles_svc.list_titles(db, q)
    return templates.TemplateResponse(
        request=request, name="admin/titles.html",
        context={"user": user, "titles": items, "q": q}
    )


@router.get("/users")
def admin_users(request: Request, db: Session = Depends(get_db),
                user: User = Depends(require_admin)):
    from app.main import templates
    users = db.query(User).order_by(User.id).all()
    return templates.TemplateResponse(
        request=request, name="admin/users.html",
        context={"user": user, "users": users}
    )