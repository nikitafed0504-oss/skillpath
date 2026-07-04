@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   SkillPath - запуск
echo ============================================

REM 1. Создаём окружение, если его нет или оно не под эту систему
if not exist "venv\Scripts\python.exe" (
    echo [1/4] Создаю виртуальное окружение...
    python -m venv venv
    if errorlevel 1 (
        echo ОШИБКА: не найден Python. Установи Python 3.11+ с python.org
        echo и поставь галочку "Add Python to PATH".
        pause
        exit /b 1
    )
)

REM 2. Ставим зависимости
echo [2/4] Устанавливаю зависимости...
call venv\Scripts\python.exe -m pip install --upgrade pip >nul
call venv\Scripts\python.exe -m pip install -r requirements.txt

REM 3. Инициализируем БД (создаст таблицы/роли, если их нет)
echo [3/4] Готовлю базу данных...
call venv\Scripts\python.exe -m app.database.init_db

REM 4. Запускаем сервер
echo [4/4] Запускаю сервер: http://localhost:8000
echo (Останов — Ctrl+C)
call venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000

pause
