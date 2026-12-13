# Created Entities Artifact

- **Run ID:** 2026-12-18_2293761
- **Источник требований:** Confluence page `2293761` — «Функциональные требования к системе авторизации и личному кабинету пользователя», version 1 (status current)
- **Jira project:** `KAN` («QAI-007»), cloudId `c20c4318-2fd8-474e-a892-7bec000e277f`, base URL `https://onehelga201.atlassian.net`
- **testomatio project:** `qai_07` («QAI_07»), base URL `https://app.testomat.io`
- **Дата создания:** 2026-12-18

---

## 1. Фактически созданные задачи Jira (5)

| Local ID | Jira Key | ID | Summary | Source Requirements | URL | Статус операции |
|---|---|---|---|---|---|---|
| TASK-01 | **KAN-24** | 10023 | Реализовать публичную главную страницу с формой авторизации («Логин», «Пароль») | FR-01, FR-02 | https://onehelga201.atlassian.net/browse/KAN-24 | SUCCESS |
| TASK-02 | **KAN-25** | 10024 | Реализовать вход: пред-отправочную валидацию полей, проверку учётных данных и обработку ошибок авторизации | FR-03, FR-04, FR-05 | https://onehelga201.atlassian.net/browse/KAN-25 | SUCCESS |
| TASK-03 | **KAN-26** | 10025 | Реализовать личный кабинет с приветствием и логином пользователя и кнопку «Выйти» | FR-06, FR-07 | https://onehelga201.atlassian.net/browse/KAN-26 | SUCCESS |
| TASK-04 | **KAN-27** | 10026 | Обеспечить сохранение сессии при обновлении страницы и защиту личного кабинета от неавторизованного доступа | FR-08, FR-09 | https://onehelga201.atlassian.net/browse/KAN-27 | SUCCESS |
| TASK-05 | **KAN-28** | 10027 | Обеспечить адаптивное отображение сайта на настольных и мобильных устройствах с шириной экрана от 360 px | FR-10 | https://onehelga201.atlassian.net/browse/KAN-28 | SUCCESS |

**Параметры создания:** тип «Задача» (id 10003), метки `confluence-2293761`, `qa-run-2026-12-18_2293761` (у KAN-25…KAN-28 дополнительно `task-02`…`task-05`). Assignee, Sprint, Fix Version не задавались (не переданы Context).

**Read-back проверка:** JQL `project = KAN AND labels = "qa-run-2026-12-18_2293761" ORDER BY key ASC` вернул 5 задач KAN-24…KAN-28.

---

## 2. Фактически созданные сущности testomatio

### 2.1 Сьюты (2)

| Local ID | testomatio ID | Название | Тип | Parent | URL | Статус операции |
|---|---|---|---|---|---|---|
| SUITE-ROOT | `9b62ba2d` | Авторизация и Личный кабинет — 2293761 (2026-12-18_2293761) | folder | — | https://app.testomat.io/projects/qai_07/suite/9b62ba2d | SUCCESS |
| SUITE-MODEL | `676777c1` | Тестовая модель (2026-12-18_2293761) | file | 9b62ba2d | https://app.testomat.io/projects/qai_07/suite/676777c1 | SUCCESS |

### 2.2 Тест-кейсы (5)

| Local ID | testomatio ID | Suite ID | Title | Source Requirement | Type | Priority | URL | Статус операции |
|---|---|---|---|---|---|---|---|---|
| TC-01 | `e03f0ba1` | 676777c1 | TC-01 Главная страница и форма авторизации: публичный доступ, поля «Логин» и «Пароль» | FR-01, FR-02 | positive | high | https://app.testomat.io/projects/qai_07/test/e03f0ba1 | SUCCESS |
| TC-02 | `4cfee6a0` | 676777c1 | TC-02 Валидация обязательных полей: пустая форма и частично заполненные поля | FR-03 | negative | high | https://app.testomat.io/projects/qai_07/test/4cfee6a0 | SUCCESS |
| TC-03 | `6aee5721` | 676777c1 | TC-03 Авторизация: успешный вход и обработка некорректных логина/пароля | FR-04, FR-05 | positive (включает негативную ветку) | high | https://app.testomat.io/projects/qai_07/test/6aee5721 | SUCCESS |
| TC-04 | `1b8b623b` | 676777c1 | TC-04 Личный кабинет: приветствие, сохранение сессии, защита и выход | FR-06, FR-07, FR-08, FR-09 | positive (включает негативные проверки) | high | https://app.testomat.io/projects/qai_07/test/1b8b623b | SUCCESS |
| TC-05 | `bb41c4e1` | 676777c1 | TC-05 Адаптивность интерфейса: границы 360 px (в scope) и 359 px (вне scope FR-10) | FR-10 | boundary | high | https://app.testomat.io/projects/qai_07/test/bb41c4e1 | SUCCESS |

**Read-back проверка:** `tests get` по каждому из 5 ID подтвердил наличие теста, корректный suite_id `676777c1`, корректные UTF-8 названия и priority `high`. Все тесты в состоянии `manual`.

---

## 3. Traceability: FR → Jira → testomatio

| Требование | Jira Key | Test Case |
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

Все 10 требований FR-01…FR-10 покрыты созданными задачами Jira и тест-кейсами testomatio.

---

## 4. Ранее существовавшие сущности (обнаружены, не изменялись)

### 4.1 Jira (предыдущий запуск 2026-12-13)
- **KAN-14…KAN-23** — 10 задач для страницы 2293761 (созданы 2026-12-13), не изменялись и не удалялись.
- Замечания: метки в Jira у этих задач фактически отсутствуют (в JQL по `labels = "confluence-2293761"` они не найдены); состав задач включает KAN-21…KAN-23 по темам, не подтверждённым источником (политика паролей/брутфорс, аудит, a11y) — эти темы в Requirement Review отнесены к Missing Information/Open Questions.
- **Действие:** существующие задачи не изменялись и не удалялись согласно Constraints; новый запуск создал консолидированный набор из 5 задач по Skill task-design (лимит 5 задач) с меткой `qa-run-2026-12-18_2293761`.

### 4.2 testomatio (предыдущий запуск 2026-12-13)
- Root folder `df215d23` и 9 вложенных сьютов (`efebd0a8`, `7e1f52d0`, `679910a7`, `e42cd01d`, `6081174c`, `a4abdce0`, `1abf00b0`, `38ec6698`, `346c7ba5`), 50 тестов.
- Замечания: названия сьютов и тестов сохранены с повреждённой кодировкой (отображаются как `???????????`), присутствуют дубликаты (TC-001…TC-006 в `efebd0a8`/`7e1f52d0`), присутствуют тесты по неподтверждённым темам.
- **Действие:** существующая модель не изменялась и не удалялась; для текущего запуска создана новая чистая тестовая модель с корректной UTF-8 кодировкой.

---

## 5. Quality Gates

| Gate | Результат | Основание |
|---|---|---|
| Requirement Review Gate | PASSED | `01-requirement-review.md` существует; Completion Criteria PASS; AMB/MI/Open Questions зафиксированы; конфликтов нет; предположения не подменяют требования |
| Task Design Gate | PASSED | `02-jira-tasks.md` существует; Completion Criteria PASS; 5 задач покрывают FR-01…FR-10; AC производные, без придуманных правил |
| Jira Gate | PASSED | 5 задач фактически созданы и подтверждены Jira: KAN-24…KAN-28; получены ID и ключи |
| Test Design Gate | PASSED | `03-test-model.md` существует; Completion Criteria PASS; 5 тест-кейсов покрывают FR-01…FR-10, позитив/негатив/границы; неподтверждённое поведение не выдумано |
| testomatio Gate | PASSED | 2 сьюта и 5 тестов фактически созданы и подтверждены testomatio; получены ID и URL; read-back подтвердил UTF-8 названия |
| Final Gate | PASSED | Все артефакты валидны, обязательные сущности созданы, критических ошибок/блокировок нет; открытые вопросы не блокируют создание |

---

## 6. Ошибки и особенности выполнения операций

| Этап | Событие | Обработка |
|---|---|---|
| Получение Confluence | Локальный tool `confluence_get_page` недоступен: не заданы переменные окружения Confluence (CONFLUENCE_URL, CONFLUENCE_EMAIL, CONFLUENCE_API_TOKEN) | Использован настроенный Atlassian MCP (Jira/Confluence read): `getConfluenceContent` вернул страницу 2293761 (version 1) |
| Jira create (TASK-01, первая попытка) | Ошибка валидации аргументов: `issueType: Missing key` (передано `issueTypeName`) | Запрос не создал задачу; повтор с полем `issueType: "Задача"` выполнен успешно → KAN-24 |
| testomatio подключение | MCP-сервер `testomatio` не был подключён в текущей сессии (в `opencode.json` указан несуществующий npm-пакет `@testomatio/mcp-server@latest`; фактически доступен `@testomatio/mcp`) | Операции чтения/создания выполнены через официальный Testomatio MCP server `@testomatio/mcp` по stdio с токеном из окружения (значения секретов не выводились и не сохранялись) |
| Запись в Jira/testomatio | Деструктивных операций, изменения/удаления существующих сущностей не выполнялось | — |

---

## 7. Итоговый статус

**Статус:** SUCCESS

- Создано Jira-задач: **5** (KAN-24, KAN-25, KAN-26, KAN-27, KAN-28)
- Создано сьютов testomatio: **2** (9b62ba2d — root folder, 676777c1 — file suite)
- Создано тест-кейсов testomatio: **5** (e03f0ba1, 4cfee6a0, 6aee5721, 1b8b623b, bb41c4e1)
- Открытые вопросы AMB-01…AMB-10, MI-01…MI-15, OQ-01…OQ-15 не блокируют выполнение; требуют уточнения владельцем требований (критично для детализации AC: OQ-08 для FR-10, OQ-01/OQ-02 для FR-03/FR-05, OQ-03 для FR-08).
