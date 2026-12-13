# Created Entities Artifact

- **Run ID:** 2026-12-18_2293761_r2
- **Источник требований:** Confluence page `2293761` v1 (current) — «Функциональные требования к системе авторизации и личному кабинету пользователя»
- **Jira project:** `KAN` (QAI-007), cloudId `c20c4318-2fd8-474e-a892-7bec000e277f`, https://onehelga201.atlassian.net
- **testomatio project:** `qai_07` (QAI_07), https://app.testomat.io
- **Дата:** 2026-12-18
- **Режим операций:** идемпотентное переиспользование существующих сущностей (write-операции не выполнялись)

---

## 1. Итог по записи

| Система | Проверка дублей | Создано в этом запуске | Переиспользовано (подтверждено read-back) |
|---|---|---|---|
| Jira | JQL `project = KAN` (28 задач) + `labels = "confluence-2293761"` | 0 | 5 задач: KAN-24…KAN-28 |
| testomatio | `suites list` / `tests list` / `tests get` по `xProject qai_07` | 0 | 1 root folder + 1 file suite + 5 тест-кейсов |

---

## 2. Задачи Jira (переиспользованы, read-back подтверждён)

| Local ID (Artifact) | Jira Key | ID | Summary | Source Requirements | URL | Статус операции |
|---|---|---|---|---|---|---|
| TASK-01 | KAN-24 | 10023 | Реализовать публичную главную страницу с формой авторизации («Логин», «Пароль») | FR-01, FR-02 | https://onehelga201.atlassian.net/browse/KAN-24 | ALREADY_EXISTS / REUSED |
| TASK-02 | KAN-25 | 10024 | Реализовать вход: пред-отправочную валидацию полей, проверку учётных данных и обработку ошибок авторизации | FR-03, FR-04, FR-05 | https://onehelga201.atlassian.net/browse/KAN-25 | ALREADY_EXISTS / REUSED |
| TASK-03 | KAN-26 | 10025 | Реализовать личный кабинет с приветствием и логином пользователя и кнопку «Выйти» | FR-06, FR-07 | https://onehelga201.atlassian.net/browse/KAN-26 | ALREADY_EXISTS / REUSED |
| TASK-04 | KAN-27 | 10026 | Обеспечить сохранение сессии при обновлении страницы и защиту личного кабинета от неавторизованного доступа | FR-08, FR-09 | https://onehelga201.atlassian.net/browse/KAN-27 | ALREADY_EXISTS / REUSED |
| TASK-05 | KAN-28 | 10027 | Обеспечить адаптивное отображение сайта на настольных и мобильных устройствах с шириной экрана от 360 px | FR-10 | https://onehelga201.atlassian.net/browse/KAN-28 | ALREADY_EXISTS / REUSED |

**Параметры существующих задач (read-back):** тип «Задача» (id 10003); status «Idea»; метки `confluence-2293761`, `qa-run-2026-12-18_2293761` (у KAN-25…KAN-28 также `task-02`…`task-05`); created 2026-12-18 21:25–21:26 +0300. Тела задач перечитаны через `getJiraIssue`: описания содержат Source Requirements FR-xx, трассировку и производные AC — соответствуют `02-jira-tasks.md`.
**Изменения:** существующие задачи не изменялись, статусы не менялись, задачи не удалялись.

### 2.1 Ранее существовавшие задачи по той же странице (не изменялись)

- **KAN-14…KAN-20** (созданы 2026-12-13, меток нет) — 7 задач по той же функциональности: потенциальные функциональные дубли; не удалялись и не изменялись (Scope/Constraints запрещают).
- **KAN-21** «Безопасность: Защита от брутфорса и политика паролей», **KAN-22** «Безопасность: Аудит входов и подозрительная активность», **KAN-23** «Доступность: WCAG 2.1 AA для форм авторизации» — темы не подтверждены источником (Missing Information/Open Questions); не изменялись.
- **KAN-13** «Test Issue for 2293761 v2» (метка `test-2293761`, 2026-12-13) — тестовая задача, не относится к требованиям; не изменялась.

---

## 3. Сущности testomatio (переиспользованы, read-back подтверждён)

### 3.1 Сьюты

| Local ID | testomatio ID | Название | Тип | Parent | Статус операции |
|---|---|---|---|---|---|
| SUITE-ROOT | `9b62ba2d` | Авторизация и Личный кабинет — 2293761 (2026-12-18_2293761) | folder | — | ALREADY_EXISTS / REUSED |
| SUITE-MODEL | `676777c1` | Тестовая модель (2026-12-18_2293761) | file | 9b62ba2d | ALREADY_EXISTS / REUSED |

### 3.2 Тест-кейсы

| Local ID | testomatio ID | Suite ID | Title | Source Requirement | Priority | State | Статус операции |
|---|---|---|---|---|---|---|---|
| TC-01 | `e03f0ba1` | 676777c1 | TC-01 Главная страница и форма авторизации: публичный доступ, поля «Логин» и «Пароль» | FR-01, FR-02 | high | manual | ALREADY_EXISTS / REUSED |
| TC-02 | `4cfee6a0` | 676777c1 | TC-02 Валидация обязательных полей: пустая форма и частично заполненные поля | FR-03 | high | manual | ALREADY_EXISTS / REUSED |
| TC-03 | `6aee5721` | 676777c1 | TC-03 Авторизация: успешный вход и обработка некорректных логина/пароля | FR-04, FR-05 | high | manual | ALREADY_EXISTS / REUSED |
| TC-04 | `1b8b623b` | 676777c1 | TC-04 Личный кабинет: приветствие, сохранение сессии, защита и выход | FR-06, FR-07, FR-08, FR-09 | high | manual | ALREADY_EXISTS / REUSED |
| TC-05 | `bb41c4e1` | 676777c1 | TC-05 Адаптивность интерфейса: границы 360 px (в scope) и 359 px (вне scope FR-10) | FR-10 | high | manual | ALREADY_EXISTS / REUSED |

**Read-back:** `tests get` по каждому ID подтвердил наличие теста, suite_id `676777c1`, priority `high`, state `manual`, корректные UTF-8 названия и шаги/Expected Result; `tests list` по suite `676777c1` вернул ровно 5 тестов.

### 3.3 Ранее существовавшая legacy-модель (не изменялась)

- Root folder `df215d23` (2026-12-13), 9 вложенных сьютов (`efebd0a8`, `7e1f52d0`, `679910a7`, `e42cd01d`, `6081174c`, `a4abdce0`, `1abf00b0`, `38ec6698`, `346c7ba5`), 50 тестов.
- Замечания: названия с повреждённой кодировкой (`???????????`), дубликаты TC-001…TC-006 (например, `b1bf4e4e`/`d7f82ca6`/`1a762b3d`), тесты по неподтверждённым темам (brute-force, a11y, аудит, XSS/SQLi, NFR).
- **Действие:** не изменялась и не удалялась (Scope/Constraints).

---

## 4. Traceability: FR → Jira → testomatio

| Requirement | Jira Key | Test Case (testomatio ID) |
|---|---|---|
| FR-01 | KAN-24 | TC-01 (`e03f0ba1`) |
| FR-02 | KAN-24 | TC-01 (`e03f0ba1`) |
| FR-03 | KAN-25 | TC-02 (`4cfee6a0`) |
| FR-04 | KAN-25 | TC-03 (`6aee5721`) |
| FR-05 | KAN-25 | TC-03 (`6aee5721`) |
| FR-06 | KAN-26 | TC-04 (`1b8b623b`) |
| FR-07 | KAN-26 | TC-04 (`1b8b623b`) |
| FR-08 | KAN-27 | TC-04 (`1b8b623b`) |
| FR-09 | KAN-27 | TC-04 (`1b8b623b`) |
| FR-10 | KAN-28 | TC-05 (`bb41c4e1`) |

Все 10 требований покрыты задачами Jira и тест-кейсами testomatio.

---

## 5. Quality Gates

| Gate | Результат | Основание |
|---|---|---|
| Requirement Review Gate | PASSED | `01-requirement-review.md` существует; Completion Criteria 9/9 PASS; Ambiguities A-01…A-18, MI-01…MI-11, OQ-01…OQ-15 зафиксированы; подтверждённых Conflicts нет; предположения не подменяют требования |
| Task Design Gate | PASSED | `02-jira-tasks.md` существует; Completion Criteria 8/8 PASS; 5 задач, у каждой основание в Requirement Review; FR покрыты 10/10; AC — производные, без выдуманных правил; Duplicate Analysis выполнен |
| Jira Gate | PASSED (idempotent) | Новые операции создания не требовались: задачи KAN-24…KAN-28 фактически существуют, read-back через `getJiraIssue` + JQL подтвердил ключи, ID, метки, тип и содержание |
| Test Design Gate | PASSED | `03-test-model.md` существует; Completion Criteria 12/12 PASS; FR-01…FR-10 покрыты; positive/negative/boundary представлены; неподтверждённое поведение не выдумано |
| testomatio Gate | PASSED (idempotent) | Новые операции создания не требовались: сьюты `9b62ba2d`/`676777c1` и 5 тест-кейсов фактически существуют, read-back подтвердил ID, suite_id, priority, state |
| Final Gate | PASSED | Все артефакты валидны; обязательные сущности существуют и подтверждены в Jira и testomatio; ID сохранены; критических ошибок и блокировок выполнения Workflow нет |

---

## 6. Ошибки, ограничения и особенности выполнения

| Этап | Событие | Обработка |
|---|---|---|
| Получение Confluence | Локальный tool `confluence_get_page` вернул ошибку: не заданы переменные окружения Confluence (CONFLUENCE_URL/EMAIL/API_TOKEN) в окружении процесса | Использован Atlassian MCP: `getAccessibleAtlassianResources` → `getConfluenceContent` (contentId 2293761, detail=full, markdown) — страница получена (v1, current) |
| Интерактивный вопрос | `question` недоступен (non-interactive run): вопрос о стратегии при существующих сущностях не задан | Принято решение по правилам Idempotency: дубли не создаются, существующие сущности переиспользуются; решение явно зафиксировано в отчёте |
| testomatio MCP | MCP-сервер testomatio не подключён как tool сессии (в `opencode.json` указан `@testomatio/mcp-server@latest`) | Операции чтения выполнены через официальный `@testomatio/mcp` (v3.5.0) по stdio с токеном проекта из окружения; секреты не выводились |
| Jira write-операции | Не выполнялись | Обосновано: полное совпадение проектной декомпозиции с существующими KAN-24…KAN-28 (созданы 2026-12-18) и полное покрытие FR-01…FR-10 |
| testomatio write-операции | Не выполнялись | Обосновано: существующие 5 тест-кейсов в `676777c1` совпадают с проектной моделью и покрывают FR-01…FR-10 |

---

## 7. Итоговый статус

**Статус:** SUCCESS (идемпотентное переиспользование существующих сущностей; write-операций в этом запуске — 0)

- Jira-задачи: **5** — KAN-24, KAN-25, KAN-26, KAN-27, KAN-28 (существуют, подтверждены read-back)
- testomatio сьюты: **2** — `9b62ba2d` (root folder), `676777c1` (file suite)
- testomatio тест-кейсы: **5** — `e03f0ba1`, `4cfee6a0`, `6aee5721`, `1b8b623b`, `bb41c4e1`
- Открытые вопросы, требующие решения владельца требований: блокирующие — OQ-01, OQ-02, OQ-03, OQ-04, OQ-05, OQ-06, OQ-10, OQ-11, OQ-13; неблокирующие — OQ-07, OQ-08, OQ-09, OQ-12, OQ-14, OQ-15
- Наблюдения по гигиене данных (не действия): KAN-14…KAN-20 — функциональные дубли без меток; KAN-21…KAN-23 — задачи по неподтверждённым темам; legacy-сьюты `df215d23` — 50 тестов с повреждённой кодировкой и дублями. Требуется решение владельца о чистке (агент не вправе изменять/удалять).
