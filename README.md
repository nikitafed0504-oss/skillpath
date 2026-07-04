# SkillPath

Веб-платформа «Компетенции»: регистрация/вход (JWT), личный кабинет,
тесты по ИТ-темам и ИИ-собеседование через локальную модель **Ollama**.

Стек: **FastAPI** (Python) + **SQLite** + статический фронтенд (HTML/CSS/JS).

---

## Что нужно установить

1. **Python 3.11+** — https://www.python.org/downloads/
   При установке на Windows обязательно поставь галочку **«Add Python to PATH»**.
2. *(необязательно, для ИИ)* **Ollama** — https://ollama.com/download
   Без него сайт полностью работает: тесты берутся из встроенного банка вопросов,
   а ИИ-собеседование покажет подсказку, что нужно включить Ollama.
3. *(рекомендуется)* **VS Code** — https://code.visualstudio.com/ — удобно открыть папку проекта.

---

## Быстрый запуск

### Windows
Дважды кликни файл **`run.bat`** (или запусти его в терминале).
Он сам создаст окружение, поставит зависимости, создаст БД и запустит сервер.

### macOS / Linux
```bash
chmod +x run.sh
./run.sh
```

После запуска открой в браузере: **http://localhost:8000**

> В архиве лежит папка `venv/` — она собрана под Windows. На macOS/Linux
> скрипт `run.sh` создаст новое окружение автоматически, так что это не проблема.

---

## Ручной запуск (если хочется по шагам)

```bash
# 1. Создать виртуальное окружение
python -m venv venv

# 2. Активировать его
#    Windows:
venv\Scripts\activate
#    macOS/Linux:
source venv/bin/activate

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Создать таблицы и роли в базе (один раз)
python -m app.database.init_db

# 5. Запустить сервер
uvicorn main:app --reload --port 8000
```

Открыть: http://localhost:8000
Документация API (Swagger): http://localhost:8000/docs

---

## Включить ИИ (Ollama) — по желанию

```bash
# 1. Установи Ollama с ollama.com и запусти приложение
# 2. Скачай модель (лёгкая, ~2 ГБ):
ollama pull qwen2.5:3b
```

Модель настраивается в файле `.env`:
```
OLLAMA_MODEL=qwen2.5:3b
```
Можно указать другую (например `qwen2.5:7b`) — главное, чтобы она была
в списке `ollama list`.

---

## Страницы

| URL | Страница |
|-----|----------|
| `/` | Главная (лендинг) |
| `/auth` | Вход / регистрация |
| `/dashboard` | Личный кабинет |
| `/tests` | Тесты |
| `/interview` | ИИ-собеседование |

## Основные API-эндпоинты

| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/auth/register` | Регистрация |
| POST | `/api/auth/login` | Вход |
| GET  | `/api/auth/me` | Текущий пользователь (нужен токен) |
| POST | `/api/tests/start` | Создать тест, получить темы |
| POST | `/api/tests/generate_theme` | Сгенерировать вопросы по теме |
| POST | `/api/tests/grade` | Проверить ответы |
| POST | `/api/ai/chat` | ИИ-собеседование |
| GET  | `/health` | Проверка, что сервер жив |

---

## Структура проекта

```
SkillPaTh/
├── main.py                     — точка входа FastAPI
├── requirements.txt            — зависимости
├── .env                        — настройки (ключ JWT, модель ИИ)
├── skillpath.db                — база SQLite (создаётся автоматически)
├── run.bat / run.sh            — запуск в один клик
├── app/
│   ├── core/
│   │   ├── security.py         — JWT + bcrypt
│   │   ├── dependencies.py     — get_current_user, require_role
│   │   └── password_validator.py — правила паролей и имён
│   ├── database/
│   │   ├── database.py         — подключение к SQLite
│   │   └── init_db.py          — создание таблиц и ролей
│   ├── models/                 — таблицы users, roles
│   ├── schemas/                — Pydantic-схемы
│   └── routers/
│       ├── auth.py             — регистрация/вход/профиль
│       ├── tests.py            — тесты (ИИ + резервный банк)
│       └── ai.py               — ИИ-собеседование
└── static/                     — фронтенд (index, auth, dashboard, tests, interview)
```

## Частые проблемы

- **`'python' не является внутренней командой`** — Python не в PATH.
  Переустанови Python с галочкой «Add Python to PATH» или используй `py` вместо `python`.
- **Порт 8000 занят** — запусти на другом порту: `uvicorn main:app --port 8001`
  (и открывай `http://localhost:8001`).
- **ИИ отвечает предупреждением** — не запущен Ollama или не скачана модель
  (`ollama pull qwen2.5:3b`). На тесты это не влияет — они работают всегда.
