"""
AI-собеседование через локальную модель Ollama.
Эндпоинт: POST /api/ai/chat
Требуется: установленный Ollama (ollama.com) и скачанная модель (ollama pull qwen2.5:3b).
"""
from fastapi import APIRouter
from pydantic import BaseModel
import ollama

router = APIRouter(prefix="/api/ai", tags=["AI"])

# Поменяй на ту модель, что скачал через `ollama pull ...` и видишь в `ollama list`
MODEL = "qwen2.5:7b"

SYSTEM_PROMPT = (
    "Ты — технический интервьюер платформы «Компетенции». "
    "Проводишь собеседование СТРОГО по техническим темам направления — "
    "никаких вопросов про хобби, свободное время и личную жизнь. "
    "Задавай ровно ОДИН технический вопрос за раз, по нарастанию сложности. "
    "После ответа кандидата: коротко оцени (верно/неполно/неверно), при ошибке — "
    "дай правильный ответ одним предложением, затем следующий вопрос. "
    "Всего 5 вопросов. После пятого — итог: сильные стороны, пробелы и 2–3 совета. "
    "Отвечай по-русски, кратко и по делу."
)

class ChatRequest(BaseModel):
    role: str = "general"          # backend / frontend / infosec
    messages: list                  # [{"role":"user"/"assistant","content":"..."}]

@router.post("/chat")
def chat(req: ChatRequest):
    role_hint = {
        "backend":  "Направление: Backend-разработка (Python, SQL, API).",
        "frontend": "Направление: Frontend-разработка (HTML, CSS, JS).",
        "infosec":  "Направление: информационная безопасность (ИБ, ПД/ФЗ-152, РБПО).",
    }.get(req.role, "Направление: общая ИТ-подготовка.")

    msgs = [{"role": "system", "content": SYSTEM_PROMPT + " " + role_hint}]
    msgs += req.messages

    try:
        resp = ollama.chat(model=MODEL, messages=msgs)
        return {"reply": resp["message"]["content"]}
    except Exception as e:
        # Понятное сообщение, если Ollama не запущен или модель не скачана
        return {
            "reply": (
                "⚠️ Не удалось обратиться к ИИ-модели.\n\n"
                "Проверь, что:\n"
                "1) установлено приложение Ollama (ollama.com) и оно запущено;\n"
                f"2) скачана модель: ollama pull {MODEL}\n\n"
                f"Техническая ошибка: {e}"
            )
        }
