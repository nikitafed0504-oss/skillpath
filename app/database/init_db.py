"""
Запускать ОДИН РАЗ перед стартом приложения:
    python -m app.database.init_db

Создаёт таблицы в БД и заполняет роли.
"""
from app.database.database import engine, SessionLocal, Base
from app.models.role import Role
from app.models.user import User  # noqa: импорт нужен чтобы Base знал о таблице


def init():
    print("Создаём таблицы...")
    Base.metadata.create_all(bind=engine)
    print("Таблицы созданы.")

    db = SessionLocal()
    try:
        # Добавляем роли если их нет
        roles = [
            {"name": "user",       "label": "Сотрудник/Студент"},
            {"name": "mentor",     "label": "Наставник/HR"},
            {"name": "supervisor", "label": "Руководитель практики"},
            {"name": "admin",      "label": "Администратор"},
        ]

        for r in roles:
            exists = db.query(Role).filter(Role.name == r["name"]).first()
            if not exists:
                db.add(Role(name=r["name"]))
                print(f"  + Роль: {r['name']} ({r['label']})")
            else:
                print(f"  = Роль уже есть: {r['name']}")

        db.commit()
        print("Роли заполнены.")
    finally:
        db.close()


if __name__ == "__main__":
    init()
