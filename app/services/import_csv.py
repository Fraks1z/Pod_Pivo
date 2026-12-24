import csv
import io
from sqlalchemy.orm import Session
from app.models import Title, UserEntry, Genre
from datetime import datetime

VALID_KINDS = {"movie", "series", "anime"}
VALID_STATUSES = {"planned", "watching", "completed", "dropped"}


def import_entries_csv(db: Session, user_id: int, file_bytes: bytes) -> dict:
    added = 0
    skipped = 0
    errors: list[str] = []

    try:
        text = file_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        return {"added": 0, "skipped": 0, "errors": ["Файл не в UTF-8"]}

    reader = csv.DictReader(io.StringIO(text))
    required = {"title_name", "kind", "year", "status", "rating"}
    if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
        return {
            "added": 0, "skipped": 0,
            "errors": [f"CSV должен содержать колонки: {', '.join(sorted(required))}"]
        }

    for i, row in enumerate(reader, start=2):  # start=2 — с учётом заголовка
        name = (row.get("title_name") or "").strip()
        kind = (row.get("kind") or "").strip().lower()
        status = (row.get("status") or "planned").strip().lower()
        year_raw = (row.get("year") or "").strip()
        rating_raw = (row.get("rating") or "").strip()

        if not name:
            errors.append(f"Строка {i}: пустое название")
            skipped += 1
            continue
        if kind not in VALID_KINDS:
            errors.append(f"Строка {i}: неверный kind '{kind}'")
            skipped += 1
            continue
        if status not in VALID_STATUSES:
            errors.append(f"Строка {i}: неверный status '{status}'")
            skipped += 1
            continue

        year = None
        if year_raw:
            if not year_raw.isdigit() or not (1888 <= int(year_raw) <= 2100):
                errors.append(f"Строка {i}: неверный год '{year_raw}'")
                skipped += 1
                continue
            year = int(year_raw)

        rating = None
        if rating_raw:
            if not rating_raw.isdigit() or not (1 <= int(rating_raw) <= 10):
                errors.append(f"Строка {i}: неверная оценка '{rating_raw}'")
                skipped += 1
                continue
            rating = int(rating_raw)


        title = db.query(Title).filter(Title.name == name).first()
        if not title:
            title = Title(name=name, kind=kind, year=year, created_by=user_id)
            db.add(title)
            db.flush()


        exists = db.query(UserEntry).filter(
            UserEntry.user_id == user_id,
            UserEntry.title_id == title.id
        ).first()
        if exists:
            skipped += 1
            continue

        entry = UserEntry(
            user_id=user_id,
            title_id=title.id,
            status=status,
            rating=rating,
            started_at=datetime.utcnow() if status in ("watching", "completed") else None,
            finished_at=datetime.utcnow() if status == "completed" else None,
        )
        db.add(entry)
        added += 1

    db.commit()
    return {"added": added, "skipped": skipped, "errors": errors}