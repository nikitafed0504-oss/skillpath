from pydantic import BaseModel, EmailStr, field_validator
from app.core.password_validator import validate_password, validate_name


class RegisterRequest(BaseModel):
    """Данные для регистрации нового пользователя."""
    first_name: str
    last_name: str
    email: EmailStr
    password: str
    password2: str  # подтверждение пароля

    @field_validator("first_name")
    @classmethod
    def check_first_name(cls, v):
        return validate_name(v, "Имя")

    @field_validator("last_name")
    @classmethod
    def check_last_name(cls, v):
        return validate_name(v, "Фамилия")

    @field_validator("password")
    @classmethod
    def check_password(cls, v):
        return validate_password(v)

    @field_validator("password2")
    @classmethod
    def passwords_match(cls, v, info):
        if "password" in info.data and v != info.data["password"]:
            from fastapi import HTTPException, status
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Пароли не совпадают"
            )
        return v


class LoginRequest(BaseModel):
    """Данные для входа."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Ответ после успешного входа/регистрации."""
    access_token: str
    token_type: str = "bearer"
    user_id: int
    first_name: str
    last_name: str
    role: str


class UserResponse(BaseModel):
    """Данные пользователя (для /me и других эндпоинтов)."""
    id: int
    first_name: str
    last_name: str
    email: str
    role: str
    is_active: bool

    class Config:
        from_attributes = True
