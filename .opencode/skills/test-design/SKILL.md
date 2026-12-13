---
name: test-design
description: Создание тестовой модели на основе Requirement Review
---

## Purpose

Skill проектирует риск-ориентированную тестовую модель на основании проверенного Requirement Review и формирует Test Model Artifact, пригодный для последующего создания тестовых сущностей через testomatio Tool.

Skill проектирует тесты. Он не выполняет тестирование и не создаёт сущности в testomatio напрямую.

## Inputs

**Обязательные входные данные:**

- валидный Requirement Review Artifact

**Опциональные входные данные:**

- ограничения тестирования
- релевантные существующие тест-кейсы, если агент получил их через testomatio Tool
- проектные правила приоритизации
- дополнительный Context, явно переданный агентом

## Context Management

- используй Requirement Review как основной вход для тест-дизайна
- не анализируй заново весь Confluence, если необходимая информация уже представлена в проверенном Requirement Review
- используй существующие тест-кейсы testomatio только для анализа текущего покрытия и предотвращения дублирования
- не загружай в Context всю тестовую модель testomatio, если достаточно релевантных тестов текущей функциональности
- не вызывай testomatio Tool самостоятельно: Tool-вызовы выполняются агентом

## Procedure

1. Определи тестируемые функции и бизнес-правила из Requirement Review
2. Оцени риски и бизнес-критичность
3. Определи Positive Scenarios
4. Определи Negative Scenarios
5. Покрой Validation Rules
6. Покрой значимые Boundary Conditions
7. Добавь важные альтернативные потоки и зависимости
8. Используй risk-based подход для дополнительного покрытия рисков
9. Для каждого сценария сформулируй проверяемый Expected Result
10. Назначь Priority на основании риска и критичности
11. Сохрани Traceability к Source Requirement
12. Сравни с переданными существующими тестами и исключи необоснованные дубли
13. Сформируй Test Model Artifact
14. Проверь Artifact по Completion Criteria

## Rules

- не придумывай бизнес-поведение, которого нет в Requirement Review
- допускаются risk-based проверки, не описанные дословно в требованиях, но они должны быть явно обозначены как QA/Risk-based, а не как бизнес-требование
- каждый сценарий должен иметь понятную цель и проверяемый Expected Result
- не создавай несколько сценариев, проверяющих одно и то же без дополнительной ценности
- не скрывай нерешённые Ambiguities и Conflicts
- не вызывай testomatio Tool
- не считай Test Model фактически созданной в testomatio до подтверждения Tool на уровне агента

## Reasoning Patterns

### Self-Refine / Critic

Основной паттерн для проверки качества Test Model: Generate — Evaluate — Improve — Evaluate. Проверяй полноту покрытия, негативные сценарии, границы, ожидаемые результаты, приоритеты, трассировку и дубли.

### Branching / Tree

Не применяется по умолчанию. Используй только если есть несколько существенно разных тестовых стратегий или вариантов покрытия, влияющих на риск, стоимость или время. Сравни не более трёх вариантов и выбери наиболее обоснованный.

### Reviewer

Если Agent Workflow включает независимый Reviewer для критической Test Model, передай ему валидный Test Model Artifact и необходимые исходные ссылки, а не полную историю работы Skill.

## Output

Создай Test Model Artifact максимум 5 тест кейсов. Для каждого тестового сценария укажи:

- Local ID
- Title
- Source Requirement
- Priority
- Type
- Preconditions, если применимо
- Steps или Test Intent
- Expected Result
- Risk Reference, если сценарий risk-based
- Open Question или Blocker, если сценарий зависит от нерешенной неоднозначности

Допустимые значения Priority: HIGH, MEDIUM, LOW, если проектом не определен другой контракт.

Допустимые базовые Type: positive, negative, boundary, risk-based, если проектом не определен другой контракт.

## Artifact Contract

- **Producer:** Skill test-design.
- **Consumer:** Agent, этап создания тестовых сущностей через testomatio Tool.
- **Artifact:** Test Model.
- **Validation:** Completion Criteria этого Skill.
- **Error Handling:** если критическая часть требований неоднозначна, не выдумывай Expected Result; пометь зависимые сценарии как BLOCKED/REQUIRES_HUMAN_DECISION или исключи их из готовой к созданию части Artifact с явным объяснением.

## Completion Criteria

- критические подтвержденные требования имеют тестовое покрытие
- Positive Scenarios покрыты
- релевантные Negative Scenarios покрыты
- Validation Rules покрыты
- значимые Boundary Conditions покрыты
- Expected Result определён для каждого готового сценария
- Priority назначен или явно отмечено, что он требует внешнего решения
- Traceability к требованиям сохранена
- risk-based сценарии отделены от бизнес-требований
- необоснованные дубликаты отсутствуют
- нерешённые Ambiguities и Blockers видимы
- Artifact готов к передаче агенту для создания тестовых сущностей через testomatio Tool