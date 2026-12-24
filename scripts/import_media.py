import csv
import gzip
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import SessionLocal, Base, engine
import app.models as m

IMDB_KIND = {"movie": "movie", "tvSeries": "series", "tvMiniSeries": "series", "tvMovie": "movie"}
IMDB_GENRE = {"Action": "Action", "Drama": "Drama", "Comedy": "Comedy", "Fantasy": "Fantasy",
              "Sci-Fi": "Sci-Fi", "Thriller": "Thriller", "Horror": "Horror", "Romance": "Romance",
              "Adventure": "Adventure", "Mystery": "Mystery", "Crime": "Crime", "Animation": "Anime"}

ANIME_KIND = {"TV": "series", "Movie": "movie", "OVA": "anime", "ONA": "anime", "Special": "anime"}

def get_or_create_genre(db, cache, name):
    if name not in cache:
        g = db.query(m.Genre).filter_by(name=name).first()
        if not g:
            g = m.Genre(name=name)
            db.add(g); db.flush()
        cache[name] = g
    return cache[name]

def run(imdb_limit=2500, anime_limit=2000):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        admin = db.query(m.User).filter_by(username="admin").first()
        if not admin:
            print("Сначала запусти seed.py (нужен admin).")
            return

        genre_cache = {}
        existing = {r[0].lower() for r in db.query(m.Title.name).all()}
        added = 0

        imdb_path = Path("datasets/title.basics.tsv.gz")
        if imdb_path.exists():
            with gzip.open(imdb_path, "rt", encoding="utf-8") as f:
                reader = csv.DictReader(f, delimiter="\t")
                imdb_added = 0
                for row in reader:
                    if imdb_added >= imdb_limit:
                        break
                    if row["isAdult"] == "1":
                        continue
                    kind = IMDB_KIND.get(row["titleType"])
                    if not kind:
                        continue
                    name = row["primaryTitle"]
                    if not name or name.lower() in existing:
                        continue
                    year = int(row["startYear"]) if row["startYear"].isdigit() else None
                    if year and (year < 1900 or year > 2026):
                        continue

                    t = m.Title(name=name, kind=kind, year=year, created_by=admin.id)
                    gs = row["genres"].split(",") if row["genres"] != "\\N" else []
                    t.genres = [get_or_create_genre(db, genre_cache, IMDB_GENRE[g])
                                for g in gs if g in IMDB_GENRE]
                    db.add(t)
                    existing.add(name.lower())
                    imdb_added += 1
                    added += 1
                    if added % 200 == 0:
                        db.commit()
                        print(f"Добавлено {added}...")
                print(f"IMDb: +{imdb_added}")
        else:
            print("IMDb не найден, пропускаем.")

        # ===== 2. Anime CSV: аниме (под колонки MyAnimeList-датасета) =====
        anime_path = Path("datasets/anime.csv")
        if anime_path.exists():
            with open(anime_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                anime_added = 0
                for row in reader:
                    if anime_added >= anime_limit:
                        break
                    # имя: Name, если пусто — English name, потом Other name
                    name = (row.get("Name") or row.get("English name")
                            or row.get("Other name") or "").strip()
                    if not name or name.lower() in existing:
                        continue

                    type_raw = (row.get("Type") or "TV").strip()
                    kind = ANIME_KIND.get(type_raw, "anime")

                    # год из Aired: "Apr 3, 1998 to Apr 24, 1999" → 1998 (первый год)
                    aired = (row.get("Aired") or "").strip()
                    year = None
                    for token in aired.replace(",", " ").split():
                        if token.isdigit() and len(token) == 4:
                            year = int(token)
                            break

                    description = (row.get("Synopsis") or "").strip() or None
                    poster_url = (row.get("Image URL") or "").strip() or None

                    t = m.Title(
                        name=name,
                        kind=kind,
                        year=year,
                        description=description,
                        poster_url=poster_url,
                        created_by=admin.id,
                    )

                    genres_raw = (row.get("Genres") or "").strip()
                    genres = [g.strip() for g in genres_raw.split(",") if g.strip()]
                    t.genres = [get_or_create_genre(db, genre_cache, g) for g in
                        genres[:5]]

                    db.add(t)
                    existing.add(name.lower())
                    anime_added += 1
                    added += 1
                    if added % 200 == 0:
                        db.commit()
                        print(f"Добавлено {added}...")
                print(f"Anime: +{anime_added}")
        else:
            print("anime.csv не найден, пропускаем.")

        db.commit()
        print(f"Готово. Всего добавлено {added}.")
    finally:
        db.close()

if __name__ == "__main__":
    run()