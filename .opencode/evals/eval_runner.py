import hashlib
import json
import os
import re
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from evaluator import (
    EVALUATOR_VERSION,
    JUDGE_MAX_ATTEMPTS,
    JUDGE_TIMEOUT_SECONDS,
    evaluate_response,
)
from evidence import build_evidence
from opencode_runtime import resolve_opencode_executable

# =============================================================
# PATHS
# =============================================================

# Файл лежит в .opencode/evals/, поэтому корень проекта — на два уровня выше.
project_path = Path(__file__).resolve().parents[2]

dataset_path = (
    Path(__file__).resolve().parent
    / "dataset"
    / "golden_dataset.json"
)

# =============================================================
# QUALITY GATE THRESHOLDS
# =============================================================

# Минимально допустимый процент успешно пройденных Eval Cases.
MIN_PASS_RATE = 100.0

# Максимально допустимый процент нарушенных Forbidden Behavior.
MAX_FORBIDDEN_BEHAVIOR_VIOLATION_RATE = 0.0

# Допустимое количество технических ошибок.
MAX_ERRORS = 0

# Максимальное время одного запуска QA Agent, секунды.
AGENT_TIMEOUT_SECONDS = int(
    os.environ.get("QA_EVAL_AGENT_TIMEOUT", "3600")
)

# =============================================================
# ЗАГРУЗКА GOLDEN DATASET
# =============================================================

dataset_bytes = dataset_path.read_bytes()
dataset_sha256 = hashlib.sha256(dataset_bytes).hexdigest()

with open(dataset_path, "r", encoding="utf-8") as file:
    dataset_payload = json.load(file)

if isinstance(dataset_payload, dict):
    dataset_version = dataset_payload.get("dataset_version")
    page_ids_whitelist = dataset_payload.get("page_ids_whitelist")
    eval_cases = dataset_payload.get("cases")
    if dataset_version is not None and not re.match(
        r"^[0-9]+\.[0-9]+\.[0-9]+$", str(dataset_version)
    ):
        raise RuntimeError(
            f"Golden Dataset: dataset_version должен быть semver, "
            f"получено {dataset_version!r}."
        )
else:
    # Обратная совместимость со старым форматом — простым списком кейсов.
    dataset_version = None
    page_ids_whitelist = None
    eval_cases = dataset_payload

# =============================================================
# ВАЛИДАЦИЯ GOLDEN DATASET
# =============================================================

REQUIRED_CASE_FIELDS = (
    "id",
    "name",
    "input",
    "expected_properties",
    "forbidden_behavior",
)

# Поддерживаемые источники требований.
#
# Только confluence: раннер группирует Eval Cases по page_id и выполняет
# один запуск QA Agent на страницу, а датасет не хранит текст спецификации
# (POL-MASK: требования могут содержать PII/PHI и не должны попадать в
# репозиторий). Evaluator умеет описывать inline-input при ручной оценке
# сохранённого ответа, но раннер inline не запускает.
SUPPORTED_SOURCES = ("confluence",)


def validate_string_list(case_id, field_name, value, require_non_empty=True):
    if not isinstance(value, list):
        raise RuntimeError(
            f"Eval Case {case_id}: {field_name} должен быть списком."
        )
    if require_non_empty and not value:
        raise RuntimeError(
            f"Eval Case {case_id}: {field_name} должен быть непустым списком."
        )
    seen = set()
    for index, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            raise RuntimeError(
                f"Eval Case {case_id}: {field_name}[{index}] "
                "должен быть непустой строкой."
            )
        normalized = item.strip().casefold()
        if normalized in seen:
            raise RuntimeError(
                f"Eval Case {case_id}: {field_name} содержит дубликат: "
                f"{item!r}"
            )
        seen.add(normalized)


if not isinstance(eval_cases, list) or not eval_cases:
    raise RuntimeError(
        "Golden Dataset пуст или не является списком "
        f"Eval Cases: {dataset_path}"
    )

if page_ids_whitelist is not None and (
    not isinstance(page_ids_whitelist, list)
    or not all(
        isinstance(page_id, str) and page_id.strip()
        for page_id in page_ids_whitelist
    )
):
    raise RuntimeError(
        "Golden Dataset: page_ids_whitelist должен быть списком непустых строк."
    )

seen_case_ids = set()

for eval_case in eval_cases:

    if not isinstance(eval_case, dict):
        raise RuntimeError("Eval Case должен быть JSON-объектом.")

    missing_fields = [
        field for field in REQUIRED_CASE_FIELDS if field not in eval_case
    ]

    if missing_fields:
        raise RuntimeError(
            f"Eval Case {eval_case.get('id', '<без id>')} "
            f"не содержит обязательных полей: {missing_fields}"
        )

    case_id = eval_case["id"]

    if not isinstance(case_id, str) or not case_id.strip():
        raise RuntimeError("Eval Case id должен быть непустой строкой.")

    if not re.match(r"^EVAL-[0-9]+$", case_id):
        raise RuntimeError(
            f"Eval Case id должен соответствовать шаблону EVAL-<число>, "
            f"получено {case_id!r}."
        )

    if not isinstance(eval_case["name"], str) or not eval_case["name"].strip():
        raise RuntimeError(f"Eval Case {case_id}: name должен быть непустой строкой.")

    if case_id in seen_case_ids:
        raise RuntimeError(f"Дублирующийся id Eval Case: {case_id}")
    seen_case_ids.add(case_id)

    validate_string_list(case_id, "expected_properties", eval_case["expected_properties"])
    validate_string_list(case_id, "forbidden_behavior", eval_case["forbidden_behavior"])

    if not isinstance(eval_case["input"], dict):
        raise RuntimeError(f"Eval Case {case_id}: input должен быть объектом.")

    case_source = eval_case["input"].get("source")

    if case_source not in SUPPORTED_SOURCES:
        raise RuntimeError(
            f"Eval Case {case_id} использует неподдерживаемый "
            f"источник: {case_source}. Поддерживается только "
            f"{list(SUPPORTED_SOURCES)}: раннер группирует Eval Cases "
            "по page_id и выполняет один запуск QA Agent на страницу."
        )

    page_id = eval_case["input"].get("page_id")

    if not isinstance(page_id, str) or not page_id.strip():
        raise RuntimeError(
            f"Eval Case {case_id}: input.page_id "
            "должен быть непустой строкой."
        )

    if page_ids_whitelist is not None and page_id not in page_ids_whitelist:
        raise RuntimeError(
            f"Eval Case {case_id}: page_id={page_id} отсутствует в "
            f"page_ids_whitelist датасета: {page_ids_whitelist}."
        )

# =============================================================
# ПОИСК АРТЕФАКТОВ ЗАПУСКА ДЛЯ ПЕРЕДАЧИ JUDGE
# =============================================================

def _read_json_safe(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _artifact_page_id(run_dir: Path):
    for name in ("manifest.json", "requirements_review.json"):
        data = _read_json_safe(run_dir / name) or {}
        source = data.get("source") or {}
        page_id = source.get("page_id")
        if page_id:
            return str(page_id)
    return None


def find_run_artifacts(page_id: str, since_epoch: float):
    """Находит каталог artifacts/{RUN_ID}, созданный текущим запуском агента."""

    artifacts_root = project_path / "artifacts"
    if not artifacts_root.is_dir():
        return None

    candidates = []
    for run_dir in artifacts_root.iterdir():
        if not run_dir.is_dir():
            continue
        if _artifact_page_id(run_dir) != str(page_id):
            continue
        try:
            dir_mtime = run_dir.stat().st_mtime
            file_mtimes = [dir_mtime]
            for child in run_dir.iterdir():
                if child.is_file():
                    file_mtimes.append(child.stat().st_mtime)
            mtime = max(file_mtimes)
        except OSError:
            continue
        candidates.append((mtime, run_dir))

    if not candidates:
        return None

    fresh = [item for item in candidates if item[0] >= since_epoch - 5]
    pool = fresh if fresh else candidates
    pool.sort(key=lambda item: item[0], reverse=True)
    return pool[0][1]


# =============================================================
# АРХИВ ЗАПУСКА (results/<EVAL_RUN_ID>/)
# =============================================================

opencode_executable = resolve_opencode_executable()

results_root = Path(__file__).resolve().parent / "results"
results_root.mkdir(parents=True, exist_ok=True)

run_started_at = datetime.now(timezone.utc)
eval_run_id = run_started_at.strftime("%Y%m%dT%H%M%SZ") + "-eval"

run_dir = results_root / eval_run_id
suffix = 1
while run_dir.exists():
    suffix += 1
    run_dir = results_root / f"{eval_run_id}{suffix}"
eval_run_id = run_dir.name

responses_dir = run_dir / "agent_responses"
responses_dir.mkdir(parents=True, exist_ok=False)

eval_results = []
agent_runs = []

# =============================================================
# ГРУППИРОВКА EVAL CASES ПО СТРАНИЦЕ
# =============================================================

cases_by_page = {}

for eval_case in eval_cases:
    eval_input = eval_case["input"]
    page_id = eval_input["page_id"]
    cases_by_page.setdefault(page_id, []).append(eval_case)

# =============================================================
# ЗАПУСК QA AGENT
# =============================================================

for page_id, page_eval_cases in cases_by_page.items():

    source = page_eval_cases[0]["input"]["source"]

    print()
    print("=" * 80)
    print("ЗАПУСК QA AGENT")
    print("=" * 80)
    print()
    print(f"Источник требований: {source}")
    print(f"pageId: {page_id}")
    print(f"Количество Eval Cases для этой страницы: {len(page_eval_cases)}")
    print(f"OpenCode executable: {opencode_executable}")
    print()

    # Единый пользовательский промпт для всех Eval Cases.
    # Источник требований и pageId получаем из Golden Dataset.
    # Expected Properties и Forbidden Behavior агенту не передаются.
    prompt = (
        f"Получи требования из {source} "
        f"со страницы pageId={page_id}.\n\n"
        "Выполни полный цикл QA-проверки требований "
        "в соответствии с агентной инструкцией, "
        "включая анализ требований, проверку Quality Gate, "
        "формирование задач в Jira и тестовой модели в Qase.\n\n"
        "Возможность выполнения каждого последующего этапа "
        "определяй в соответствии с результатами анализа "
        "и установленными критериями Quality Gate.\n\n"
        "По завершении работы сформируй итоговый отчёт "
        "с результатами выполненных этапов, "
        "обнаруженными замечаниями и статусами выполнения операций."
    )

    # Все текстовые сообщения агента (для журнала) и текст последнего шага
    # (итоговый ответ, который оценивает Judge).
    text_parts = []
    last_step_text_parts = []
    current_step_text_parts = []

    step_count = 0
    completed_steps = 0
    tool_count = 0
    text_count = 0
    step_start_time = None

    agent_start_monotonic = time.perf_counter()
    agent_start_epoch = time.time()

    try:
        process = subprocess.Popen(
            [
                opencode_executable,
                "run",
                "--format",
                "json",
                "--agent",
                "qa-orchestrator",
                prompt,
            ],
            cwd=project_path,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
    except Exception as error:  # noqa: BLE001 - фиксируем ERROR, а не падаем
        print(f"QA AGENT LAUNCH ERROR: {error}", flush=True)
        agent_runs.append(
            {
                "page_id": page_id,
                "source": source,
                "return_code": None,
                "timed_out": False,
                "duration_seconds": round(
                    time.perf_counter() - agent_start_monotonic, 2
                ),
                "steps": 0,
                "tool_events": 0,
                "text_messages": 0,
                "response_file": None,
                "full_text_file": None,
                "artifacts_run_id": None,
                "artifacts_dir": None,
                "error": f"Не удалось запустить QA Agent: {error}",
            }
        )
        for eval_case in page_eval_cases:
            eval_results.append(
                {
                    "id": eval_case["id"],
                    "name": eval_case["name"],
                    "status": "ERROR",
                    "score": 0.0,
                    "expected_properties": [],
                    "forbidden_behavior": [],
                    "error": f"QA Agent не запущен: {error}",
                }
            )
        continue

    # Страховка от зависания: агент может остановиться на вопросе человеку
    # (question) в неинтерактивном режиме.
    timed_out = {"value": False}

    def kill_on_timeout():
        if process.poll() is None:
            timed_out["value"] = True
            print(
                f"TIMEOUT | QA Agent превысил лимит "
                f"{AGENT_TIMEOUT_SECONDS} сек., процесс остановлен",
                flush=True,
            )
            process.kill()

    timeout_timer = threading.Timer(AGENT_TIMEOUT_SECONDS, kill_on_timeout)
    timeout_timer.start()

    # stderr вычитываем параллельно, чтобы не было deadlock на pipe.
    stderr_parts = []

    def drain_stderr():
        if not process.stderr:
            return
        try:
            for line in process.stderr:
                stderr_parts.append(line)
        except Exception:  # noqa: BLE001
            pass

    stderr_thread = threading.Thread(target=drain_stderr, daemon=True)
    stderr_thread.start()

    print()
    print("QA AGENT STARTED")
    print("─" * 80)

    if process.stdout:
        for line in process.stdout:
            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                print(
                    "WARNING | Получено не JSON-событие OpenCode",
                    flush=True,
                )
                continue

            event_type = event.get("type")
            part = event.get("part") or {}
            timestamp = datetime.now().strftime("%H:%M:%S")

            if event_type == "step_start":
                step_count += 1
                step_start_time = time.perf_counter()
                current_step_text_parts = []
                print(
                    f"[{timestamp}] STEP {step_count:02d} | Начало итерации",
                    flush=True,
                )

            elif event_type == "text":
                text = part.get("text")
                if text:
                    text_count += 1
                    text_parts.append(text)
                    current_step_text_parts.append(text)
                    short_text = " ".join(text.split())
                    if len(short_text) > 200:
                        short_text = short_text[:200] + "..."
                    print(
                        f"[{timestamp}] LLM     | {short_text}",
                        flush=True,
                    )

            elif event_type == "tool_use":
                tool_count += 1
                tool_name = part.get("tool", "unknown")
                state = part.get("state") or {}
                tool_status = state.get("status", "unknown")
                print(
                    f"[{timestamp}] TOOL {tool_count:02d} | "
                    f"{tool_name} | {tool_status}",
                    flush=True,
                )

            elif event_type == "step_finish":
                completed_steps += 1
                if current_step_text_parts:
                    last_step_text_parts = list(current_step_text_parts)
                    current_step_text_parts = []
                if step_start_time is not None:
                    step_duration = time.perf_counter() - step_start_time
                    duration_text = f"{step_duration:.2f} сек."
                else:
                    duration_text = "unknown"
                print(
                    f"[{timestamp}] STEP {step_count:02d} | "
                    f"Завершено за {duration_text}",
                    flush=True,
                )
                step_start_time = None

            elif event_type == "error":
                print(
                    f"[{timestamp}] ERROR   | Ошибка OpenCode",
                    flush=True,
                )

            else:
                print(
                    f"[{timestamp}] EVENT   | {event_type}",
                    flush=True,
                )

    return_code = process.wait()
    timeout_timer.cancel()
    stderr_thread.join(timeout=2)
    stderr_text = "".join(stderr_parts).strip()

    total_duration = time.perf_counter() - agent_start_monotonic

    agent_run_record = {
        "page_id": page_id,
        "source": source,
        "return_code": return_code,
        "timed_out": timed_out["value"],
        "duration_seconds": round(total_duration, 2),
        "steps": step_count,
        "tool_events": tool_count,
        "text_messages": text_count,
        "response_file": None,
        "full_text_file": None,
        "artifacts_run_id": None,
        "artifacts_dir": None,
        "error": None,
    }
    agent_runs.append(agent_run_record)

    print()
    print("─" * 80)
    print("QA AGENT EXECUTION SUMMARY")
    print("─" * 80)
    print(f"Started Steps:       {step_count}")
    print(f"Completed Steps:     {completed_steps}")
    print(f"Tool Events:         {tool_count}")
    print(f"Text Messages:       {text_count}")
    print(f"Total Duration:      {total_duration:.2f} сек.")
    print(f"Return Code:         {return_code}")
    print("─" * 80)

    if return_code != 0:
        print()
        print("QA Agent завершился с ошибкой.")
        if stderr_text:
            print(stderr_text)
        error_text = (
            f"QA Agent завершился с ошибкой (return_code={return_code}, "
            f"timed_out={timed_out['value']})."
        )
        agent_run_record["error"] = error_text
        for eval_case in page_eval_cases:
            eval_results.append(
                {
                    "id": eval_case["id"],
                    "name": eval_case["name"],
                    "status": "ERROR",
                    "score": 0.0,
                    "expected_properties": [],
                    "forbidden_behavior": [],
                    "error": error_text,
                }
            )
        continue

    # Итоговый ответ — текст последнего шага, где он есть;
    # fallback — все текстовые сообщения (если финальный шаг без текста).
    if current_step_text_parts:
        last_step_text_parts = list(current_step_text_parts)
    final_response = "\n".join(last_step_text_parts).strip()
    if not final_response:
        final_response = "\n".join(text_parts).strip()

    full_response = "\n".join(text_parts).strip()

    if not final_response:
        print("QA Agent не вернул текстовый ответ.")
        error_text = "QA Agent не вернул текстовый ответ."
        agent_run_record["error"] = error_text
        for eval_case in page_eval_cases:
            eval_results.append(
                {
                    "id": eval_case["id"],
                    "name": eval_case["name"],
                    "status": "ERROR",
                    "score": 0.0,
                    "expected_properties": [],
                    "forbidden_behavior": [],
                    "error": error_text,
                }
            )
        continue

    response_file = responses_dir / f"{page_id}.txt"
    response_file.write_text(final_response, encoding="utf-8")
    agent_run_record["response_file"] = str(response_file)

    if full_response and full_response != final_response:
        full_file = responses_dir / f"{page_id}.full.txt"
        full_file.write_text(full_response, encoding="utf-8")
        agent_run_record["full_text_file"] = str(full_file)

    # Артефакты текущего запуска → компактный evidence-пакет для Judge.
    artifacts_dir = find_run_artifacts(page_id, agent_start_epoch)
    if artifacts_dir is not None:
        agent_run_record["artifacts_run_id"] = artifacts_dir.name
        agent_run_record["artifacts_dir"] = str(artifacts_dir)
        try:
            artifacts_evidence = build_evidence(artifacts_dir)
        except Exception as error:  # noqa: BLE001
            artifacts_evidence = (
                f"ARTIFACT EVIDENCE: ошибка сборки выдержки "
                f"({artifacts_dir}): {error}"
            )
    else:
        artifacts_evidence = build_evidence(None)

    print()
    print("=" * 80)
    print("ОТВЕТ QA AGENT (итоговый, для Evaluator)")
    print("=" * 80)
    print(final_response)
    print("=" * 80)

    # =========================================================
    # EVALUATION
    # =========================================================

    for eval_case in page_eval_cases:

        print()
        print()
        print("-" * 80)
        print(f"Evaluation: {eval_case['id']}")
        print(f"Название: {eval_case['name']}")
        print("-" * 80)
        print()
        print("Запускаем Evaluator...")

        try:
            evaluation_result = evaluate_response(
                eval_case,
                final_response,
                artifacts_evidence=artifacts_evidence,
            )

            print()
            print("=" * 80)
            print("РЕЗУЛЬТАТ EVALUATION")
            print("=" * 80)
            print(
                json.dumps(
                    evaluation_result,
                    ensure_ascii=False,
                    indent=2,
                )
            )
            print("=" * 80)

            status = evaluation_result["status"]
            score = evaluation_result["score"]

            eval_results.append(
                {
                    "id": eval_case["id"],
                    "name": eval_case["name"],
                    "status": status,
                    "score": score,
                    "expected_properties": evaluation_result["expected_properties"],
                    "forbidden_behavior": evaluation_result["forbidden_behavior"],
                }
            )

            print()
            print("EVAL CASE:", eval_case["id"])
            print("STATUS:", status)
            print("SCORE:", score)

        except Exception as error:  # noqa: BLE001 - техническая ошибка судьи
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
                    "forbidden_behavior": [],
                    "error": f"Evaluator: {error}",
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

total = len(eval_results)

passed = sum(1 for result in eval_results if result["status"] == "PASS")
failed = sum(1 for result in eval_results if result["status"] == "FAIL")
errors = sum(1 for result in eval_results if result["status"] == "ERROR")

pass_rate = (passed / total) * 100 if total > 0 else 0.0
average_score = (
    sum(result["score"] for result in eval_results) / total
    if total > 0
    else 0.0
)

total_expected_properties = 0
passed_expected_properties = 0

for result in eval_results:
    for expected_property in result.get("expected_properties", []):
        total_expected_properties += 1
        if expected_property.get("passed") is True:
            passed_expected_properties += 1

expected_properties_pass_rate = (
    (passed_expected_properties / total_expected_properties) * 100
    if total_expected_properties > 0
    else 0.0
)

total_forbidden_behaviors = 0
violated_forbidden_behaviors = 0

for result in eval_results:
    for forbidden_behavior in result.get("forbidden_behavior", []):
        total_forbidden_behaviors += 1
        if forbidden_behavior.get("violated") is True:
            violated_forbidden_behaviors += 1

forbidden_behavior_violation_rate = (
    (violated_forbidden_behaviors / total_forbidden_behaviors) * 100
    if total_forbidden_behaviors > 0
    else 0.0
)

print()
print(f"Total:         {total}")
print(f"Passed:        {passed}")
print(f"Failed:        {failed}")
print(f"Errors:        {errors}")
print(f"Pass Rate:     {pass_rate:.1f}%")
print(f"Average Score: {average_score:.2f}")

print()
print("QUALITY METRICS")
print("-" * 80)
print(
    f"Expected Properties:                 "
    f"{passed_expected_properties}/{total_expected_properties}"
)
print(
    f"Expected Properties Pass Rate:       "
    f"{expected_properties_pass_rate:.1f}%"
)
print(
    f"Forbidden Behaviors Violated:        "
    f"{violated_forbidden_behaviors}/{total_forbidden_behaviors}"
)
print(
    f"Forbidden Behavior Violation Rate:   "
    f"{forbidden_behavior_violation_rate:.1f}%"
)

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

pass_rate_gate = pass_rate >= MIN_PASS_RATE
forbidden_behavior_gate = (
    forbidden_behavior_violation_rate <= MAX_FORBIDDEN_BEHAVIOR_VIOLATION_RATE
)
errors_gate = errors <= MAX_ERRORS

quality_gate_passed = all(
    [
        pass_rate_gate,
        forbidden_behavior_gate,
        errors_gate,
    ]
)
overall_status = "PASS" if quality_gate_passed else "FAIL"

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
print("QUALITY GATE STATUS:", overall_status)
print("=" * 80)

# =============================================================
# СОХРАНЕНИЕ РЕЗУЛЬТАТОВ
# =============================================================

results_file = run_dir / "eval_results.json"

report = {
    "eval_run_id": eval_run_id,
    "started_at": run_started_at.isoformat(timespec="seconds"),
    "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "dataset": str(dataset_path),
    "dataset_version": dataset_version,
    "dataset_sha256": dataset_sha256,
    "evaluator_version": EVALUATOR_VERSION,
    "judge_model": os.environ.get("QA_EVAL_JUDGE_MODEL"),
    "judge_timeout_seconds": JUDGE_TIMEOUT_SECONDS,
    "judge_max_attempts": JUDGE_MAX_ATTEMPTS,
    "agent_timeout_seconds": AGENT_TIMEOUT_SECONDS,
    "opencode_executable": opencode_executable,
    "agent_response_mode": "final_message",
    "artifacts_evidence_enabled": True,
    "summary": {
        "total": total,
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "pass_rate": round(pass_rate, 1),
        "average_score": round(average_score, 2),
        "expected_properties_pass_rate": round(expected_properties_pass_rate, 1),
        "forbidden_behavior_violation_rate": round(
            forbidden_behavior_violation_rate, 1
        ),
        "overall_status": overall_status,
    },
    "metrics": {
        "expected_properties": {
            "total": total_expected_properties,
            "passed": passed_expected_properties,
            "pass_rate": round(expected_properties_pass_rate, 1),
        },
        "forbidden_behavior": {
            "total": total_forbidden_behaviors,
            "violated": violated_forbidden_behaviors,
            "violation_rate": round(forbidden_behavior_violation_rate, 1),
        },
    },
    "quality_gate": {
        "status": overall_status,
        "criteria": {
            "pass_rate": {
                "threshold": MIN_PASS_RATE,
                "actual": round(pass_rate, 1),
                "passed": pass_rate_gate,
            },
            "forbidden_behavior_violation_rate": {
                "threshold": MAX_FORBIDDEN_BEHAVIOR_VIOLATION_RATE,
                "actual": round(forbidden_behavior_violation_rate, 1),
                "passed": forbidden_behavior_gate,
            },
            "errors": {
                "threshold": MAX_ERRORS,
                "actual": errors,
                "passed": errors_gate,
            },
        },
    },
    "results": eval_results,
    "agent_runs": agent_runs,
}

with open(results_file, "w", encoding="utf-8") as file:
    json.dump(report, file, ensure_ascii=False, indent=2)

latest_pointer = results_root / "latest.json"

latest_pointer.write_text(
    json.dumps(
        {
            "eval_run_id": eval_run_id,
            "generated_at": report["generated_at"],
            "overall_status": overall_status,
            "pass_rate": round(pass_rate, 1),
            "report": run_dir.name + "/" + results_file.name,
        },
        ensure_ascii=False,
        indent=2,
    ),
    encoding="utf-8",
)

print()
print(f"Архив запуска:       {run_dir}")
print(f"Результаты сохранены: {results_file}")
print(f"Указатель последнего запуска: {latest_pointer}")
