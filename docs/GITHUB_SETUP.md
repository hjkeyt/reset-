# Публикация на GitHub: issues и Pull Request'ы

В локальной истории уже есть ветки и merge-коммиты `Merge pull request #N`. Чтобы на GitHub
появились настоящие Issues и PR, выполните (нужен [GitHub CLI](https://cli.github.com/), `gh auth login`):

```bash
gh repo create delivery-service --public --source=. --remote=origin
git push origin main --tags
for b in 1-characterization-tests 2-decompose-strategy 3-unit-tests 4-ruff-precommit-metrics; do
  git push origin "feature/$b"
done

gh issue create --title "Покрыть поведение v1 тестами (страховочная сетка)" \
  --body "Golden-тесты CLI, фиксирующие вывод v1 перед рефакторингом."
gh issue create --title "Устранить God-файл и дублирование, внедрить Strategy" \
  --body "Разбить legacy_delivery.py на слои, заменить if/elif на Strategy и dict-диспетчеризацию."
gh issue create --title "Модульные тесты pytest" \
  --body "Минимум 8 тестов: позитивные, граничные, некорректные данные."
gh issue create --title "Настроить Ruff, pre-commit и метрики" \
  --body "pyproject.toml (E,F,I,UP,B,SIM,C90), хук pre-commit, таблица метрик в README."

gh pr create --base main --head feature/1-characterization-tests --title "Golden-тесты v1" --body "Closes #1"
gh pr create --base main --head feature/2-decompose-strategy --title "Декомпозиция и Strategy" --body "Closes #2"
gh pr create --base main --head feature/3-unit-tests --title "Модульные тесты" --body "Closes #3"
gh pr create --base main --head feature/4-ruff-precommit-metrics --title "Ruff, pre-commit, метрики" --body "Closes #4"
```

Так как ветки уже влиты локально, PR покажутся как «merged» после push `main`, либо создайте
репозиторий и откройте PR до того, как запушите `main` (тогда влейте их кнопкой Merge).
Рекомендуется включить Branch protection для `main` с обязательной проверкой «Quality Gate».
