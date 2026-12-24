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
├── .idea/                      
├── .venv/                      
│   └── lib/
│       └── python3.15/
│           └── site-packages/
├── app/
│   ├── main.py                 
│   ├── dependencies.py         
│   ├── exceptions.py           
│   └── ...                     # роутеры, модели, сервисы
├── datasets/                   
├── scripts/                    
├── static/                     
├── templates/                  
├── requirements.txt            
├── test.csv                    
├── .gitignore                  
└── README.md                   

## Требования

- Python 3.15+
- PostgreSQL 



