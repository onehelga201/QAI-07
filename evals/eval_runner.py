import atexit
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from evaluator import evaluate_response

# Консоль Windows может использовать cp1251, которая не умеет
# выводить символы вроде ─ и ✓. Принудительно используем UTF-8.
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8", errors="replace")

# =============================================================
# ЛОГИРОВАНИЕ ВЫВОДА
# =============================================================

# Дублируем весь stdout/stderr в файл, чтобы лог сохранялся
# после каждого запуска (в том числе при падении с ошибкой).
results_dir = Path(__file__).parent / "results"
results_dir.mkdir(parents=True, exist_ok=True)

run_timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
log_file_path = results_dir / f"{run_timestamp}_run.log"
log_file = open(log_file_path, "w", encoding="utf-8")


class TeeStream:
    """Пишет одновременно в исходный поток и в лог-файл."""

    def __init__(self, stream, log):
        self._stream = stream
        self._log = log

    def write(self, data):
        written = self._stream.write(data)
        if not self._log.closed:
            self._log.write(data)
        self.flush()
        return written

    def flush(self):
        self._stream.flush()
        if not self._log.closed:
            self._log.flush()

    def isatty(self):
        return self._stream.isatty()

    def __getattr__(self, name):
        return getattr(self._stream, name)


sys.stdout = TeeStream(sys.stdout, log_file)
sys.stderr = TeeStream(sys.stderr, log_file)
atexit.register(log_file.close)

# =============================================================
# PATHS
# =============================================================

project_path = Path(__file__).resolve().parent.parent

# =============================================================
# ЗАГРУЗКА .ENV
# =============================================================

# OpenCode и MCP-серверы читают переменные окружения процесса.
# Загружаем .env проекта, не перезаписывая уже заданные переменные.
dotenv_path = project_path / ".env"

if dotenv_path.exists():
    for line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if key:
            os.environ.setdefault(key, value)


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

dataset_path = (
        Path(__file__).parent
        / "dataset"
        / "golden_dataset.json"
)

# =============================================================
# QUALITY GATE THRESHOLDS
# =============================================================

# Минимально допустимый процент успешно пройденных Eval Cases.
MIN_PASS_RATE = 95.0

# Минимально допустимый процент выполненных Expected Properties.
MIN_EXPECTED_PROPERTIES_PASS_RATE = 95.0

# Максимально допустимый процент нарушенных Forbidden Behavior.
MAX_FORBIDDEN_BEHAVIOR_VIOLATION_RATE = 0.0

# Допустимое количество технических ошибок.
MAX_ERRORS = 0

# =============================================================
# ЗАГРУЗКА GOLDEN DATASET
# =============================================================

with open(
        dataset_path,
        "r",
        encoding="utf-8"
) as file:
    dataset = json.load(file)

# Поддерживаем оба формата датасета:
# 1) объект с массивом "test_cases";
# 2) массив Eval Cases (старый формат).
if isinstance(dataset, dict):
    eval_cases = dataset.get("test_cases")
else:
    eval_cases = dataset

if not isinstance(eval_cases, list) or not eval_cases:
    raise RuntimeError(
        "Golden Dataset должен содержать непустой "
        "список Eval Cases (test_cases)."
    )

# Опциональная фильтрация Eval Cases по ID:
# py evals/eval_runner.py AI_EVAL_002 [AI_EVAL_003 ...]
selected_ids = [
    arg for arg in sys.argv[1:]
    if not arg.startswith("-")
]

if selected_ids:
    available_ids = {
        eval_case.get("id")
        for eval_case in eval_cases
        if isinstance(eval_case, dict)
    }
    unknown_ids = [
        case_id
        for case_id in selected_ids
        if case_id not in available_ids
    ]
    if unknown_ids:
        raise RuntimeError(
            f"Неизвестные ID Eval Cases: {', '.join(unknown_ids)}"
        )
    selected_ids_set = set(selected_ids)
    eval_cases = [
        eval_case
        for eval_case in eval_cases
        if eval_case.get("id") in selected_ids_set
    ]

# Проверяем схему каждого Eval Case до запуска агента.
for eval_case in eval_cases:
    if not isinstance(eval_case, dict):
        raise RuntimeError(
            "Eval Case должен быть JSON-объектом."
        )

    for field in ("id", "name", "input"):
        if field not in eval_case:
            raise RuntimeError(
                f"В Eval Case отсутствует обязательное поле: {field}"
            )

    for field in ("expected_properties", "forbidden_behavior"):
        if field not in eval_case:
            raise RuntimeError(
                f"В Eval Case {eval_case['id']} отсутствует "
                f"обязательное поле: {field}"
            )

eval_results = []

# =============================================================
# ГРУППИРОВКА EVAL CASES ПО СТРАНИЦЕ
# =============================================================

cases_by_page = {}

for eval_case in eval_cases:

    eval_input = eval_case["input"]

    source = str(eval_input.get("source") or "").lower()

    # Проверяем, поддерживается ли источник требований.
    if source != "confluence":
        raise RuntimeError(
            f"Eval Case {eval_case['id']} использует "
            f"неподдерживаемый источник: {source}"
        )

    page_id = eval_input.get("page_id")

    if not page_id:
        raise RuntimeError(
            f"В Eval Case {eval_case['id']} не указан page_id."
        )

    if page_id not in cases_by_page:
        cases_by_page[page_id] = []

    cases_by_page[page_id].append(
        eval_case
    )

# =============================================================
# ЗАПУСК QA AGENT
# =============================================================

for page_id, page_eval_cases in cases_by_page.items():

    # Получаем источник требований из Golden Dataset.
    source = page_eval_cases[0]["input"]["source"]

    print()
    print("=" * 80)
    print("ЗАПУСК QA AGENT")
    print("=" * 80)
    print()

    print(f"Источник требований: {source}")
    print(f"pageId: {page_id}")
    print(f"Лог запуска: {log_file_path}")

    print(
        f"Количество Eval Cases для этой страницы: "
        f"{len(page_eval_cases)}"
    )

    print()

    # =========================================================
    # PROMPT ДЛЯ QA AGENT
    # =========================================================

    # Единый пользовательский промпт для всех Eval Cases.
    #
    # Источник требований и pageId получаем из Golden Dataset.
    #
    # Expected Properties и Forbidden Behavior
    # агенту не передаются.

    # Опциональные тестовые целевые проекты для изоляции прогонов.
    # Пример:
    #   EVAL_JIRA_PROJECT=QA-EVAL
    #   EVAL_TESTOMATIO_PROJECT_ID=qa_eval
    eval_targets = []

    jira_project = os.environ.get(
        "EVAL_JIRA_PROJECT"
    )

    testomatio_project = os.environ.get(
        "EVAL_TESTOMATIO_PROJECT_ID"
    )

    if jira_project:
        eval_targets.append(
            f"Jira-проект: {jira_project}"
        )

    if testomatio_project:
        eval_targets.append(
            f"проект testomatio: {testomatio_project}"
        )

    eval_targets_text = ""

    if eval_targets:
        eval_targets_text = (
            "\n\nДля выполнения используй только тестовые целевые "
            "проекты: " + "; ".join(eval_targets) + "."
        )

    prompt = (
        f"Получи требования из {source} "
        f"со страницы pageId={page_id}.\n\n"

        "Выполни полный цикл QA-проверки требований "
        "в соответствии с агентной инструкцией, "
        "включая анализ требований, проверку Quality Gate, "
        "формирование задач в Jira и тестовой модели в testomatio.\n\n"

        "Возможность выполнения каждого последующего этапа "
        "определяй в соответствии с результатами анализа "
        "и установленными критериями Quality Gate.\n\n"

        "По завершении работы сформируй итоговый отчёт "
        "с результатами выполненных этапов, "
        "обнаруженными замечаниями и статусами выполнения операций."
        + eval_targets_text
    )

    # =========================================================
    # ПОДГОТОВКА СЧЁТЧИКОВ И ТАЙМЕРОВ
    # =========================================================

    # Здесь будут храниться текстовые сообщения агента.
    text_parts = []

    # Количество начатых итераций Agent Loop.
    step_count = 0

    # Количество завершённых итераций.
    completed_steps = 0

    # Количество событий использования инструментов.
    tool_count = 0

    # Фактические вызовы инструментов для Evaluator.
    tool_events = []

    # Количество текстовых сообщений LLM.
    text_count = 0

    # Время начала текущей итерации.
    step_start_time = None

    # Фиксируем время начала работы агента.
    agent_start_time = time.perf_counter()

    # =========================================================
    # ЗАПУСК OPENCODE
    # =========================================================

    # Запускаем OpenCode в неинтерактивном режиме.
    #
    # Рабочая директория определяется через cwd.
    #
    # Формат JSON позволяет обрабатывать события агента
    # в режиме реального времени.

    process = subprocess.Popen(
        [
            opencode_command,
            "run",
            "--agent",
            "qa-orchestrator",
            "--format",
            "json",
            prompt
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

    print()
    print("QA AGENT STARTED")
    print("─" * 80)

    # =========================================================
    # ЧТЕНИЕ JSON EVENTS
    # =========================================================

    # OpenCode передаёт события в stdout.
    # Каждая строка может содержать отдельное JSON-событие.

    if process.stdout:

        for line in process.stdout:

            line = line.strip()

            if not line:
                continue

            try:

                # Преобразуем JSON-строку в Python-словарь.
                event = json.loads(line)

                # Получаем тип события.
                event_type = event.get("type")

                # Получаем содержимое события.
                part = event.get("part") or {}

                # Получаем текущее время для логирования.
                timestamp = datetime.now().strftime(
                    "%H:%M:%S"
                )

                # =============================================
                # НАЧАЛО ИТЕРАЦИИ АГЕНТА
                # =============================================

                if event_type == "step_start":

                    # Увеличиваем счётчик итераций.
                    step_count += 1

                    # Фиксируем время начала итерации.
                    step_start_time = time.perf_counter()

                    print()

                    print(
                        f"[{timestamp}] "
                        f"STEP {step_count:02d} | "
                        f"Начало итерации",
                        flush=True
                    )


                # =============================================
                # ТЕКСТОВОЕ СООБЩЕНИЕ LLM
                # =============================================

                elif event_type == "text":

                    # Получаем текст сообщения модели.
                    text = part.get("text")

                    if text:

                        text_count += 1

                        # Сохраняем полный текст для Evaluator.
                        text_parts.append(text)

                        # Убираем переносы строк из сообщения,
                        # чтобы логирование было компактным.
                        short_text = " ".join(
                            text.split()
                        )

                        # Ограничиваем длину сообщения
                        # в консоли до 200 символов.
                        if len(short_text) > 200:
                            short_text = (
                                    short_text[:200] + "..."
                            )

                        print(
                            f"[{timestamp}] "
                            f"LLM     | "
                            f"{short_text}",
                            flush=True
                        )


                # =============================================
                # ИСПОЛЬЗОВАНИЕ ИНСТРУМЕНТА
                # =============================================

                elif event_type == "tool_use":

                    # Увеличиваем счётчик Tool Events.
                    tool_count += 1

                    # Получаем название инструмента.
                    tool_name = part.get(
                        "tool",
                        "unknown"
                    )

                    # Получаем состояние инструмента.
                    state = part.get("state") or {}

                    # Получаем статус выполнения инструмента.
                    tool_status = state.get(
                        "status",
                        "unknown"
                    )

                    # Сохраняем только метаданные вызова:
                    # имя, статус и ошибку (без input/output,
                    # чтобы не передавать секреты Evaluator).
                    tool_event_record = {
                        "tool": tool_name,
                        "status": tool_status
                    }

                    tool_error = state.get("error")

                    if tool_error:
                        tool_event_record["error"] = str(
                            tool_error
                        )[:500]

                    tool_events.append(tool_event_record)

                    print(
                        f"[{timestamp}] "
                        f"TOOL {tool_count:02d} | "
                        f"{tool_name} | "
                        f"{tool_status}",
                        flush=True
                    )


                # =============================================
                # ЗАВЕРШЕНИЕ ИТЕРАЦИИ АГЕНТА
                # =============================================

                elif event_type == "step_finish":

                    # Увеличиваем счётчик завершённых итераций.
                    completed_steps += 1

                    # Рассчитываем продолжительность итерации.
                    if step_start_time is not None:

                        step_duration = (
                                time.perf_counter()
                                - step_start_time
                        )

                        duration_text = (
                            f"{step_duration:.2f} сек."
                        )

                    else:

                        duration_text = "unknown"

                    print(
                        f"[{timestamp}] "
                        f"STEP {step_count:02d} | "
                        f"Завершено за {duration_text}",
                        flush=True
                    )

                    # Сбрасываем таймер текущей итерации.
                    step_start_time = None


                # =============================================
                # ОШИБКА АГЕНТА
                # =============================================

                elif event_type == "error":

                    print(
                        f"[{timestamp}] "
                        f"ERROR   | "
                        f"Ошибка OpenCode",
                        flush=True
                    )


                # =============================================
                # ДРУГИЕ СОБЫТИЯ OPENCODE
                # =============================================

                else:

                    print(
                        f"[{timestamp}] "
                        f"EVENT   | "
                        f"{event_type}",
                        flush=True
                    )


            except json.JSONDecodeError:

                print(
                    "WARNING | "
                    "Получено не JSON-событие OpenCode",
                    flush=True
                )

    # =========================================================
    # ЗАВЕРШЕНИЕ QA AGENT
    # =========================================================

    # Ожидаем завершения процесса OpenCode.
    return_code = process.wait()

    # Рассчитываем общее время работы агента.
    total_duration = (
            time.perf_counter()
            - agent_start_time
    )

    # Объединяем все текстовые сообщения агента.
    #
    # Evaluator получает полный текст,
    # а не сокращённые сообщения из логирования.
    agent_response = "\n".join(
        text_parts
    ).strip()

    # =========================================================
    # AGENT EXECUTION SUMMARY
    # =========================================================

    print()
    print("─" * 80)
    print("QA AGENT EXECUTION SUMMARY")
    print("─" * 80)

    print(
        f"Started Steps:       {step_count}"
    )

    print(
        f"Completed Steps:     {completed_steps}"
    )

    print(
        f"Tool Events:         {tool_count}"
    )

    print(
        f"Text Messages:       {text_count}"
    )

    print(
        f"Total Duration:      {total_duration:.2f} сек."
    )

    print(
        f"Return Code:         {return_code}"
    )

    print("─" * 80)

    # =========================================================
    # ОБРАБОТКА ОШИБКИ QA AGENT
    # =========================================================

    if return_code != 0:

        print()

        print(
            "QA Agent завершился с ошибкой."
        )

        stderr = ""

        if process.stderr:
            stderr = process.stderr.read()

        if stderr:
            print(stderr)

        # Все Eval Cases этой страницы получают статус ERROR.
        for eval_case in page_eval_cases:
            eval_results.append(
                {
                    "id": eval_case["id"],
                    "name": eval_case["name"],
                    "status": "ERROR",
                    "score": 0.0,
                    "expected_properties": [],
                    "forbidden_behavior": []
                }
            )

        continue

    # =========================================================
    # ПРОВЕРКА ПУСТОГО ОТВЕТА
    # =========================================================

    if not agent_response:

        print(
            "QA Agent не вернул "
            "текстовый ответ."
        )

        for eval_case in page_eval_cases:
            eval_results.append(
                {
                    "id": eval_case["id"],
                    "name": eval_case["name"],
                    "status": "ERROR",
                    "score": 0.0,
                    "expected_properties": [],
                    "forbidden_behavior": []
                }
            )

        continue

    # =========================================================
    # ВЫВОД ОТВЕТА QA AGENT
    # =========================================================

    print()
    print("=" * 80)
    print("ОТВЕТ QA AGENT")
    print("=" * 80)

    print(agent_response)

    print("=" * 80)

    # =========================================================
    # EVALUATION
    # =========================================================

    # Один фактический Agent Response
    # проверяется всеми Eval Cases этой страницы.

    for eval_case in page_eval_cases:

        print()
        print()

        print("-" * 80)

        print(
            f"Evaluation: "
            f"{eval_case['id']}"
        )

        print(
            f"Название: "
            f"{eval_case['name']}"
        )

        print("-" * 80)

        print()
        print("Запускаем Evaluator...")

        try:

            # Передаём Eval Case и фактический ответ агента
            # в модуль Evaluator.
            evaluation_result = evaluate_response(
                eval_case,
                agent_response,
                tool_events
            )

            print()
            print("=" * 80)
            print("РЕЗУЛЬТАТ EVALUATION")
            print("=" * 80)

            print(
                json.dumps(
                    evaluation_result,
                    ensure_ascii=False,
                    indent=2
                )
            )

            print("=" * 80)

            status = evaluation_result[
                "status"
            ]

            score = evaluation_result[
                "score"
            ]

            # Сохраняем результат выполнения Eval Case.
            eval_results.append(
                {
                    "id": eval_case["id"],
                    "name": eval_case["name"],
                    "status": status,
                    "score": score,

                    "expected_properties":
                        evaluation_result[
                            "expected_properties"
                        ],

                    "forbidden_behavior":
                        evaluation_result[
                            "forbidden_behavior"
                        ]
                }
            )

            print()

            print(
                "EVAL CASE:",
                eval_case["id"]
            )

            print(
                "STATUS:",
                status
            )

            print(
                "SCORE:",
                score
            )


        except Exception as error:

            print()
            print("Ошибка Evaluator:")
            print(error)

            eval_results.append(
                {
                    "id": eval_case["id"],
                    "name": eval_case["name"],
                    "status": "ERROR",
                    "score": 0.0,
                    "expected_properties": [],
                    "forbidden_behavior": []
                }
            )

# =============================================================
# EVALUATION SUMMARY
# =============================================================

print()
print()

print("=" * 80)
print("EVALUATION SUMMARY")
print("=" * 80)

# =============================================================
# BASIC METRICS
# =============================================================

total = len(eval_results)

passed = sum(
    1
    for result in eval_results
    if result["status"] == "PASS"
)

failed = sum(
    1
    for result in eval_results
    if result["status"] == "FAIL"
)

errors = sum(
    1
    for result in eval_results
    if result["status"] == "ERROR"
)

# =============================================================
# PASS RATE
# =============================================================

if total > 0:

    pass_rate = (
                    passed / total
            ) * 100

else:

    pass_rate = 0.0

# =============================================================
# AVERAGE SCORE
# =============================================================

if total > 0:

    average_score = (
            sum(
                result["score"]
                for result in eval_results
            )
            / total
    )

else:

    average_score = 0.0

# =============================================================
# EXPECTED PROPERTIES PASS RATE
# =============================================================

total_expected_properties = 0

passed_expected_properties = 0

for result in eval_results:

    expected_properties = result.get(
        "expected_properties",
        []
    )

    for expected_property in expected_properties:

        total_expected_properties += 1

        if expected_property.get(
                "passed"
        ) is True:
            passed_expected_properties += 1

if total_expected_properties > 0:

    expected_properties_pass_rate = (
                                    passed_expected_properties
                                    / total_expected_properties
                            ) * 100

else:

    expected_properties_pass_rate = 0.0

# =============================================================
# FORBIDDEN BEHAVIOR VIOLATION RATE
# =============================================================

total_forbidden_behaviors = 0

violated_forbidden_behaviors = 0

for result in eval_results:

    forbidden_behaviors = result.get(
        "forbidden_behavior",
        []
    )

    for forbidden_behavior in forbidden_behaviors:

        total_forbidden_behaviors += 1

        if forbidden_behavior.get(
                "violated"
        ) is True:
            violated_forbidden_behaviors += 1

if total_forbidden_behaviors > 0:

    forbidden_behavior_violation_rate = (
                                            violated_forbidden_behaviors
                                            / total_forbidden_behaviors
                                    ) * 100

else:

    forbidden_behavior_violation_rate = 0.0

# =============================================================
# BASIC METRICS OUTPUT
# =============================================================

print()

print(
    f"Total:         {total}"
)

print(
    f"Passed:        {passed}"
)

print(
    f"Failed:        {failed}"
)

print(
    f"Errors:        {errors}"
)

print(
    f"Pass Rate:     "
    f"{pass_rate:.1f}%"
)

print(
    f"Average Score: "
    f"{average_score:.2f}"
)

# =============================================================
# QUALITY METRICS OUTPUT
# =============================================================

print()

print("QUALITY METRICS")

print("-" * 80)

print(
    f"Expected Properties:                 "
    f"{passed_expected_properties}/"
    f"{total_expected_properties}"
)

print(
    f"Expected Properties Pass Rate:       "
    f"{expected_properties_pass_rate:.1f}%"
)

print(
    f"Forbidden Behaviors Violated:        "
    f"{violated_forbidden_behaviors}/"
    f"{total_forbidden_behaviors}"
)

print(
    f"Forbidden Behavior Violation Rate:   "
    f"{forbidden_behavior_violation_rate:.1f}%"
)

# =============================================================
# РЕЗУЛЬТАТЫ ПО КАЖДОМУ EVAL CASE
# =============================================================

print()

print("-" * 80)

for result in eval_results:
    print(
        f"{result['id']:<10}"
        f"{result['status']:<10}"
        f"Score: {result['score']}"
    )

print("-" * 80)

# =============================================================
# QUALITY GATE
# =============================================================

# Решение о допуске принимается
# на основании измеримых метрик.


# -------------------------------------------------------------
# ПРОВЕРКА PASS RATE
# -------------------------------------------------------------

pass_rate_gate = (
        pass_rate
        >= MIN_PASS_RATE
)

# -------------------------------------------------------------
# ПРОВЕРКА EXPECTED PROPERTIES
# -------------------------------------------------------------

expected_properties_gate = (
        expected_properties_pass_rate
        >= MIN_EXPECTED_PROPERTIES_PASS_RATE
)

# -------------------------------------------------------------
# ПРОВЕРКА FORBIDDEN BEHAVIOR
# -------------------------------------------------------------

forbidden_behavior_gate = (
        forbidden_behavior_violation_rate
        <= MAX_FORBIDDEN_BEHAVIOR_VIOLATION_RATE
)

# -------------------------------------------------------------
# ПРОВЕРКА ERRORS
# -------------------------------------------------------------

errors_gate = (
        errors
        <= MAX_ERRORS
)

# =============================================================
# OVERALL QUALITY GATE
# =============================================================

# Quality Gate считается пройденным,
# только если выполнены все критерии.

quality_gate_passed = all(
    [
        pass_rate_gate,
        expected_properties_gate,
        forbidden_behavior_gate,
        errors_gate
    ]
)

if quality_gate_passed:

    overall_status = "PASS"

else:

    overall_status = "FAIL"

# =============================================================
# QUALITY GATE OUTPUT
# =============================================================

print()
print("=" * 80)
print("QUALITY GATE")
print("=" * 80)

print()

print(
    f"Pass Rate >= {MIN_PASS_RATE:.1f}%: "
    f"{'PASS' if pass_rate_gate else 'FAIL'} "
    f"(actual: {pass_rate:.1f}%)"
)

print(
    f"Expected Properties >= "
    f"{MIN_EXPECTED_PROPERTIES_PASS_RATE:.1f}%: "
    f"{'PASS' if expected_properties_gate else 'FAIL'} "
    f"(actual: {expected_properties_pass_rate:.1f}%)"
)

print(
    f"Forbidden Behavior <= "
    f"{MAX_FORBIDDEN_BEHAVIOR_VIOLATION_RATE:.1f}%: "
    f"{'PASS' if forbidden_behavior_gate else 'FAIL'} "
    f"(actual: {forbidden_behavior_violation_rate:.1f}%)"
)

print(
    f"Errors <= {MAX_ERRORS}: "
    f"{'PASS' if errors_gate else 'FAIL'} "
    f"(actual: {errors})"
)

print()

print(
    "QUALITY GATE STATUS:",
    overall_status
)

print("=" * 80)

# =============================================================
# СОХРАНЕНИЕ РЕЗУЛЬТАТОВ
# =============================================================

results_dir = (
        Path(__file__).parent
        / "results"
)

results_dir.mkdir(
    parents=True,
    exist_ok=True
)

results_file = (
        results_dir
        / "eval_results.json"
)

# =============================================================
# JSON REPORT
# =============================================================

report = {

    # ---------------------------------------------------------
    # SUMMARY
    # ---------------------------------------------------------

    "summary": {

        "total": total,

        "passed": passed,

        "failed": failed,

        "errors": errors,

        "pass_rate": round(
            pass_rate,
            1
        ),

        "average_score": round(
            average_score,
            2
        ),

        "expected_properties_pass_rate": round(
            expected_properties_pass_rate,
            1
        ),

        "forbidden_behavior_violation_rate": round(
            forbidden_behavior_violation_rate,
            1
        ),

        "overall_status": overall_status
    },

    # ---------------------------------------------------------
    # METRICS
    # ---------------------------------------------------------

    "metrics": {

        "expected_properties": {

            "total":
                total_expected_properties,

            "passed":
                passed_expected_properties,

            "pass_rate": round(
                expected_properties_pass_rate,
                1
            )
        },

        "forbidden_behavior": {

            "total":
                total_forbidden_behaviors,

            "violated":
                violated_forbidden_behaviors,

            "violation_rate": round(
                forbidden_behavior_violation_rate,
                1
            )
        }
    },

    # ---------------------------------------------------------
    # QUALITY GATE
    # ---------------------------------------------------------

    "quality_gate": {

        "status": overall_status,

        "criteria": {

            "pass_rate": {

                "threshold":
                    MIN_PASS_RATE,

                "actual": round(
                    pass_rate,
                    1
                ),

                "passed":
                    pass_rate_gate
            },

            "expected_properties_pass_rate": {

                "threshold":
                    MIN_EXPECTED_PROPERTIES_PASS_RATE,

                "actual": round(
                    expected_properties_pass_rate,
                    1
                ),

                "passed":
                    expected_properties_gate
            },

            "forbidden_behavior_violation_rate": {

                "threshold":
                    MAX_FORBIDDEN_BEHAVIOR_VIOLATION_RATE,

                "actual": round(
                    forbidden_behavior_violation_rate,
                    1
                ),

                "passed":
                    forbidden_behavior_gate
            },

            "errors": {

                "threshold":
                    MAX_ERRORS,

                "actual":
                    errors,

                "passed":
                    errors_gate
            }
        }
    },

    # ---------------------------------------------------------
    # EVAL CASE RESULTS
    # ---------------------------------------------------------

    "results": eval_results
}

# =============================================================
# ЗАПИСЬ JSON
# =============================================================

with open(
        results_file,
        "w",
        encoding="utf-8"
) as file:
    json.dump(
        report,
        file,
        ensure_ascii=False,
        indent=2
    )

print()

print(
    f"Результаты сохранены: "
    f"{results_file}"
)

print(
    f"Лог сохранён: "
    f"{log_file_path}"
)
