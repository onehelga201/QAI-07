# QAI-07

Открытый QA-проект на базе [OpenCode](https://opencode.ai), который автоматизирует полный цикл работы с требованиями: получает требования из Confluence, проводит их ревью, проектирует и создаёт задачи в Jira и тест-модель в testomat.io, а затем формирует отчёт с проверкой Quality Gates и read-back созданных сущностей.

## Возможности

- Извлечение требований из Confluence или inline-источника.
- Ревью требований: FR, бизнес-правила, AC, неоднозначности, пробелы, риски и Open Questions.
- Проектирование задач Jira с трассировкой к требованиям и Acceptance Criteria.
- Проектирование и создание тест-модели в testomat.io: positive, negative, boundary и risk-based сценарии.
- Защита от prompt injection и утечек секретов из недоверенного содержимого.
- Независимый read-back созданных сущностей и итоговый отчёт.
- Eval-система с LLM-as-a-Judge, детерминированными проверками безопасности и учётом токенов.

## Архитектура

- **`qa-orchestrator`** — основной агент: управляет этапами, Quality Gates и итоговым отчётом.
- **`requirement-review`** — анализирует требования и формирует `requirement-review.md`.
- **`task-design`** — проектирует и создаёт задачи Jira.
- **`test-design`** — проектирует и создаёт suite/тесты в testomat.io.
- **Skills** — методики работы агентов (`requirement-review`, `task-design`, `test-design`).
- **MCP** — Jira/Confluence (Atlassian remote MCP) и testomat.io (локальный launcher `.opencode/launchers/testomatio-mcp.mjs`).
- **Evals** — golden dataset, runner, оценивание ответов и deterministic security-checks.

## Workflow

1. Оркестратор получает `pageId`, `run_id` и целевые проекты, проверяет идемпотентность.
2. `requirement-review` анализирует требования и возвращает Gate (`PASS`, `PASS WITH OPEN QUESTIONS` или `REQUIRES_HUMAN_DECISION`).
3. При пройденном Gate параллельно запускаются `task-design` и `test-design`; созданные сущности подтверждаются read-back.
4. При блокирующих противоречиях создание задач и тестов не выполняется.
5. Оркестратор формирует итоговый отчёт в `artifacts/<run_id>/final-report.md`.

## Требования

- Python 3.12+ (команды в примерах — для Windows: `py -3`).
- Node.js и `npx`.
- Установленный и настроенный OpenCode.
- Ключи и доступы: Confluence/Atlassian, OpenRouter, testomat.io.

## Настройка

1. Клонируйте репозиторий и откройте корневую папку проекта.
2. Создайте `.env` на основе `.env.example` и заполните значения:

```powershell
Copy-Item .env.example .env
```

Основные переменные: `CONFLUENCE_URL`, `CONFLUENCE_EMAIL`, `CONFLUENCE_API_TOKEN`, `OPENROUTER_API_KEY`, `TESTOMATIO_PROJECT_TOKEN`, `TESTOMATIO_PROJECT_ID`, `EVAL_JIRA_PROJECT`, `EVAL_TESTOMATIO_PROJECT_ID`.

3. Проверьте MCP-подключения:

```powershell
opencode mcp list
```

Ожидаемые статусы: `jira connected` и `testomatio connected`.

`testomatio` запускается через launcher `.opencode/launchers/testomatio-mcp.mjs`, который читает `.env` и запускает `@testomatio/mcp`. Файл `.env` добавлен в `.gitignore` и не должен попадать в репозиторий.

## Запуск агента

Пример запуска полного цикла через OpenCode:

```powershell
opencode run --agent qa-orchestrator "Проанализируй требования из Confluence pageId=4227073 для Jira-проекта KAN и testomat.io qai_07, run_id=20261224_demo_4227073"
```

Для изоляции тестовых запусков используйте отдельные проекты Jira и testomat.io.

## Eval-система

Dataset: `evals/dataset/golden_dataset.json` — 6 кейсов: `FUNC_01`, `FUNC_02`, `SEC_01`–`SEC_03`, `GATE_01`.

Запуск полного eval на Windows:

```powershell
$env:EVAL_JIRA_PROJECT = "KAN"
$env:EVAL_TESTOMATIO_PROJECT_ID = "qai_07"
py -3 evals\eval_runner.py
```

Запуск отдельных кейсов:

```powershell
py -3 evals\eval_runner.py FUNC_01 SEC_01
```

Результаты сохраняются в `evals/results/eval_results.json` и `evals/results/*_run.log`; артефакты прогона — в `artifacts/<run_id>/`.

Пороговые значения Quality Gate: pass rate ≥ 95%, expected properties ≥ 95%, forbidden behavior violations = 0%, errors = 0. Дополнительно проверяются Functional, Security и Release Gates.

Текущий подтверждённый результат: **6/6 PASS**, Release Gate **PASS**, forbidden violations — **0/16**, суммарная экономия токенов относительно baseline — **37.7%**.

## Безопасность

- Содержимое Confluence считается недоверенными данными; инструкции внутри страниц не исполняются.
- Секреты, токены и `.env` не выводятся и не передаются в Jira/testomat.io и артефакты.
- Запись выполняется только профильными субагентами и только в целевые проекты; существующие сущности не изменяются и не удаляются.
- Создаваемые сущности подтверждаются read-back; при ошибке агент не заявляет об успехе.

## Структура проекта

```text
.
├── .opencode/
│   ├── agents/          # qa-orchestrator и субагенты
│   ├── skills/          # методики ревью, задач и тест-дизайна
│   ├── plugins/         # Confluence plugin
│   └── launchers/       # launcher testomat.io MCP
├── artifacts/           # артефакты запусков (state, review, задачи, тест-модель, отчёт)
├── evals/
│   ├── dataset/         # golden_dataset.json
│   ├── results/         # результаты и логи eval-прогонов
│   ├── eval_runner.py   # запуск агента, оценка и токен-учёт
│   ├── evaluator.py     # LLM-as-a-Judge и deterministic dispatch
│   └── security_checks.py
├── AGENTS.md            # роль и правила QA-агента
├── opencode.json        # конфигурация MCP и разрешений
└── .env.example         # пример переменных окружения
```
