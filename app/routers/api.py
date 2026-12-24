from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.dependencies import get_db, get_current_user
from app.models import User
from app.services import entries as svc
from app.exceptions import AccessDeniedError, NotFoundError

router = APIRouter(prefix="/api")


class StatusIn(BaseModel):
    status: str


@router.post("/entries/{entry_id}/status")
def change_status(entry_id: int, payload: StatusIn,
                  db: Session = Depends(get_db),
                  user: User = Depends(get_current_user)):
    try:
        e = svc.update_entry(db, entry_id, user.id, {"status": payload.status})
        return {"ok": True, "id": e.id, "status": e.status}
    except (NotFoundError, AccessDeniedError) as ex:
        return {"ok": False, "detail": ex.detail}