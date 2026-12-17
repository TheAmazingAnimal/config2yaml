#!/bin/sh
# Запуск тестов и примеров. Использование: ./run.sh
set -e
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
    python3 -m venv .venv
    .venv/bin/pip install -q -r requirements.txt
fi

echo "== Тесты =="
.venv/bin/python -m unittest discover -s tests -t .

for file in examples/*.conf; do
    echo "== $file =="
    .venv/bin/python -m src.main < "$file"
done
