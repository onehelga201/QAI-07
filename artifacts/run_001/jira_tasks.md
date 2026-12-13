# Jira Tasks Artifact

**Source:** Requirement Review Artifact (artifacts/run_001/requirement_review.md)
**Design Date:** 2026-12-18
**Designer:** task-design agent
**Status:** READY FOR JIRA CREATION

---

## Decomposition Rationale

Requirements grouped by functional area and implementation independence. Five tasks cover all FR-01–FR-10. Cross-cutting FR-10 (responsiveness) included in each UI task. Critical ambiguities (AMB-01–08) and missing information (MI-01–07) flagged as blockers where they prevent reliable implementation.

---

## Tasks

### TASK-01: Public Main Page & Login Form UI

| Field | Value |
|---|---|
| **Local ID** | TASK-01 |
| **Summary** | Реализовать публичную главную страницу с формой авторизации (FR-01, FR-02, FR-03, FR-10) |
| **Description** | Создать публично доступную главную страницу по URL (FR-01). На странице разместить форму авторизации с полями «Логин» и «Пароль» и кнопкой отправки (FR-02). Реализовать клиентскую валидацию обязательных полей: при пустых полях блокировать сабмит и показывать inline-ошибку (FR-03). Обеспечить адаптивное отображение без горизонтального скролла на viewport ≥ 360 px (FR-10). |
| **Source Requirements** | FR-01, FR-02, FR-03, FR-10 |
| **Acceptance Criteria** | 1. Главная страница возвращает HTTP 200 по публичному URL без авторизации (AC FR-01)<br>2. Форма содержит два input (login, password) и кнопку отправки (AC FR-02)<br>3. Пустые поля → inline error, форма не сабмитится (AC FR-03)<br>4. Страницы рендерятся без горизонтального скролла на ширине 360 px (AC FR-10) |
| **Dependencies** | None (foundational UI task) |
| **Priority** | High — блокирует все последующие задачи авторизации |
| **Open Questions / Blockers** | - AMB-01: формат/ограничения поля «Логин» не указаны<br>- AMB-02: требования к сложности пароля отсутствуют<br>- AMB-03: тип сообщения об ошибке (inline / toast / модалка) не детализирован<br>- AMB-07: конкретный публичный URL не задан<br>- AMB-08: поддерживаемые браузеры/версии не перечислены<br>- MI-04: требования к доступности (a11y) не определены<br>- MI-05: локализация / языки интерфейса не заданы |

---

### TASK-02: Authentication Logic & Error Handling

| Field | Value |
|---|---|
| **Local ID** | TASK-02 |
| **Summary** | Реализовать логику авторизации: проверка учётных данных, успешный вход, обработка ошибок (FR-04, FR-05) |
| **Description** | Реализовать отправку учётных данных на бэкенд и обработку ответа. При верных credentials — редирект в личный кабинет с отображением приветствия и логина (FR-04, FR-06). При неверных credentials — показать сообщение об ошибке и остаться на странице авторизации (FR-05). Интеграция с API авторизации (endpoint, формат запроса/ответа, HTTP-коды). |
| **Source Requirements** | FR-04, FR-05 |
| **Acceptance Criteria** | 1. Верные credentials → редирект в ЛК, отображается приветствие + логин (AC FR-04)<br>2. Неверные credentials → error message, остаться на странице логина (AC FR-05) |
| **Dependencies** | TASK-01 (форма должна существовать), **BLOCKED** by MI-01 (API spec missing) |
| **Priority** | High —核心 бизнес-логика авторизации |
| **Open Questions / Blockers** | - **MI-01 (BLOCKER):** Спецификация API авторизации (endpoint, request/response format, HTTP codes) отсутствует — блокирует реализацию и тестирование<br>- AMB-01: формат логина (email / username / телефон) не определён<br>- AMB-02: требования к сложности пароля не заданы<br>- AMB-03: вид error message (inline / toast / модалка) не зафиксирован<br>- MI-02: схема хранения учётных данных (хеширование, соль, алгоритм) не указана<br>- MI-03: политика защиты от брутфорса (rate limiting, lockout, CAPTCHA) отсутствует<br>- MI-06: требования к логированию/аудиту событий авторизации не определены<br>- OQ-01, OQ-02, OQ-03, OQ-05 требуют решений PO / Security / Tech Lead |

---

### TASK-03: Personal Cabinet UI

| Field | Value |
|---|---|
| **Local ID** | TASK-03 |
| **Summary** | Реализовать UI личного кабинета: приветствие, логин пользователя, кнопка «Выйти» (FR-06, FR-07, FR-10) |
| **Description** | Создать страницу личного кабинета, доступную после успешной авторизации. Отображать текст приветствия и логин текущего пользователя (FR-06). Разместить кнопку «Выйти» (FR-07). Обеспечить адаптивность на viewport ≥ 360 px (FR-10). |
| **Source Requirements** | FR-06, FR-07, FR-10 |
| **Acceptance Criteria** | 1. ЛК содержит текст приветствия и логин текущего пользователя (AC FR-06)<br>2. Кнопка «Выйти» присутствует и кликабельна (AC FR-07)<br>3. Страницы рендерятся без горизонтального скролла на ширине 360 px (AC FR-10) |
| **Dependencies** | TASK-01 (базовые UI-компоненты), TASK-02 (успешная авторизация для доступа к ЛК) |
| **Priority** | High — основной интерфейс авторизованного пользователя |
| **Open Questions / Blockers** | - AMB-04: точный текст приветствия не зафиксирован («Привет, {login}»? «Добро пожаловать, {login}»?)<br>- AMB-08, MI-04, MI-05: те же, что для TASK-01 (браузеры, a11y, локализация) |

---

### TASK-04: Session Management & Logout

| Field | Value |
|---|---|
| **Local ID** | TASK-04 |
| **Summary** | Реализовать управление сессией: выход из системы, сохранение сессии при перезагрузке (FR-07, FR-08) |
| **Description** | Реализовать логику кнопки «Выйти»: уничтожение текущей сессии и редирект на форму авторизации (FR-07). Обеспечить сохранение авторизации при обновлении страницы (F5) до окончания сессии (FR-08). Выбор механизма хранения сессии (cookie / localStorage / JWT / server-side) и реализация TTL / sliding expiration. |
| **Source Requirements** | FR-07, FR-08 |
| **Acceptance Criteria** | 1. Клик «Выйти» → сессия очищена, редирект на главную/форму логина (AC FR-07)<br>2. F5 в ЛК → остаться в ЛК (если сессия валидна) (AC FR-08) |
| **Dependencies** | TASK-02 (авторизация создаёт сессию), TASK-03 (кнопка «Выйти» в UI)<br>**BLOCKED** by AMB-05, AMB-06, MI-07 |
| **Priority** | High — безопасность и UX сессии |
| **Open Questions / Blockers** | - **AMB-05 (BLOCKER):** Механизм хранения сессии не указан (cookie, localStorage, JWT, server-side session)<br>- **AMB-06 (BLOCKER):** Время жизни сессии (TTL) и политика продления не определены<br>- **MI-07 (BLOCKER):** Обработка истёкшей сессии при активном действии пользователя (ajax-запросы) не описана<br>- MI-02: схема хранения учётных данных влияет на безопасность сессии<br>- OQ-03, OQ-04 требуют решений Tech Lead / Architect / PO |

---

### TASK-05: Route Protection / Auth Guards

| Field | Value |
|---|---|
| **Local ID** | TASK-05 |
| **Summary** | Реализовать защиту маршрутов: запрет доступа к ЛК неавторизованным, редирект на авторизацию (FR-09) |
| **Description** | Реализовать guard на клиенте (и/или сервере) для защищённых маршрутов (личный кабинет). При прямом обращении к URL ЛК без валидной сессии — редирект на страницу авторизации (FR-09). Валидация сессии должна соответствовать выбранному механизму (AMB-05). |
| **Source Requirements** | FR-09 |
| **Acceptance Criteria** | 1. Прямой URL ЛК без сессии → редирект на авторизацию (AC FR-09) |
| **Dependencies** | TASK-02 (сессия создаётся при авторизации), TASK-04 (механизм валидации сессии)<br>**BLOCKED** by AMB-05 |
| **Priority** | High — критично для безопасности |
| **Open Questions / Blockers** | - **AMB-05 (BLOCKER):** Механизм хранения/валидации сессии не определён — невозможно надёжно реализовать guard<br>- MI-07: поведение при истёкшей сессии во время активных действий не определено<br>- OQ-03, OQ-04 требуют решений |

---

## Traceability Matrix

| Requirement | Covered By Task(s) |
|---|---|
| FR-01 | TASK-01 |
| FR-02 | TASK-01 |
| FR-03 | TASK-01 |
| FR-04 | TASK-02 |
| FR-05 | TASK-02 |
| FR-06 | TASK-03 |
| FR-07 | TASK-03 (UI), TASK-04 (logic) |
| FR-08 | TASK-04 |
| FR-09 | TASK-05 |
| FR-10 | TASK-01, TASK-03 (cross-cutting) |

All 10 functional requirements covered. No requirement left unassigned.

---

## Critical Blockers Summary

| Blocker ID | Description | Affected Tasks | Resolution Required From |
|---|---|---|---|
| MI-01 | API авторизации не специфицировано | TASK-02 (BLOCKED) | Backend Team / Architect |
| AMB-05 | Механизм сессии не выбран | TASK-04, TASK-05 (BLOCKED) | Tech Lead / Architect |
| AMB-06 | TTL сессии не определён | TASK-04 (BLOCKED) | PO / Tech Lead |
| MI-07 | Обработка истёкшей сессии при AJAX | TASK-04, TASK-05 | Tech Lead / PO |
| AMB-01, AMB-02, AMB-03, AMB-04, AMB-07, AMB-08, MI-02, MI-03, MI-04, MI-05, MI-06 | Различные уточнения | TASK-01, TASK-02, TASK-03 | PO / BA / Security / UX / Frontend Lead |

---

## Quality Gate: Task Design

| Criterion | Status |
|---|---|
| Каждая задача имеет основание в Requirement Review | ✅ PASS |
| Каждое значимое подтверждённое требование покрыто задачей | ✅ PASS (FR-01–FR-10 все покрыты) |
| Summary и Description понятны без повторного чтения истории | ✅ PASS |
| Acceptance Criteria не содержат придуманных бизнес-правил | ✅ PASS (только из AC таблицы Review) |
| Traceability к требованиям сохранена | ✅ PASS (матрица выше) |
| Необоснованные дубликаты отсутствуют | ✅ PASS |
| Критические Ambiguities и Conflicts не скрыты | ✅ PASS (вынесены в Open Questions / Blockers) |
| Artifact готов к передаче агенту для создания задач через Jira Tool | ✅ PASS |

**Overall Quality Gate: PASSED** — Jira Tasks Artifact готов к использованию для создания задач в Jira.

---

## Notes for Jira Creation Agent

- **Jira Project, Assignee, Sprint, Fix Version, Issue Type** — не определены в этом артефакте, должны быть переданы через Context или заполнены агентом/человеком при создании.
- **Priority** отмечена как рекомендация (High для всех), но финальное решение — за PO / Team Lead.
- **Blockers** (MI-01, AMB-05, AMB-06, MI-07) требуют разрешения **до** начала разработки соответствующих задач. Рекомендуется создать задачи в Jira со статусом «Blocked» или «Ready for Refinement» с привязкой к этим вопросам.
- **Idempotency**: перед созданием каждой задачи проверить Jira на наличие существующих задач по Summary / Source Requirements для предотвращения дублей.