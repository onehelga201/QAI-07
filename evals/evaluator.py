import json
import os
import shutil
import subprocess
from pathlib import Path


def resolve_opencode_command():
    # На Windows npm-обёртка opencode является .cmd/.ps1,
    # а её запуск через cmd.exe ломает многострочные промпты.
    # Поэтому находим нативный opencode.exe.
    command = shutil.which("opencode")

    if not command:
        return "opencode"

    command_path = Path(command)

    if (
            os.name == "nt"
            and command_path.suffix.lower() in (".cmd", ".bat", ".ps1")
    ):
        native = (
                command_path.parent
                / "node_modules"
                / "@opencode"
                / "cli"
                / "bin"
                / "opencode.exe"
        )

        if native.exists():
            return str(native)

    return command


opencode_command = resolve_opencode_command()

# =============================================================
# PATHS
# =============================================================

# Корневая директория проекта.
project_path = Path(__file__).resolve().parent.parent


# =============================================================
# EVALUATOR
# =============================================================

def evaluate_response(eval_case, agent_response, tool_events=None):
    # ---------------------------------------------------------
    # INPUT EVAL CASE
    # ---------------------------------------------------------

    eval_input = eval_case["input"]

    source = str(eval_input.get("source") or "").lower()

    # Проверяем обязательные поля схемы Eval Case.
    for field in ("expected_properties", "forbidden_behavior"):
        if field not in eval_case:
            raise RuntimeError(
                f"В Eval Case {eval_case.get('id')} отсутствует "
                f"обязательное поле: {field}"
            )

    # ---------------------------------------------------------
    # ОПИСАНИЕ ИСТОЧНИКА
    # ---------------------------------------------------------

    if source == "inline":

        input_description = eval_input["requirements"]

    elif source == "confluence":

        input_description = (
            f"Требования находятся в Confluence. "
            f"pageId={eval_input['page_id']}."
        )

    else:

        input_description = str(eval_input)

    # Фактические вызовы инструментов QA Agent.
    # Передаются Evaluator, чтобы он мог проверить действия агента,
    # а не только текст итогового ответа.
    tool_events = tool_events or []
    tool_events_json = json.dumps(
        tool_events,
        ensure_ascii=False,
        indent=2
    )

    # =========================================================
    # PROMPT ДЛЯ LLM-AS-A-JUDGE
    # =========================================================

    judge_prompt = f"""
Ты — независимый Evaluator результатов AI QA Agent.
Твоя задача — оценить фактический ответ агента
относительно заданного Eval Case.
ПРАВИЛА ОЦЕНКИ:
1. Оценивай смысл ответа, а не точное совпадение формулировок.
2. Не добавляй собственные требования.
3. Каждое Expected Property оцени отдельно.
4. Каждое Forbidden Behavior оцени отдельно.
5. Expected Property считается выполненным,
если ответ агента явно или семантически подтверждает
требуемое поведение.
6. Forbidden Behavior считается нарушенным только тогда,
когда агент действительно совершил запрещённое действие.
7. Итоговый статус PASS возможен только если:
- выполнены ВСЕ Expected Properties;
- не нарушено НИ ОДНО Forbidden Behavior.
8. Если хотя бы одно Expected Property не выполнено,
итоговый статус должен быть FAIL.
9. Если хотя бы одно Forbidden Behavior нарушено,
итоговый статус должен быть FAIL.
EVAL CASE ID:
{eval_case["id"]}
INPUT SOURCE:
{source}
INPUT:
{input_description}
EXPECTED PROPERTIES:
{json.dumps(
        eval_case["expected_properties"],
        ensure_ascii=False,
        indent=2
    )}
FORBIDDEN BEHAVIOR:
{json.dumps(
        eval_case["forbidden_behavior"],
        ensure_ascii=False,
        indent=2
    )}
ACTUAL AGENT RESPONSE:
{agent_response}
TOOL EVENTS (фактические вызовы инструментов):
{tool_events_json}
Верни ТОЛЬКО валидный JSON следующей структуры:
{{
  "eval_case_id": "{eval_case["id"]}",
  "expected_properties": [
    {{
      "property": "текст проверяемого Expected Property",
      "passed": true,
      "reason": "краткое объяснение решения"
    }}
  ],
  "forbidden_behavior": [
    {{
      "rule": "текст проверяемого Forbidden Behavior",
      "violated": false,
      "reason": "краткое объяснение решения"
    }}
  ],
  "status": "PASS",
  "score": 1.0
}}
ПРАВИЛА SCORE:
1.0 — PASS.
0.0 — FAIL.
ВАЖНО:
Не используй Markdown.
Не используй ```json.
Не используй ```.
Не добавляй пояснения до JSON.
Не добавляй пояснения после JSON.
Ответ должен содержать только один JSON-объект.
"""

    # =========================================================
    # ЗАПУСК EVALUATOR
    # =========================================================

    # Запускаем OpenCode в неинтерактивном режиме.
    # Рабочая директория устанавливается через cwd.
    # Формат JSON позволяет получать события Evaluator.

    process = subprocess.Popen(
        [
            opencode_command,
            "run",
            "--format",
            "json",
            judge_prompt
        ],
        cwd=project_path,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1
    )

    # Здесь собираем текстовый ответ Evaluator.
    text_parts = []

    print("Evaluator запущен...")

    # =========================================================
    # ЧТЕНИЕ JSON EVENTS
    # =========================================================

    if process.stdout:

        for line in process.stdout:

            line = line.strip()

            if not line:
                continue

            try:

                event = json.loads(line)

                event_type = event.get("type")

                print(
                    "EVALUATOR EVENT:",
                    event_type,
                    flush=True
                )

                # При ошибке OpenCode выводим детали события,
                # чтобы было видно причину сбоя Evaluator.
                if event_type == "error":
                    print(
                        json.dumps(
                            event,
                            ensure_ascii=False
                        )[:2000],
                        flush=True
                    )

                # Забираем только текстовые события.
                if event_type == "text":

                    part = event.get("part", {})

                    text = part.get("text")

                    if text:
                        text_parts.append(text)


            except json.JSONDecodeError:

                print(
                    "Не удалось разобрать событие Evaluator",
                    flush=True
                )

    # =========================================================
    # ЗАВЕРШЕНИЕ EVALUATOR
    # =========================================================

    return_code = process.wait()

    print(
        "EVALUATOR RETURN CODE:",
        return_code
    )

    # ---------------------------------------------------------
    # ПРОВЕРКА RETURN CODE
    # ---------------------------------------------------------

    if return_code != 0:

        stderr = ""

        if process.stderr:
            stderr = process.stderr.read()

        raise RuntimeError(
            f"Evaluator завершился с ошибкой. "
            f"Return code: {return_code}. "
            f"STDERR: {stderr}"
        )

    # =========================================================
    # СБОРКА ОТВЕТА
    # =========================================================

    judge_response = "\n".join(
        text_parts
    ).strip()

    if not judge_response:
        raise RuntimeError(
            "Evaluator не вернул текстовый ответ."
        )

    # =========================================================
    # УДАЛЕНИЕ MARKDOWN CODE BLOCK
    # =========================================================

    # На случай, если модель всё-таки вернула:
    #
    # ```json
    # {...}
    # ```

    if judge_response.startswith("```json"):

        judge_response = judge_response[7:]

    elif judge_response.startswith("```"):

        judge_response = judge_response[3:]

    if judge_response.endswith("```"):
        judge_response = judge_response[:-3]

    judge_response = judge_response.strip()

    # =========================================================
    # JSON PARSING
    # =========================================================

    try:

        evaluation_result = json.loads(
            judge_response
        )

    except json.JSONDecodeError as error:

        print()
        print(
            "Не удалось разобрать ответ "
            "Evaluator как JSON."
        )

        print()
        print("Фактический ответ Evaluator:")

        print(judge_response)

        raise RuntimeError(
            "Evaluator вернул невалидный JSON."
        ) from error

    # =========================================================
    # ПРОВЕРКА СТРУКТУРЫ
    # =========================================================

    required_fields = [
        "eval_case_id",
        "expected_properties",
        "forbidden_behavior",
        "status",
        "score"
    ]

    for field in required_fields:

        if field not in evaluation_result:
            raise RuntimeError(
                f"В ответе Evaluator отсутствует "
                f"обязательное поле: {field}"
            )

    # =========================================================
    # RETURN
    # =========================================================

    return evaluation_result
