from datetime import datetime
from sqlalchemy.orm import Session
from app.models import UserEntry, Title
from app.exceptions import NotFoundError, AccessDeniedError, ValidationAppError


def list_entries(db: Session, user_id: int, status: str | None = None):
    q = db.query(UserEntry).filter(UserEntry.user_id == user_id)
    if status:
        q = q.filter(UserEntry.status == status)
    return q.order_by(UserEntry.updated_at.desc()).all()


def get_entry(db: Session, entry_id: int, user_id: int) -> UserEntry:
    e = db.get(UserEntry, entry_id)
    if not e:
        raise NotFoundError("Запись не найдена")
    if e.user_id != user_id:
        raise AccessDeniedError("Это чужая запись")
    return e


def create_entry(db: Session, user_id: int, title_id: int, status: str,
                 rating: int | None, review: str | None) -> UserEntry:
    title = db.get(Title, title_id)
    if not title:
        raise ValidationAppError("Тайтл не найден")
    exists = db.query(UserEntry).filter(
        UserEntry.user_id == user_id, UserEntry.title_id == title_id
    ).first()
    if exists:
        raise ValidationAppError("Этот тайтл уже есть в вашей медиатеке")
    e = UserEntry(
        user_id=user_id, title_id=title_id, status=status,
        rating=rating, review=review,
        started_at=datetime.utcnow() if status in ("watching", "completed") else None,
        finished_at=datetime.utcnow() if status == "completed" else None,
    )
    db.add(e); db.commit(); db.refresh(e)
    return e


def update_entry(db: Session, entry_id: int, user_id: int, data: dict) -> UserEntry:
    e = get_entry(db, entry_id, user_id)
    if data.get("status"):
        e.status = data["status"]
        if e.status == "watching" and not e.started_at:
            e.started_at = datetime.utcnow()
        if e.status == "completed":
            e.finished_at = e.finished_at or datetime.utcnow()
    if "rating" in data:
        e.rating = data["rating"]
    if "review" in data:
        e.review = data["review"]
    e.updated_at = datetime.utcnow()
    db.commit(); db.refresh(e)
    return e


def delete_entry(db: Session, entry_id: int, user_id: int, is_admin: bool = False):
    e = db.get(UserEntry, entry_id)
    if not e:
        raise NotFoundError("Запись не найдена")
    if e.user_id != user_id and not is_admin:
        raise AccessDeniedError("Удалять можно только свои записи")
    db.delete(e); db.commit()