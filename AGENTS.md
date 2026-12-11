# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

## Правила проекта FullArcCAD

- В `main` ведём разработку, README на русском и английском, сценарии и публичные контрольные модели. Для установки через FreeCAD предназначена ветка `addon-manager`. Экспортируйте её из проверенного исходника через `packaging/export_addon.py`. Новые модули сначала добавьте в индекс Git: упаковщик берёт список файлов из индекса. При переименовании ветки обновите оба README, метаданные пакета, инструкцию упаковки и тест установки.
- Для релиза добавьте в CHANGELOG.md раздел версии с датой. Внутри нужны видимые на GitHub заголовки **Установка**, **Журнал изменений**, **Installation**, **Changelog**. Дайте ссылку на ZIP именно этой версии и SHA-256, укажите проверенную версию FreeCAD, шаги установки и выбор верстака после перезапуска. Различайте установку конкретной версии из ZIP и текущей версии из Addon Manager.
- После публикации откройте страницу Releases, сверьте отображаемые заголовки, обе инструкции, ссылки и вложения. Для правки описания уже опубликованного выпуска обновите текст на GitHub и в CHANGELOG.md. Сохраните исходный тег и опубликованные архивы.
- Перед выпуском пройдите GUI-регрессию в отдельном профиле FreeCAD 26.3. После публикации проверьте установку ветки напрямую с GitHub через Addon Manager, повторное открытие старого FCStd и пересчёт новой операции. Команды сборки и запуска приведены в [CONTRIBUTING.md](CONTRIBUTING.md).
- Fusion служит ориентиром для рабочего процесса. Сохраняйте параметрическую историю FreeCAD, редактируемые зависимости, Undo/Redo и локальные FCStd. Названия, подсказки и ошибки новых инструментов проверяйте на русском и английском.
- При сравнении CAD два агента строят модель независимо с пустого документа по одному обмеру. Исходный STEP используют для измерений и наложения. Фиксируйте действия через интерфейс и API отдельно, измеренные отклонения и допуск. Дополнительный сравнительный тест для разбора существенного расхождения согласуйте с пользователем.
- Оригиналы из projects/, их миниатюры и реконструкции хранятся локально. Для отбора сначала используйте встроенные превью и метаданные, затем загружайте геометрию выбранных деталей. Публикуйте обезличенные метрики и разрешённые контрольные модели, например фланец.
