from sqlalchemy.orm import Session
from app.models import Title, Genre, TitleGenre
from app.exceptions import NotFoundError, AccessDeniedError, ValidationAppError


def list_titles(db: Session, q: str | None = None):
    query = db.query(Title)
    if q:
        query = query.filter(Title.name.ilike(f"%{q}%"))
    return query.order_by(Title.name).limit(500).all()


def get_title(db: Session, title_id: int) -> Title:
    t = db.get(Title, title_id)
    if not t:
        raise NotFoundError("Тайтл не найден")
    return t


def create_title(db: Session, user_id: int, name: str, kind: str,
                 year: int | None, description: str | None,
                 genre_names: list[str]) -> Title:
    if not name.strip():
        raise ValidationAppError("Название не может быть пустым")
    t = Title(name=name.strip(), kind=kind, year=year,
              description=description, created_by=user_id)
    genres = []
    for gname in genre_names:
        gname = gname.strip()
        if not gname:
            continue
        g = db.query(Genre).filter(Genre.name == gname).first()
        if not g:
            g = Genre(name=gname)
            db.add(g); db.flush()
        genres.append(g)
    t.genres = genres
    db.add(t); db.commit(); db.refresh(t)
    return t


def update_title(db: Session, title_id: int, user_id: int, is_admin: bool,
                 data: dict) -> Title:
    t = get_title(db, title_id)
    if t.created_by != user_id and not is_admin:
        raise AccessDeniedError("Редактировать можно только свои тайтлы")
    if data.get("name"):
        t.name = data["name"].strip()
    if data.get("kind"):
        t.kind = data["kind"]
    if "year" in data:
        t.year = data["year"]
    if "description" in data:
        t.description = data["description"]
    db.commit(); db.refresh(t)
    return t


def delete_title(db: Session, title_id: int, user_id: int, is_admin: bool):
    t = get_title(db, title_id)
    if t.created_by != user_id and not is_admin:
        raise AccessDeniedError("Удалять можно только свои тайтлы")
    db.delete(t); db.commit()