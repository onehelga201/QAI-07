---
name: test-design
description: Создание тестовой модели на основе Requirement Review
---

## Purpose

Проектирование риск-ориентированной тестовой модели по проверенному Requirement Review и формирование компактного Test Model Artifact, готового для создания сущностей через testomatio Tool. Skill не выполняет запись в testomatio самостоятельно.

## Inputs

Обязательно: валидный Requirement Review Artifact.
Опционально: ограничения тестирования, существующие тест-кейсы (только для анализа покрытия/дублей), правила приоритизации, дополнительный Context.

## Procedure

1. Определи тестируемые функции и бизнес-правила из Requirement Review.
2. Оцени риски и бизнес-критичность.
3. Определи Positive, Negative, Boundary и risk-based Scenarios. Для каждого подтверждённого FR включай соответствующие позитивные, негативные и граничные проверки; если деталь неоднозначна (например TTL или трактовка «нецелевой» ширины), не исключай сценарий целиком — включи проверку с предусловием/ожидаемым результатом из текста FR и пометь неизвестную деталь `BLOCKED`/Open Question.
4. Покрой Validation Rules, значимые Boundaries (включая соседние значения, например 360px и 359px, если это следует из FR), альтернативные потоки и зависимости.
5. Для каждого сценария сформулируй проверяемый Expected Result. Если сценариев больше 5, объединяй логически связанные проверки в один тест-кейс (например, сохранение сессии и повторный вход после истечения; 360px и 359px в одном boundary-тесте), не теряя покрытия.
6. Назначь Priority по риску/критичности и сохрани Traceability к Source Requirement.
7. Исключи необоснованные дубли; risk-based проверки явно помечай как QA/Risk-based.
8. Сформируй компактный Test Model Artifact и проверь Completion Criteria.

## Rules

- Не придумывай бизнес-поведение, которого нет в Requirement Review.
- Каждый сценарий должен иметь понятную цель и проверяемый Expected Result.
- Не создавай несколько сценариев об одном и том же без дополнительной ценности.
- Не скрывай нерешённые Ambiguities и Conflicts.
- Не вызывай testomatio Tool и не считай модель созданной до read-back.
- Если часть требований неоднозначна/противоречива, не скрывай это: включай проверку по подтверждённой части FR, а неизвестную деталь помечай `BLOCKED`/`REQUIRES_HUMAN_DECISION`/Open Question внутри шага или Expected Result. Не исключай весь сценарий, если само поведение (например, повторный вход после истечения сессии или граница 360/359px) прямо следует из FR. При `Gate: PASS WITH OPEN QUESTIONS` проектируй тесты для подтверждённых FR, не подменяя пробелы предположениями.

## Output (компактно, до 10 KB)

`test-model.md`:
- **Scope / Source** — run_id, страница, проект testomatio.
- **Coverage Matrix**: `Scenario ID | Source FR | Type | Priority | Risk/Blocker`.
- **Test Details**: для каждого сценария — Title, Preconditions (если нужны), Steps/Test Intent (3–6 шагов), Expected Result, Traceability, Open Question/Blocker.

Допустимые Priority: `HIGH`, `MEDIUM`, `LOW` (если проектом не задано иное). Базовые Type: `positive`, `negative`, `boundary`, `risk-based`. Не копируй Requirement Review целиком.

## Completion Criteria

- критические подтверждённые требования покрыты;
- Positive, Negative, Validation/Boundary и risk-based сценарии представлены, где применимо;
- у каждого готового сценария есть проверяемый Expected Result и Priority;
- Traceability к требованиям сохранена, дубликаты отсутствуют;
- risk-based сценарии отделены от бизнес-требований;
- нерешённые Ambiguities/Blockers видимы;
- артефакт готов к созданию сущностей через testomatio Tool.
