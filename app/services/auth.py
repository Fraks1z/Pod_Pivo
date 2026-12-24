import uuid
from datetime import datetime, timedelta
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from app.config import SESSION_TTL_DAYS
from app.models import User, SessionModel
from app.exceptions import NotAuthenticatedError, ValidationAppError

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(p: str) -> str:
    return pwd_ctx.hash(p)

def verify_password(p: str, hashed: str) -> bool:
    return pwd_ctx.verify(p, hashed)

def create_session(db: Session, user: User) -> SessionModel:
    s = SessionModel(
        id=uuid.uuid4().hex,
        user_id=user.id,
        expires_at=datetime.utcnow() + timedelta(days=SESSION_TTL_DAYS),
    )
    db.add(s)
    db.commit()
    db.refresh(s)
    return s

def get_user_by_session(db: Session, session_id: str | None) -> User:
    if not session_id:
        raise NotAuthenticatedError("Требуется авторизация")
    s = db.get(SessionModel, session_id)
    if not s or s.expires_at < datetime.utcnow():
        raise NotAuthenticatedError("Сессия истекла")
    user = db.get(User, s.user_id)
    if not user:
        raise NotAuthenticatedError("Пользователь не найден")
    return user

def delete_session(db: Session, session_id: str):
    s = db.get(SessionModel, session_id)
    if s:
        db.delete(s)
        db.commit()