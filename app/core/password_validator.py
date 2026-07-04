import re
from fastapi import HTTPException, status

# Самые простые запрещённые комбинации
FORBIDDEN_PASSWORDS = {
    "12345678", "123456789", "1234567890",
    "87654321", "98765432", "password1",
    "Qwerty123", "qwerty123", "Abc12345",
    "Admin123", "12345678!", "Password1!",
}


def validate_password(password: str) -> str:
    """
    Правила:
    - 8–16 символов
    - минимум 1 заглавная буква
    - минимум 1 строчная буква
    - минимум 1 цифра
    - минимум 1 спецсимвол
    - не входит в список запрещённых
    """
    errors = []

    if len(password) < 8:
        errors.append("минимум 8 символов")
    if len(password) > 16:
        errors.append("максимум 16 символов")
    if not re.search(r"[A-Z]", password):
        errors.append("минимум 1 заглавная буква")
    if not re.search(r"[a-z]", password):
        errors.append("минимум 1 строчная буква")
    if not re.search(r"\d", password):
        errors.append("минимум 1 цифра")
    if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\/?`~]", password):
        errors.append("минимум 1 спецсимвол (!@#$%^ и т.д.)")
    if password in FORBIDDEN_PASSWORDS:
        errors.append("пароль слишком простой, придумайте другой")

    if errors:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"password_errors": errors}
        )

    return password


def validate_name(name: str, field: str = "Имя") -> str:
    """
    Первая буква — заглавная, остальные — строчные.
    Только буквы (русские или латинские), дефис допустим.
    """
    if not name:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"{field}: не может быть пустым"
        )

    # Убираем лишние пробелы
    name = name.strip()

    # Только буквы и дефис
    if not re.match(r"^[A-Za-zА-ЯЁа-яё\-]+$", name):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"{field}: допустимы только буквы и дефис"
        )

    # Первая заглавная, остальные строчные
    formatted = name[0].upper() + name[1:].lower()
    return formatted
