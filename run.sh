#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
echo "============================================"
echo "  SkillPath - запуск"
echo "============================================"

PY=python3
command -v $PY >/dev/null 2>&1 || PY=python

# Пересоздаём venv, если его нет ИЛИ он собран под другую ОС (нет bin/python)
if [ ! -x "venv/bin/python" ]; then
    echo "[1/4] Создаю виртуальное окружение..."
    rm -rf venv
    $PY -m venv venv
fi

echo "[2/4] Устанавливаю зависимости..."
./venv/bin/python -m pip install --upgrade pip >/dev/null
./venv/bin/python -m pip install -r requirements.txt

echo "[3/4] Готовлю базу данных..."
./venv/bin/python -m app.database.init_db

echo "[4/4] Запускаю сервер: http://localhost:8000  (останов — Ctrl+C)"
./venv/bin/python -m uvicorn main:app --reload --port 8000
