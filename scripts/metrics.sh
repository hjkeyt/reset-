#!/usr/bin/env bash
# Метрики качества для таблицы «Было (v1) / Стало (v2)».
# Использование: ./scripts/metrics.sh [путь]   (по умолчанию: src)
set -u
target="${1:-src}"
echo "== Ruff (E,F,I,UP,B,SIM,C90) =="
ruff check "$target" --no-cache --select E,F,I,UP,B,SIM,C90 --line-length 100 \
  --extend-select C901 --config 'lint.mccabe.max-complexity = 10' --statistics --exit-zero | tail -n 20
echo "== Radon: максимальная цикломатическая сложность =="
radon cc "$target" -s -j | python3 -c "
import json, sys
data = json.load(sys.stdin)
print(max((b['complexity'] for blocks in data.values() for b in blocks), default=0))"
echo "== Radon: средняя сложность =="
radon cc "$target" -a -s | tail -n 1
echo "== Модулей (.py) =="
find "$target" -name '*.py' | wc -l
