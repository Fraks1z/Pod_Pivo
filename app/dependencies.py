from app.database import SessionLocal
from app.exceptions import AccessDeniedError
from app.models import User
from fastapi import Request, Depends
from sqlalchemy.orm import Session
from app.services.auth import get_user_by_session
from app.exceptions import NotAuthenticatedError

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    session_id = request.cookies.get("session_id")
    return get_user_by_session(db, session_id)

def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise AccessDeniedError("Доступ только для администратора")
    return user

def optional_user(request: Request, db: Session = Depends(get_db)):
    sid = request.cookies.get("session_id")
    if not sid:
        return None
    try:
        return get_user_by_session(db, sid)
    except NotAuthenticatedError:
        return None