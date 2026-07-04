from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models.user import User
from app.models.role import Role
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from app.core.security import hash_password, verify_password, create_access_token
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/api/auth", tags=["Авторизация"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    """
    Регистрация нового пользователя.
    Роль по умолчанию — 'user'.
    """
    # 1. Проверяем — email уже занят?
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь с таким email уже существует"
        )

    # 2. Получаем роль 'user' (id=1)
    role = db.query(Role).filter(Role.name == "user").first()
    if not role:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Роли не инициализированы. Запустите init_db.py"
        )

    # 3. Создаём пользователя
    new_user = User(
        first_name=data.first_name,
        last_name=data.last_name,
        email=data.email,
        password_hash=hash_password(data.password),
        role_id=role.id,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # 4. Выдаём JWT токен сразу после регистрации
    token = create_access_token({"sub": str(new_user.id)})

    return TokenResponse(
        access_token=token,
        user_id=new_user.id,
        first_name=new_user.first_name,
        last_name=new_user.last_name,
        role=role.name,
    )


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    """
    Вход по email + пароль.
    Возвращает JWT токен.
    """
    # 1. Ищем пользователя
    user = db.query(User).filter(User.email == data.email).first()

    # 2. Проверяем пароль (намеренно одно сообщение чтобы не раскрывать существование email)
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Аккаунт заблокирован"
        )

    # 3. Выдаём токен
    token = create_access_token({"sub": str(user.id)})

    return TokenResponse(
        access_token=token,
        user_id=user.id,
        first_name=user.first_name,
        last_name=user.last_name,
        role=user.role.name,
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """
    Возвращает данные текущего авторизованного пользователя.
    Требует заголовок: Authorization: Bearer <token>
    """
    return UserResponse(
        id=current_user.id,
        first_name=current_user.first_name,
        last_name=current_user.last_name,
        email=current_user.email,
        role=current_user.role.name,
        is_active=current_user.is_active,
    )
