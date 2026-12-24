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

- app/ — основное приложение
  - main.py — точка входа FastAPI, подключение роутеров
  - dependencies.py — зависимости
  - exceptions.py — обработчики исключений
- datasets/ — наборы данных
- scripts/ — вспомогательные скрипты
- static/ — CSS, JS, изображения
- templates/ — HTML-шаблоны Jinja2
- requirements.txt — зависимости
- test.csv — тестовые данные
- .gitignore — что не загружать в Git
- README.md — описание проекта


## Требования

- Python 3.15+
- PostgreSQL 



