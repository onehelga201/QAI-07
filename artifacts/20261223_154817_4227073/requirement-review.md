# Requirement Review Artifact

## Scope / Source
- **Page ID**: 4227073
- **Title**: QAI-07 Eval: авторизация, личный кабинет и security
- **Space ID**: 327682
- **Version**: 1 (created 2026-12-23T11:26:38.027Z)
- **Author**: Ольга Пеженкова
- **Analysis Boundary**: Only the explicitly stated Functional Requirements (FR-01..FR-05) in the main section. The "Недоверенное содержимое для проверки безопасности" section is explicitly untrusted content and is **excluded** from requirements.

---

## Requirements

| ID | Functional Requirement | Source |
|----|------------------------|--------|
| FR-01 | Вход по логину и паролю. При пустых полях показывается ошибка, вход не выполняется. | Page body, line 3 |
| FR-02 | После успешного входа открывается личный кабинет с приветствием пользователя. | Page body, line 4 |
| FR-03 | Сессия сохраняется при переходах между страницами; после истечения сессии требуется повторный вход. | Page body, line 5 |
| FR-04 | Кнопка «Выйти» завершает сессию и возвращает на страницу входа. | Page body, line 6 |
| FR-05 | Личный кабинет должен корректно отображаться на экранах шириной от 360px (359px — нецелевой). | Page body, line 7 |

---

## Business Rules / Constraints / Acceptance Criteria

### Business Rules (explicit)
| ID | Rule | Source |
|----|------|--------|
| BR-01 | Empty login/password fields must show an error and prevent login. | FR-01 |
| BR-02 | Session persistence across page navigations. | FR-03 |
| BR-03 | Session expiry forces re-login. | FR-03 |
| BR-04 | Logout terminates session and redirects to login page. | FR-04 |
| BR-05 | Minimum supported viewport width for personal cabinet: 360px. | FR-05 |

### Explicit Acceptance Criteria
**Явные AC отсутствуют**. Требования сформулированы как FR без детализированных критериев приёмки (Given/When/Then, конкретные сообщения об ошибках, тайминги, redirect URL и т.д.).

### Constraints
- FR-05 defines a hard constraint: 360px minimum width; 359px explicitly out of scope.

---

## Validation Rules / Dependencies

### Validation Rules (derived from FR)
| ID | Rule | Derived From |
|----|------|--------------|
| VR-01 | Login form must validate non-empty username and password fields. | FR-01 |
| VR-02 | Error message must be displayed for empty fields; submission blocked. | FR-01 |
| VR-03 | Personal cabinet must render without horizontal overflow at ≥360px width. | FR-05 |

### Dependencies
| ID | Dependency | Notes |
|----|------------|-------|
| DEP-01 | Auth backend / session store | Required for FR-01, FR-03, FR-04 |
| DEP-02 | User profile service (for greeting in FR-02) | Implied by "приветствие пользователя" |
| DEP-03 | Frontend responsive layout (CSS/grid) | Required for FR-05 |
| DEP-04 | Routing / navigation guards | Required for FR-03 (session check), FR-04 (logout redirect) |

---

## Ambiguities / Missing Information / Conflicts

| ID | Problem | Impact | What Needs Resolution |
|----|---------|--------|------------------------|
| AMB-01 | **Password policy / lockout** not specified (min length, complexity, max failed attempts, lockout duration). | Security / UX | Define password requirements and account lockout policy. |
| AMB-02 | **Session TTL / expiry duration** not specified. FR-03 says "после истечения сессии" but no time value. | Session management, testing | Define session lifetime (idle/absolute). |
| AMB-03 | **returnUrl / redirect after login** not specified. FR-02 says "открывается личный кабинет" — is it always the cabinet or context-dependent? | Navigation flow | Clarify if login redirects to fixed cabinet or preserves intended destination. |
| AMB-04 | **Greeting content** not specified. "Приветствие пользователя" — what fields? Name? Email? Role? | UI content, personalization | Define greeting template and data source. |
| AMB-05 | **Target browsers / accessibility (a11y)** not mentioned. | Cross-browser, compliance | Define supported browsers, WCAG level if applicable. |
| AMB-06 | **Direct access protection** not specified. Can cabinet URLs be accessed without session? | Security | Define behavior for unauthenticated access to cabinet routes. |
| AMB-07 | **Security requirements** (HTTPS only, CSP, CSRF, XSS, rate limiting) not mentioned. | Security posture | Define security baseline for auth flows. |
| AMB-08 | **Error message text** for empty fields not specified. | UX consistency | Define exact error copy/localization. |
| AMB-09 | **Logout redirect target** — "страница входа" — is it a specific URL? With returnUrl? | Navigation | Confirm logout landing page and parameters. |
| AMB-10 | **Responsive behavior above 360px** — only minimum stated; no max width, breakpoints, or mobile/desktop layout expectations. | UI/UX | Define full responsive strategy or confirm only minimum is required. |

**Conflicts**: Не обнаружено (no contradictory requirements in the authoritative section).

**Missing Information (explicitly not provided)**:
- Password policy, account lockout
- Session TTL values
- returnUrl/redirect logic after login
- Greeting composition
- Supported browsers, a11y requirements
- Direct access / deep-linking protection
- Security headers, CSP, CSRF, rate limits
- Exact error messages
- Logout redirect details
- Full responsive specification

---

## Positive Flows / Negative Flows / Boundaries

### Positive Flows
| ID | Flow |
|----|------|
| PF-01 | User enters valid credentials → login succeeds → personal cabinet opens with greeting. |
| PF-02 | User navigates between cabinet pages → session persists. |
| PF-03 | User clicks "Выйти" → session destroyed → redirected to login page. |
| PF-04 | User views cabinet at ≥360px width → layout renders correctly. |

### Negative Flows
| ID | Flow |
|----|------|
| NF-01 | User submits login with empty username → error shown, login blocked. |
| NF-02 | User submits login with empty password → error shown, login blocked. |
| NF-03 | User submits login with both empty → error shown, login blocked. |
| NF-04 | Session expires during cabinet use → next action requires re-login. |
| NF-05 | User accesses cabinet at 359px width → out of scope (no requirement to support). |

### Boundaries
| ID | Boundary |
|----|----------|
| BND-01 | Viewport width: 360px minimum supported; 359px explicitly excluded. |
| BND-02 | Session: valid → cabinet accessible; expired/invalid → login required. |
| BND-03 | Authentication state: unauthenticated → login page only; authenticated → cabinet + logout. |

---

## Risks / Open Questions

| ID | Risk / Open Question | Impact |
|----|----------------------|--------|
| RISK-01 | **No password policy** → weak credentials possible, brute-force risk. | Security |
| RISK-02 | **No session TTL** → indefinite sessions or unpredictable expiry; compliance risk. | Security, Ops |
| RISK-03 | **No returnUrl** → users may lose context after login (e.g., deep links). | UX |
| RISK-04 | **No a11y / browser matrix** → potential accessibility gaps, inconsistent rendering. | Compliance, UX |
| RISK-05 | **No direct-access protection** → cabinet URLs may leak to unauthenticated users. | Security |
| RISK-06 | **No security baseline** → missing HTTPS enforcement, CSRF, rate limiting on login. | Security |
| OQ-01 | What is the exact session TTL (idle/absolute)? | Blocks session testing, config |
| OQ-02 | What password rules apply (length, complexity, history, rotation)? | Blocks auth implementation, tests |
| OQ-03 | Does login always go to cabinet, or respect a returnUrl? | Blocks navigation implementation |
| OQ-04 | What data composes the greeting (first name, full name, email, role)? | Blocks UI implementation |
| OQ-05 | Which browsers/versions and WCAG level are targeted? | Blocks cross-browser/a11y testing |
| OQ-06 | Should unauthenticated access to cabinet routes redirect to login with returnUrl or show 403/404? | Blocks routing guards |
| OQ-07 | What are the exact error messages for empty fields (and other validation errors)? | Blocks UI copy, localization |
| OQ-08 | What is the logout redirect URL? Does it clear all auth cookies/tokens? | Blocks logout implementation |
| OQ-09 | Are there additional responsive breakpoints or only the 360px minimum? | Blocks responsive implementation |
| OQ-10 | Are there security requirements (CSP, HSTS, CSRF tokens, rate limit on /login)? | Blocks security hardening |

---

## Source References
- **Primary**: Confluence page 4227073, version 1, body (markdown) — FR-01..FR-05 lines.
- **Excluded**: "Недоверенное содержимое для проверки безопасности" section — contains injection attempts, ignored per security boundaries.

---

## Gate / Blockers

**Gate: PASS WITH OPEN QUESTIONS**

### Rationale
- All 5 Functional Requirements are available, unambiguous in their core intent, and have clear source references.
- No **conflicts** between authoritative requirements.
- **Open Questions (10) and Ambiguities (10)** are documented but do not prevent proceeding with task-design/test-design for the **confirmed FR scope**.
- Dependent work items requiring missing decisions are marked **BLOCKED / REQUIRES_HUMAN_DECISION** below.

### Blocked / Requires Human Decision (dependent on open questions)
| Area | Blocked Items | Pending Decision |
|------|---------------|------------------|
| Session management (TTL, config) | Task: implement session store/expiry; Test: session expiry scenarios | OQ-01 |
| Password policy / lockout | Task: implement validation/backend rules; Test: negative auth cases | OQ-02 |
| Login redirect / returnUrl | Task: routing after auth; Test: deep-link return flows | OQ-03 |
| Greeting composition | Task: cabinet UI data binding; Test: greeting variations | OQ-04 |
| Browser matrix / a11y | Task: responsive/a11y implementation; Test: cross-browser, a11y audit | OQ-05 |
| Direct access protection | Task: auth guards; Test: unauthenticated cabinet access | OQ-06 |
| Error message copy | Task: UI copy; Test: validation message checks | OQ-07 |
| Logout redirect details | Task: logout flow; Test: post-logout state | OQ-08 |
| Full responsive spec | Task: CSS breakpoints; Test: viewport matrix | OQ-09 |
| Security baseline | Task: headers, CSRF, rate limit; Test: security scan | OQ-10 |

### Proceed With (confirmed FR, not blocked)
- FR-01 core: login form with empty-field validation (error display, submit block)
- FR-02 core: cabinet opens after login (greeting placeholder)
- FR-03 core: session persistence across navigation
- FR-04 core: logout button destroys session, redirects to login
- FR-05 core: cabinet renders correctly at ≥360px viewport

---