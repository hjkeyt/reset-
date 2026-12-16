#!/usr/bin/env bash
# Установка pre-commit хука: ./scripts/install-hooks.sh
set -eu
root="$(git rev-parse --show-toplevel)"
install -m 755 "$root/scripts/pre-commit" "$root/.git/hooks/pre-commit"
echo "Хук установлен: $root/.git/hooks/pre-commit"
