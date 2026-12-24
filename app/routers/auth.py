from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.dependencies import get_db
from app.models import User
from app.schemas import UserRegister
from app.services.auth import hash_password, verify_password, create_session, delete_session
from app.exceptions import ValidationAppError

router = APIRouter()

@router.get("/login")
def login_page(request: Request):
    from app.main import templates
    return templates.TemplateResponse(request=request, name="auth/login.html", context={"error": None})

@router.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    from app.main import templates
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.hashed_password):
        return templates.TemplateResponse(
            request=request, name="auth/login.html",
            context={"error": "Неверный логин или пароль"}, status_code=401
        )
    s = create_session(db, user)
    resp = RedirectResponse("/", status_code=303)
    resp.set_cookie("session_id", s.id, httponly=True, samesite="lax", max_age=60*60*24*7)
    return resp

@router.get("/register")
def register_page(request: Request):
    from app.main import templates
    return templates.TemplateResponse(request=request, name="auth/register.html", context={"error": None})

@router.post("/register")
def register(request: Request, username: str = Form(...), email: str = Form(...),
             password: str = Form(...), db: Session = Depends(get_db)):
    from app.main import templates
    try:
        data = UserRegister(username=username, email=email, password=password)
    except Exception as e:
        return templates.TemplateResponse(
            request=request, name="auth/register.html",
            context={"error": str(e)}, status_code=422
        )
    if db.query(User).filter((User.username == data.username) | (User.email == data.email)).first():
        return templates.TemplateResponse(
            request=request, name="auth/register.html",
            context={"error": "Пользователь с таким логином или email уже существует"}, status_code=400
        )
    u = User(username=data.username, email=data.email,
             hashed_password=hash_password(data.password), role="user")
    db.add(u); db.commit()
    return RedirectResponse("/login", status_code=303)

@router.post("/logout")
def logout(request: Request, db: Session = Depends(get_db)):
    sid = request.cookies.get("session_id")
    if sid:
        delete_session(db, sid)
    resp = RedirectResponse("/login", status_code=303)
    resp.delete_cookie("session_id")
    return resp