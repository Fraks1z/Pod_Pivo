# Pod_Pivo

Веб-приложение на Python (FastAPI) с шаблонами Jinja2, базой данных SQLAlchemy и статикой.

## Стек

- **Python 3.15**
- **FastAPI** — веб-фреймворк
- **Uvicorn** — ASGI-сервер
- **SQLAlchemy** — ORM
- **Jinja2** — шаблонизатор
- **psycopg2-binary** — драйвер PostgreSQL

## Структура проекта
Pod_Pivo/
├── app/ # основное приложение
│ ├── main.py # точка входа, подключение роутеров
│ ├── dependencies.py
│ ├── exceptions.py
│ └── database.py
├── datasets/ # данные
├── scripts/ # вспомогательные скрипты
├── static/ # статические файлы (CSS, JS, изображения)
├── templates/ # HTML-шаблоны
├── requirements.txt # зависимости
└── README.md
text


## Требования

- Python 3.15+
- PostgreSQL (если используется)



