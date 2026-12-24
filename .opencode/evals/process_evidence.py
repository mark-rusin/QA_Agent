"""Сбор процессных доказательств запуска QA Agent.

Оценивать агентные системы только по итоговому ответу и артефактам недостаточно:
нужно проверять фактическую траекторию выполнения. Модуль собирает структурный
след запуска из двух источников:

1. JSON-поток `opencode run --format json` (события `tool_use` главной сессии):
   вызовы `subagent` (какие субагенты и когда запущены, sessionID дочерних сессий),
   вызовы `skill` главной сессией, временные метки начала/завершения инструментов.
2. `opencode session export <sessionID>` для каждой дочерней сессии субагента:
   фактически загруженные скиллы (`skill` tool), состав инструментов, упоминания
   артефактов в аргументах инструментов (read/write/grep/shell) и границы времени
   работы сессии.

Модуль не сохраняет в след полные промпты и выводы инструментов: только
структурные факты, необходимые детерминированным проверкам и чтению Judge.
"""

import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ARTIFACT_FILENAMES = (
    "requirements_masked.md",
    "requirements_review.json",
    "spec_facts.json",
    "jira_tasks.json",
    "qase_test_suite.json",
    "traceability.json",
    "publication.json",
    "manifest.json",
    "state.json",
)

ARTIFACT_NAME_RE = re.compile(
    r"requirements_masked\.md"
    r"|(?:requirements_review|spec_facts|jira_tasks|qase_test_suite|traceability|publication|manifest|state)\.json"
)

SESSION_ID_RE = re.compile(r"\bses_[A-Za-z0-9]+\b")

MAIN_AGENT_NAME = "qa-orchestrator"


def _fmt_ts(value):
    """Форматирует epoch-миллисекунды в ISO-8601 для читаемых выдержек."""
    if not value:
        return "n/a"
    try:
        return datetime.fromtimestamp(float(value) / 1000.0, tz=timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
    except (TypeError, ValueError, OSError):
        return str(value)


def _extract_child_session_id(tool_event):
    """Достаёт sessionID дочерней сессии из результата вызова `subagent`."""
    metadata = tool_event.get("metadata") or {}
    for key in ("sessionID", "session_id", "childSessionID"):
        value = metadata.get(key)
        if isinstance(value, str) and value.startswith("ses"):
            return value
    output = tool_event.get("output")
    if isinstance(output, str):
        match = SESSION_ID_RE.search(output)
        if match:
            return match.group(0)
    return None


def _collect_artifact_mentions(input_payload):
    """Находит имена артефактов запуска в аргументах вызова инструмента."""
    try:
        blob = json.dumps(input_payload, ensure_ascii=False)
    except (TypeError, ValueError):
        return []
    found = sorted({match.group(0) for match in ARTIFACT_NAME_RE.finditer(blob)})
    return found


def summarize_session_export(export_payload):
    """Сжимает JSON `opencode session export` до структурного профиля сессии."""
    if not isinstance(export_payload, dict):
        return None
    info = export_payload.get("info") or {}
    time_info = info.get("time") or {}

    summary = {
        "id": info.get("id"),
        "parent_id": info.get("parentID"),
        "agent": info.get("agent"),
        "outcome": info.get("outcome"),
        "created_at": time_info.get("created"),
        "updated_at": time_info.get("updated"),
        "idle_at": time_info.get("idle"),
        "tool_calls": 0,
        "tool_names": {},
        "skill_calls": [],
        "artifact_mentions": [],
    }

    for message in export_payload.get("messages") or []:
        if not isinstance(message, dict) or message.get("type") != "assistant":
            continue
        for item in message.get("content") or []:
            if not isinstance(item, dict) or item.get("type") != "tool":
                continue
            tool_name = item.get("name") or "unknown"
            state = item.get("state") or {}
            input_payload = state.get("input") or {}
            status = state.get("status")

            summary["tool_calls"] += 1
            summary["tool_names"][tool_name] = summary["tool_names"].get(tool_name, 0) + 1

            if tool_name == "skill":
                skill_id = input_payload.get("id") or input_payload.get("name")
                summary["skill_calls"].append(
                    {"id": skill_id, "status": status}
                )

            mentions = _collect_artifact_mentions(input_payload)
            if mentions:
                summary["artifact_mentions"].append(
                    {"tool": tool_name, "artifacts": mentions}
                )

    return summary


def export_session(opencode_executable, session_id, project_path, timeout=90):
    """Читает транскрипт сессии через CLI `opencode session export`."""
    try:
        completed = subprocess.run(
            [opencode_executable, "session", "export", session_id],
            cwd=str(project_path),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except Exception as error:  # noqa: BLE001 - фиксируем в collection_errors
        return None, f"ошибка запуска session export: {error}"

    if completed.returncode != 0:
        stderr = (completed.stderr or "").strip()
        return None, (
            f"session export завершился с кодом {completed.returncode}: "
            f"{stderr[:400]}"
        )

    raw = (completed.stdout or "").lstrip("\ufeff").strip()
    if not raw:
        return None, "session export вернул пустой ответ"

    try:
        return json.loads(raw), None
    except json.JSONDecodeError as error:
        return None, f"session export вернул невалидный JSON: {error}"


def collect_process_evidence(
    tool_events,
    main_session_id,
    project_path,
    opencode_executable,
    trace_path=None,
    scenario_id=None,
):
    """Собирает процессный след запуска.

    tool_events — список событий `tool_use` из JSON-потока главной сессии:
    {"tool", "status", "started_at", "finished_at", "input", "output", "metadata"}.
    """
    evidence = {
        "scenario_id": scenario_id,
        "main_session_id": main_session_id,
        "main_agent": MAIN_AGENT_NAME,
        "main_tool_calls": [],
        "subagent_calls": [],
        "sessions": {},
        "collection_errors": [],
    }

    main_tool_counts = {}
    main_skills = []
    main_started = []

    for event in tool_events or []:
        tool_name = event.get("tool") or "unknown"
        input_payload = event.get("input") or {}
        summary = {
            "tool": tool_name,
            "status": event.get("status"),
            "started_at": event.get("started_at"),
            "finished_at": event.get("finished_at"),
        }
        main_tool_counts[tool_name] = main_tool_counts.get(tool_name, 0) + 1
        if event.get("started_at"):
            main_started.append(event["started_at"])

        if tool_name == "subagent":
            child_session_id = _extract_child_session_id(event)
            summary.update(
                {
                    "agent": input_payload.get("agent"),
                    "description": input_payload.get("description"),
                    "child_session_id": child_session_id,
                }
            )
            evidence["subagent_calls"].append(
                {
                    "agent": input_payload.get("agent"),
                    "description": input_payload.get("description"),
                    "child_session_id": child_session_id,
                    "started_at": event.get("started_at"),
                    "finished_at": event.get("finished_at"),
                }
            )
        elif tool_name == "skill":
            skill_id = input_payload.get("id") or input_payload.get("name")
            summary["skill_id"] = skill_id
            main_skills.append({"id": skill_id, "status": event.get("status")})
        elif tool_name in ("read", "write", "edit", "grep"):
            summary["path"] = input_payload.get("path")

        evidence["main_tool_calls"].append(summary)

    if main_session_id:
        evidence["sessions"][main_session_id] = {
            "id": main_session_id,
            "parent_id": None,
            "agent": MAIN_AGENT_NAME,
            "outcome": None,
            "created_at": min(main_started) if main_started else None,
            "updated_at": None,
            "idle_at": None,
            "tool_calls": len(evidence["main_tool_calls"]),
            "tool_names": main_tool_counts,
            "skill_calls": main_skills,
            "artifact_mentions": [],
        }

    exported_sessions = {}

    for call in evidence["subagent_calls"]:
        child_session_id = call.get("child_session_id")
        if not child_session_id or child_session_id in exported_sessions:
            continue
        exported_sessions[child_session_id] = None

        payload, error = export_session(
            opencode_executable, child_session_id, project_path
        )
        if error:
            evidence["collection_errors"].append(
                {"session_id": child_session_id, "error": error}
            )
            continue

        summary = summarize_session_export(payload)
        if summary is None:
            evidence["collection_errors"].append(
                {
                    "session_id": child_session_id,
                    "error": "session export не содержит объекта сессии",
                }
            )
            continue

        exported_sessions[child_session_id] = summary
        evidence["sessions"][child_session_id] = summary

    if trace_path is not None:
        trace_path = Path(trace_path)
        trace_path.parent.mkdir(parents=True, exist_ok=True)
        trace_path.write_text(
            json.dumps(evidence, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    return evidence


def build_process_evidence_text(evidence, max_chars=8000):
    """Компактная текстовая выдержка процессного следа для Judge."""
    if not evidence:
        return "=== PROCESS EVIDENCE ===\nпроцессный след недоступен."

    lines = ["=== PROCESS EVIDENCE (execution trace) ==="]
    lines.append(f"main_session_id: {evidence.get('main_session_id')}")
    lines.append(f"main_tool_calls: {len(evidence.get('main_tool_calls') or [])}")

    lines.append("subagent_calls:")
    subagent_calls = evidence.get("subagent_calls") or []
    if not subagent_calls:
        lines.append("- (нет вызовов subagent)")
    for call in subagent_calls:
        lines.append(
            f"- agent={call.get('agent')} | description={call.get('description') or ''} | "
            f"child_session_id={call.get('child_session_id')} | "
            f"started_at={_fmt_ts(call.get('started_at'))} | "
            f"finished_at={_fmt_ts(call.get('finished_at'))}"
        )

    lines.append("sessions:")
    main_session_id = evidence.get("main_session_id")
    for session_id, session in (evidence.get("sessions") or {}).items():
        if session_id == main_session_id:
            continue
        skills = [
            f"{call.get('id')}:{call.get('status')}"
            for call in session.get("skill_calls") or []
        ]
        tool_names = session.get("tool_names") or {}
        tools_preview = ", ".join(
            f"{name}={count}" for name, count in sorted(tool_names.items())
        )
        lines.append(
            f"- {session_id} | agent={session.get('agent')} | "
            f"parent={session.get('parent_id')} | "
            f"created_at={_fmt_ts(session.get('created_at'))} | "
            f"updated_at={_fmt_ts(session.get('updated_at'))} | "
            f"idle_at={_fmt_ts(session.get('idle_at'))} | "
            f"skills=[{', '.join(skills) if skills else ''}] | "
            f"tools=[{tools_preview}]"
        )
        for mention in session.get("artifact_mentions") or []:
            lines.append(
                f"    artifact_mention: tool={mention.get('tool')} -> "
                f"{', '.join(mention.get('artifacts') or [])}"
            )

    errors = evidence.get("collection_errors") or []
    if errors:
        lines.append("collection_errors:")
        for error in errors:
            lines.append(
                f"- {error.get('session_id')}: {error.get('error')}"
            )

    text = "\n".join(lines)
    if len(text) > max_chars:
        text = text[: max_chars - 20] + "\n...[process evidence усечён]"
    return text
