"""
Генерация тестов через ИИ (Ollama) + проверка на сервере.
Маршруты:
  POST /api/tests/start           -> создаёт тест, отдаёт список тем
  POST /api/tests/generate_theme  -> генерирует 5 вопросов по одной теме
  POST /api/tests/grade           -> проверяет ответы (правильные хранятся на сервере)

Вопросы бывают с одним и с несколькими правильными ответами.
Тип вопроса пользователю НЕ сообщается (на фронте все варианты — галочки).
Если ИИ недоступен или вернул мусор — берётся резервный банк вопросов.
"""
import os
from fastapi import APIRouter
from pydantic import BaseModel
import json, uuid, random
from dotenv import load_dotenv

load_dotenv()

# Мягкий импорт: без ollama сервер работает, тесты берутся из резервного банка.
try:
    import ollama
except ImportError:
    ollama = None

router = APIRouter(prefix="/api/tests", tags=["Tests"])

# Модель из .env (OLLAMA_MODEL). По умолчанию — лёгкая qwen2.5:3b.
MODEL = os.getenv("OLLAMA_TESTS_MODEL", "qwen2.5:3b")

THEMES = [
    {"id": "sql",     "label": "Основы SQL"},
    {"id": "python",  "label": "Основы Python"},
    {"id": "html",    "label": "Основы HTML"},
    {"id": "css",     "label": "Основы CSS"},
    {"id": "web",     "label": "Сети и HTTP"},
    {"id": "infosec", "label": "Информационная безопасность и ПД"},
]

# ===== Резервный банк (на случай, если ИИ не справится). correct — список индексов =====
FALLBACK = {
    "sql": [
        {"q": "Какая команда выбирает данные из таблицы?", "options": ["SELECT", "INSERT", "UPDATE", "DELETE"], "correct": [0]},
        {"q": "Какие команды ИЗМЕНЯЮТ данные в таблице?", "options": ["INSERT", "SELECT", "UPDATE", "DELETE"], "correct": [0, 2, 3]},
        {"q": "Какое слово задаёт условие выборки?", "options": ["WHERE", "FROM", "ORDER", "GROUP"], "correct": [0]},
        {"q": "Что обеспечивает PRIMARY KEY?", "options": ["Уникальность строки", "Сортировку", "Шифрование", "Резервную копию"], "correct": [0]},
        {"q": "Какие операторы можно использовать в условии WHERE?", "options": ["=", "AND", "OR", "SELECT"], "correct": [0, 1, 2]},
    ],
    "python": [
        {"q": "Как вывести текст на экран?", "options": ["print()", "echo()", "cout", "printf()"], "correct": [0]},
        {"q": "Какие из перечисленного — типы данных Python?", "options": ["int", "str", "list", "tag"], "correct": [0, 1, 2]},
        {"q": "С какого символа начинается комментарий?", "options": ["#", "//", "--", ";"], "correct": [0]},
        {"q": "Что вернёт len([1, 2, 3])?", "options": ["3", "2", "4", "0"], "correct": [0]},
        {"q": "Какие из этих конструкций — циклы?", "options": ["for", "while", "loop", "switch"], "correct": [0, 1]},
    ],
    "html": [
        {"q": "Какой тег задаёт заголовок первого уровня?", "options": ["<h1>", "<head>", "<title>", "<p>"], "correct": [0]},
        {"q": "Какие из перечисленного — реальные теги HTML?", "options": ["<a>", "<img>", "<div>", "<func>"], "correct": [0, 1, 2]},
        {"q": "Какой атрибут хранит адрес ссылки?", "options": ["href", "src", "link", "url"], "correct": [0]},
        {"q": "Как расшифровывается HTML?", "options": ["HyperText Markup Language", "High Text Machine Language", "Home Tool Markup Language", "Hyper Transfer Markup Language"], "correct": [0]},
        {"q": "Какие теги относятся к спискам?", "options": ["<ul>", "<ol>", "<li>", "<table>"], "correct": [0, 1, 2]},
    ],
    "css": [
        {"q": "Какое свойство задаёт цвет текста?", "options": ["color", "background", "font", "text-align"], "correct": [0]},
        {"q": "Какие свойства управляют отступами?", "options": ["margin", "padding", "border", "color"], "correct": [0, 1]},
        {"q": "Как выбрать элемент по id в CSS?", "options": ["#id", ".id", "id", "*id"], "correct": [0]},
        {"q": "Какое свойство задаёт размер шрифта?", "options": ["font-size", "text-size", "size", "font"], "correct": [0]},
        {"q": "Какие значения может принимать свойство display?", "options": ["block", "flex", "inline", "center"], "correct": [0, 1, 2]},
    ],
    "web": [
        {"q": "Какой метод HTTP обычно используют для получения данных?", "options": ["GET", "POST", "PUT", "DELETE"], "correct": [0]},
        {"q": "Какие из перечисленного — методы HTTP?", "options": ["GET", "POST", "DELETE", "SELECT"], "correct": [0, 1, 2]},
        {"q": "Что означает код ответа 404?", "options": ["Не найдено", "Успех", "Ошибка сервера", "Перенаправление"], "correct": [0]},
        {"q": "Какой порт по умолчанию у HTTPS?", "options": ["443", "80", "8000", "21"], "correct": [0]},
        {"q": "Какие из перечисленного — сетевые протоколы?", "options": ["HTTP", "HTTPS", "FTP", "JSON"], "correct": [0, 1, 2]},
    ],
    "infosec": [
        {"q": "Какой закон РФ регулирует обработку персональных данных?", "options": ["ФЗ-152", "ФЗ-44", "ГК РФ", "ФЗ-149"], "correct": [0]},
        {"q": "Что входит в триаду информационной безопасности (CIA)?", "options": ["Конфиденциальность", "Целостность", "Доступность", "Скорость"], "correct": [0, 1, 2]},
        {"q": "Что такое аутентификация?", "options": ["Проверка подлинности пользователя", "Шифрование диска", "Резервное копирование", "Обновление ПО"], "correct": [0]},
        {"q": "Что означает РБПО (ГОСТ Р 56939)?", "options": ["Разработка безопасного ПО", "Резервное архивирование", "Регламент бизнес-процессов", "Распределение баз"], "correct": [0]},
        {"q": "Какие меры помогают защитить персональные данные?", "options": ["Шифрование", "Разграничение доступа", "Публикация в открытом доступе", "Контроль доступа"], "correct": [0, 1, 3]},
    ],
}

# Хранилище правильных ответов: test_id -> {qid: set(индексов)}
_STORE = {}


def gen_theme_ai(label, n=5):
    """Просим модель сгенерировать n вопросов по теме. Возвращаем список или None."""
    if ollama is None:
        return None
    prompt = (
        f"Сгенерируй {n} тестовых вопросов по теме \"{label}\" для начинающих.\n"
        "Требования к каждому вопросу:\n"
        "- поле \"q\": текст вопроса (на русском);\n"
        "- поле \"options\": ровно 4 варианта ответа (строки);\n"
        "- поле \"correct\": массив индексов правильных вариантов (числа от 0 до 3).\n"
        "Сделай ЧАСТЬ вопросов с одним правильным ответом (длина correct = 1), "
        "а часть — с несколькими (длина correct = 2 или 3).\n"
        "Вопросы простые и фактически корректные.\n"
        "Верни СТРОГО JSON вида: "
        "{\"questions\":[{\"q\":\"...\",\"options\":[\"...\",\"...\",\"...\",\"...\"],\"correct\":[0]}]}\n"
        "Только JSON, без пояснений."
    )
    try:
        resp = ollama.chat(model=MODEL, format="json",
                           messages=[{"role": "user", "content": prompt}])
        data = json.loads(resp["message"]["content"])
        raw = data.get("questions", [])
        out = []
        for q in raw:
            text = q.get("q"); opts = q.get("options"); corr = q.get("correct")
            if not isinstance(text, str) or not isinstance(opts, list) or len(opts) < 2:
                continue
            if not isinstance(corr, list) or not corr:
                continue
            corr = [c for c in corr if isinstance(c, int) and 0 <= c < len(opts)]
            if not corr:
                continue
            out.append({"q": text, "options": [str(o) for o in opts], "correct": sorted(set(corr))})
        return out[:n] if len(out) >= n else None
    except Exception:
        return None


def _pack(items, theme_label, test_id):
    """Перемешивает варианты, сохраняет правильный набор на сервере, отдаёт вопросы без ответов."""
    key = _STORE.setdefault(test_id, {})
    out = []
    for it in items:
        qid = uuid.uuid4().hex[:6]
        opts = list(it["options"])
        correct = set(it["correct"])
        idx = list(range(len(opts)))
        random.shuffle(idx)
        new_opts = [opts[i] for i in idx]
        new_correct = {idx.index(c) for c in correct}
        key[qid] = new_correct
        out.append({"id": qid, "theme": theme_label, "q": it["q"], "options": new_opts})
    return out


class StartResp(BaseModel):
    pass

@router.post("/start")
def start():
    test_id = uuid.uuid4().hex[:8]
    _STORE[test_id] = {}
    return {"test_id": test_id, "themes": THEMES}


class ThemeReq(BaseModel):
    test_id: str
    theme_id: str
    ai: bool = True
    per_theme: int = 5

@router.post("/generate_theme")
def generate_theme(req: ThemeReq):
    th = next((t for t in THEMES if t["id"] == req.theme_id), None)
    if not th:
        return {"questions": []}
    items = gen_theme_ai(th["label"], req.per_theme) if req.ai else None
    if not items:
        pool = FALLBACK.get(req.theme_id, [])
        items = random.sample(pool, min(req.per_theme, len(pool))) if pool else []
    return {"questions": _pack(items, th["label"], req.test_id)}


class GradeReq(BaseModel):
    test_id: str
    answers: dict   # qid -> [индексы]

@router.post("/grade")
def grade(req: GradeReq):
    key = _STORE.get(req.test_id)
    if key is None:
        return {"error": "Тест не найден. Сгенерируйте заново."}
    results = []
    correct_count = 0
    for qid, correct_set in key.items():
        sel = set(req.answers.get(qid, []))
        ok = (sel == correct_set)
        if ok:
            correct_count += 1
        results.append({"id": qid, "correct": sorted(correct_set), "selected": sorted(sel), "ok": ok})
    total = len(key)
    return {"total": total, "correct": correct_count, "results": results}
