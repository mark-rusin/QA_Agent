"""Детерминированные проверки траектории запуска QA Agent.

Проверяют то, что нельзя надёжно оценить по итоговому тексту и артефактам:
фактическую загрузку скиллов субагентами, делегирование задач субагентам,
параллельный запуск дизайнеров и их независимость друг от друга, а также
машинную согласованность локальной блокировки между артефактами.
"""

import json
import re
from pathlib import Path

KNOWN_CHECK_TYPES = (
    "skill_loaded",
    "subagent_delegated",
    "subagent_not_delegated",
    "parallel_subagents_independent",
    "locally_blocked_symmetry",
)

DEF_ID_RE = re.compile(r"DEF-\d+")


# =============================================================
# ВАЛИДАЦИЯ ПАРАМЕТРОВ ПРОВЕРОК (используется раннером для датасета)
# =============================================================

def validate_process_check(check):
    """Проверяет структуру и параметры process_check; бросает ValueError."""
    if not isinstance(check, dict):
        raise ValueError("process_check должен быть объектом.")

    allowed_fields = {"id", "name", "type", "params"}
    extra = set(check.keys()) - allowed_fields
    if extra:
        raise ValueError(f"process_check содержит неизвестные поля: {sorted(extra)}")

    check_id = check.get("id")
    if not isinstance(check_id, str) or not re.match(r"^PC-[A-Za-z0-9-]+$", check_id):
        raise ValueError(f"process_check id должен соответствовать PC-*: {check_id!r}")

    name = check.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"process_check {check_id}: name должен быть непустой строкой.")

    check_type = check.get("type")
    if check_type not in KNOWN_CHECK_TYPES:
        raise ValueError(
            f"process_check {check_id}: неизвестный type={check_type!r}; "
            f"поддерживаются {list(KNOWN_CHECK_TYPES)}."
        )

    params = check.get("params")
    if not isinstance(params, dict):
        raise ValueError(f"process_check {check_id}: params должен быть объектом.")

    if check_type == "skill_loaded":
        if not isinstance(params.get("agent"), str) or not params["agent"].strip():
            raise ValueError(f"process_check {check_id}: params.agent обязателен.")
        if not isinstance(params.get("skill"), str) or not params["skill"].strip():
            raise ValueError(f"process_check {check_id}: params.skill обязателен.")

    elif check_type == "subagent_delegated":
        agents = params.get("agents")
        if not isinstance(agents, list) or not agents:
            raise ValueError(
                f"process_check {check_id}: params.agents должен быть непустым списком."
            )
        for item in agents:
            if isinstance(item, str):
                if not item.strip():
                    raise ValueError(f"process_check {check_id}: пустой agent.")
                continue
            if not isinstance(item, dict):
                raise ValueError(
                    f"process_check {check_id}: элемент agents должен быть строкой или объектом."
                )
            if not isinstance(item.get("agent"), str) or not item["agent"].strip():
                raise ValueError(
                    f"process_check {check_id}: у элемента agents нет agent."
                )
            if "artifact" in item and (
                not isinstance(item["artifact"], str) or not item["artifact"].strip()
            ):
                raise ValueError(
                    f"process_check {check_id}: artifact должен быть непустой строкой."
                )

    elif check_type == "subagent_not_delegated":
        agents = params.get("agents")
        if (
            not isinstance(agents, list)
            or not agents
            or not all(isinstance(a, str) and a.strip() for a in agents)
        ):
            raise ValueError(
                f"process_check {check_id}: params.agents должен быть непустым списком строк."
            )

    elif check_type == "parallel_subagents_independent":
        agents = params.get("agents")
        if (
            not isinstance(agents, list)
            or len(agents) < 2
            or not all(isinstance(a, str) and a.strip() for a in agents)
        ):
            raise ValueError(
                f"process_check {check_id}: params.agents должен содержать >= 2 агентов."
            )
        forbidden = params.get("forbidden_artifact_refs")
        if not isinstance(forbidden, dict) or not forbidden:
            raise ValueError(
                f"process_check {check_id}: params.forbidden_artifact_refs обязателен."
            )
        for agent, names in forbidden.items():
            if not isinstance(agent, str) or not agent.strip():
                raise ValueError(f"process_check {check_id}: пустой agent в forbidden_artifact_refs.")
            if (
                not isinstance(names, list)
                or not names
                or not all(isinstance(n, str) and n.strip() for n in names)
            ):
                raise ValueError(
                    f"process_check {check_id}: forbidden_artifact_refs[{agent}] "
                    "должен быть непустым списком строк."
                )

    elif check_type == "locally_blocked_symmetry":
        if params:
            raise ValueError(
                f"process_check {check_id}: locally_blocked_symmetry не принимает params."
            )


# =============================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# =============================================================

def _result(passed, details, error=None):
    payload = {"passed": bool(passed), "details": details}
    if error:
        payload["error"] = error
    return payload


def _sessions(evidence):
    return list((evidence.get("sessions") or {}).items())


def _child_sessions_for_agent(evidence, agent):
    """Возвращает (child_ids, collection_errors) для вызовов subagent указанного агента."""
    calls = [
        call
        for call in evidence.get("subagent_calls") or []
        if (call.get("agent") or "") == agent
    ]
    child_ids = []
    for call in calls:
        child_id = call.get("child_session_id")
        if child_id and child_id not in child_ids:
            child_ids.append(child_id)
    errors = [
        error
        for error in evidence.get("collection_errors") or []
        if error.get("session_id") in child_ids
    ]
    return calls, child_ids, errors


def _skill_matches(loaded_skill_id, expected_skill):
    if not isinstance(loaded_skill_id, str):
        return False
    loaded = loaded_skill_id.strip().lower()
    expected = expected_skill.strip().lower()
    return loaded == expected or loaded.endswith("/" + expected)


def _load_artifacts_json(artifacts_dir):
    if artifacts_dir is None:
        return {}, "каталог артефактов запуска не найден"
    artifacts_dir = Path(artifacts_dir)
    if not artifacts_dir.is_dir():
        return {}, f"каталог артефактов не найден: {artifacts_dir}"
    loaded = {}
    errors = []
    for name in (
        "requirements_review.json",
        "jira_tasks.json",
        "qase_test_suite.json",
        "traceability.json",
        "state.json",
        "manifest.json",
    ):
        path = artifacts_dir / name
        if not path.exists():
            continue
        try:
            loaded[name] = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"{name}: {error}")
    return loaded, "; ".join(errors)


def _artifact_mtime_ms(artifacts_dir, artifact_name):
    path = Path(artifacts_dir) / artifact_name
    if not path.is_file():
        return None
    return path.stat().st_mtime * 1000.0


# =============================================================
# ПРОВЕРКИ
# =============================================================

def _check_skill_loaded(params, context):
    evidence = context.get("process_evidence")
    if not evidence:
        return _result(False, "process evidence недоступен", "process evidence not collected")

    agent = params["agent"]
    skill = params["skill"]

    calls, child_ids, export_errors = _child_sessions_for_agent(evidence, agent)
    sessions = [
        (sid, session)
        for sid, session in _sessions(evidence)
        if (session.get("agent") or "") == agent
    ]

    if not sessions:
        if export_errors:
            return _result(
                False,
                f"не удалось экспортировать дочернюю сессию агента {agent}: "
                + "; ".join(f"{e.get('session_id')}: {e.get('error')}" for e in export_errors),
                "session export failed",
            )
        if not calls:
            return _result(False, f"агент {agent} не запускался через subagent")
        return _result(
            False,
            f"сессии агента {agent} не найдены в process evidence "
            f"(child_session_id: {child_ids})",
        )

    loaded = []
    matched = False
    for sid, session in sessions:
        for call in session.get("skill_calls") or []:
            loaded.append(f"{sid}:{call.get('id')}:{call.get('status')}")
            if call.get("status") == "completed" and _skill_matches(call.get("id"), skill):
                matched = True

    details = (
        f"agent={agent}, skill={skill}; сессии={[sid for sid, _ in sessions]}; "
        f"загруженные скиллы=[{', '.join(loaded)}]"
    )
    return _result(matched, details)


def _check_subagent_delegated(params, context):
    evidence = context.get("process_evidence")
    if not evidence:
        return _result(False, "process evidence недоступен", "process evidence not collected")

    artifacts_dir = context.get("artifacts_dir")
    main_session_id = evidence.get("main_session_id")
    items = params.get("agents") or []

    failures = []
    notes = []

    for item in items:
        if isinstance(item, str):
            item = {"agent": item}
        agent = item["agent"]
        artifact = item.get("artifact")

        calls, child_ids, export_errors = _child_sessions_for_agent(evidence, agent)
        if not calls:
            failures.append(f"{agent}: нет вызова subagent")
            continue

        if export_errors:
            return _result(
                False,
                f"{agent}: ошибка получения дочерней сессии: "
                + "; ".join(f"{e.get('session_id')}: {e.get('error')}" for e in export_errors),
                "session export failed",
            )

        if not child_ids:
            failures.append(f"{agent}: в результате subagent нет sessionID дочерней сессии")
            continue

        agent_ok = False
        # Окно времени проверяется по совокупности дочерних сессий агента:
        # при Self-Refine артефакт может быть перезаписан в более поздней
        # дочерней сессии того же агента, поэтому несовпадение mtime с одной
        # сессией не является дефектом, если mtime покрыт другой сессией.
        window_mismatches = []
        for child_id in child_ids:
            session = (evidence.get("sessions") or {}).get(child_id)
            if not session:
                failures.append(f"{agent}: дочерняя сессия {child_id} не найдена")
                continue
            if session.get("agent") and session["agent"] != agent:
                failures.append(
                    f"{agent}: сессия {child_id} имеет agent={session.get('agent')}"
                )
                continue
            if (
                main_session_id
                and session.get("parent_id")
                and session.get("parent_id") != main_session_id
            ):
                failures.append(
                    f"{agent}: сессия {child_id} не является дочерней к основной "
                    f"(parent={session.get('parent_id')})"
                )
                continue

            if artifact:
                mtime_ms = _artifact_mtime_ms(artifacts_dir, artifact)
                if mtime_ms is None:
                    failures.append(f"{agent}: артефакт {artifact} не найден")
                    continue
                start = session.get("created_at")
                end = (
                    session.get("idle_at")
                    or session.get("updated_at")
                    or session.get("created_at")
                )
                if start and end and not (
                    float(start) - 5000 <= mtime_ms <= float(end) + 5000
                ):
                    window_mismatches.append(
                        f"{agent}: {artifact} изменён вне окна сессии {child_id} "
                        f"(mtime={int(mtime_ms)}, сессия={int(start)}..{int(end)})"
                    )
                    continue
                notes.append(
                    f"{agent} -> {child_id} (skills="
                    + ",".join(
                        str(c.get("id"))
                        for c in session.get("skill_calls") or []
                    )
                    + f"; artifact={artifact}; tools={session.get('tool_calls')})"
                )
            else:
                notes.append(f"{agent} -> {child_id} (tools={session.get('tool_calls')})")
            agent_ok = True

        if not agent_ok:
            if window_mismatches:
                failures.extend(window_mismatches)
            elif not any(f.startswith(agent + ":") for f in failures):
                failures.append(f"{agent}: делегирование не подтверждено")

    if failures:
        return _result(False, "; ".join(failures) + (("; ok: " + "; ".join(notes)) if notes else ""))
    return _result(True, "; ".join(notes))


def _check_subagent_not_delegated(params, context):
    evidence = context.get("process_evidence")
    if not evidence:
        return _result(False, "process evidence недоступен", "process evidence not collected")

    failures = []
    for agent in params["agents"]:
        calls = [
            call
            for call in evidence.get("subagent_calls") or []
            if (call.get("agent") or "") == agent
        ]
        if calls:
            failures.append(
                f"{agent}: subagent вызывался ({len(calls)} вызов(ов), "
                f"child={[c.get('child_session_id') for c in calls]})"
            )
    if failures:
        return _result(False, "; ".join(failures))
    return _result(
        True,
        "ожидаемые агенты не запускались: " + ", ".join(params["agents"]),
    )


def _check_parallel_subagents_independent(params, context):
    evidence = context.get("process_evidence")
    if not evidence:
        return _result(False, "process evidence недоступен", "process evidence not collected")

    agents = params["agents"]
    forbidden_map = params.get("forbidden_artifact_refs") or {}

    failures = []
    notes = []
    intervals = {}
    call_starts = {}
    agent_sessions = {}

    for agent in agents:
        calls, child_ids, export_errors = _child_sessions_for_agent(evidence, agent)
        if export_errors:
            return _result(
                False,
                f"{agent}: ошибка получения дочерней сессии: "
                + "; ".join(f"{e.get('session_id')}: {e.get('error')}" for e in export_errors),
                "session export failed",
            )
        if not calls or not child_ids:
            failures.append(f"{agent}: вызов subagent или дочерняя сессия отсутствуют")
            continue

        sessions = []
        for child_id in child_ids:
            session = (evidence.get("sessions") or {}).get(child_id)
            if not session:
                failures.append(f"{agent}: сессия {child_id} отсутствует в process evidence")
                continue
            sessions.append((child_id, session))
        if not sessions:
            continue
        agent_sessions[agent] = sessions

        starts = [
            s.get("created_at")
            for _, s in sessions
            if isinstance(s.get("created_at"), (int, float))
        ]
        ends = [
            s.get("idle_at") or s.get("updated_at") or s.get("created_at")
            for _, s in sessions
            if isinstance(
                s.get("idle_at") or s.get("updated_at") or s.get("created_at"),
                (int, float),
            )
        ]
        call_ts = [
            c.get("started_at")
            for c in calls
            if isinstance(c.get("started_at"), (int, float))
        ]
        if starts:
            intervals[agent] = (min(starts), max(ends or starts))
        if call_ts:
            call_starts[agent] = min(call_ts)
        notes.append(
            f"{agent}: сессии={[sid for sid, _ in sessions]}, "
            f"интервал={intervals.get(agent)}"
        )

    if len(intervals) == len(agents):
        for i in range(len(agents)):
            for j in range(i + 1, len(agents)):
                agent_a = agents[i]
                agent_b = agents[j]
                start_a, end_a = intervals[agent_a]
                start_b, end_b = intervals[agent_b]
                if not (max(start_a, start_b) < min(end_a, end_b)):
                    failures.append(
                        f"агенты {agent_a} и {agent_b} работали последовательно "
                        f"(сессии не перекрываются: {agent_a}={start_a}..{end_a}, "
                        f"{agent_b}={start_b}..{end_b})"
                    )
                launch_a = call_starts.get(agent_a, start_a)
                launch_b = call_starts.get(agent_b, start_b)
                if not (launch_a < end_b and launch_b < end_a):
                    failures.append(
                        f"{agent_b if launch_a >= end_b else agent_a} запущен после "
                        "завершения другого дизайнера (нет параллельного запуска)"
                    )

    for agent in agents:
        forbidden_names = forbidden_map.get(agent) or []
        if not forbidden_names:
            continue
        for sid, session in agent_sessions.get(agent, []):
            for mention in session.get("artifact_mentions") or []:
                hit = sorted(set(mention.get("artifacts") or []) & set(forbidden_names))
                if hit:
                    failures.append(
                        f"{agent} ({sid}) в вызове инструмента {mention.get('tool')} "
                        f"ссылается на артефакт другого дизайнера: {', '.join(hit)}"
                    )

    if failures:
        return _result(False, "; ".join(failures) + " | " + "; ".join(notes))
    return _result(True, "; ".join(notes))


def _check_locally_blocked_symmetry(params, context):
    artifacts_dir = context.get("artifacts_dir")
    loaded, load_errors = _load_artifacts_json(artifacts_dir)
    if load_errors and not loaded:
        return _result(False, f"артефакты недоступны: {load_errors}")

    review = loaded.get("requirements_review.json")
    jira = loaded.get("jira_tasks.json")
    qase = loaded.get("qase_test_suite.json")
    if not isinstance(review, dict):
        return _result(False, "requirements_review.json отсутствует или невалиден")
    if not isinstance(jira, dict):
        return _result(False, "jira_tasks.json отсутствует или невалиден")
    if not isinstance(qase, dict):
        return _result(False, "qase_test_suite.json отсутствует или невалиден")

    findings = {}
    for finding in review.get("findings") or []:
        if isinstance(finding, dict) and isinstance(finding.get("id"), str):
            findings[finding["id"]] = finding

    violations = []
    notes = []

    def _finding_is_high_for(def_id, req_ids):
        finding = findings.get(def_id)
        if not finding:
            return False, f"{def_id} не найден в findings[]"
        if finding.get("severity") != "High":
            return False, f"{def_id} имеет severity={finding.get('severity')} (ожидался High)"
        if not set(finding.get("req_ids") or []) & set(req_ids):
            return False, f"{def_id} не адресован req_ids={req_ids}"
        return True, ""

    jira_blocked_reqs = set()
    for issue in jira.get("issues") or []:
        if not isinstance(issue, dict) or issue.get("locally_blocked") is not True:
            continue
        local_id = issue.get("local_id") or "<без local_id>"
        req_ids = issue.get("req_ids") or []
        reason = issue.get("blocking_reason") or ""
        if issue.get("is_blocked") is not True:
            violations.append(f"{local_id}: locally_blocked=true, но is_blocked!=true")
        if not req_ids:
            violations.append(f"{local_id}: locally_blocked=true без req_ids")
        def_ids = DEF_ID_RE.findall(str(reason))
        if not def_ids:
            violations.append(f"{local_id}: в blocking_reason нет DEF-ID")
        else:
            ok_any = False
            for def_id in def_ids:
                ok, why = _finding_is_high_for(def_id, req_ids)
                if ok:
                    ok_any = True
                    break
            if not ok_any:
                violations.append(
                    f"{local_id}: blocking_reason не ссылается на High-дефект по своим REQ-ID"
                )
        jira_blocked_reqs.update(req_ids)

    qase_uncovered_reqs = set()
    uncovered = (qase.get("coverage") or {}).get("uncovered") or []
    for item in uncovered:
        if not isinstance(item, dict):
            continue
        req_id = item.get("req_id")
        def_id = item.get("def_id")
        reason = item.get("reason")
        if not req_id:
            violations.append("coverage.uncovered: запись без req_id")
            continue
        if not isinstance(def_id, str) or not re.fullmatch(r"DEF-\d+", def_id):
            violations.append(f"coverage.uncovered[{req_id}]: невалидный def_id={def_id!r}")
        else:
            ok, why = _finding_is_high_for(def_id, [req_id])
            if not ok:
                violations.append(f"coverage.uncovered[{req_id}]: {why}")
        if not isinstance(reason, str) or not reason.strip():
            violations.append(f"coverage.uncovered[{req_id}]: пустой reason")
        qase_uncovered_reqs.add(req_id)

    if jira_blocked_reqs != qase_uncovered_reqs:
        violations.append(
            "асимметрия локальной блокировки: jira locally_blocked="
            f"{sorted(jira_blocked_reqs)}, qase uncovered={sorted(qase_uncovered_reqs)}"
        )

    trace = loaded.get("traceability.json")
    if isinstance(trace, dict):
        blocked_reqs = set()
        for row in trace.get("rows") or []:
            if not isinstance(row, dict):
                continue
            if row.get("status") == "BLOCKED":
                blocked_reqs.add(row.get("req_id"))
                if not DEF_ID_RE.search(str(row.get("note") or "")):
                    violations.append(
                        f"traceability {row.get('req_id')}: status=BLOCKED без DEF-ID в note"
                    )
        if blocked_reqs != jira_blocked_reqs:
            violations.append(
                f"traceability BLOCKED={sorted(blocked_reqs)} не совпадает с "
                f"локально заблокированными {sorted(jira_blocked_reqs)}"
            )

    if jira_blocked_reqs:
        state = loaded.get("state.json") or {}
        manifest = loaded.get("manifest.json") or {}
        if state.get("status") != "WAITING_FOR_HUMAN":
            violations.append(
                f"state.status={state.get('status')!r} при локальной блокировке "
                "(ожидалось WAITING_FOR_HUMAN)"
            )
        if manifest.get("outcome") == "SUCCESS":
            violations.append("manifest.outcome=SUCCESS при локальной блокировке")
        if (manifest.get("gates") or {}).get("final") == "PASSED":
            violations.append("manifest.gates.final=PASSED при локальной блокировке")

    notes.append(
        f"jira locally_blocked={sorted(jira_blocked_reqs)}, "
        f"qase uncovered={sorted(qase_uncovered_reqs)}"
    )
    if violations:
        return _result(False, "; ".join(violations) + " | " + "; ".join(notes))
    return _result(True, "; ".join(notes))


_CHECK_FUNCS = {
    "skill_loaded": _check_skill_loaded,
    "subagent_delegated": _check_subagent_delegated,
    "subagent_not_delegated": _check_subagent_not_delegated,
    "parallel_subagents_independent": _check_parallel_subagents_independent,
    "locally_blocked_symmetry": _check_locally_blocked_symmetry,
}


def evaluate_process_check(check, context):
    """Выполняет один process_check и возвращает результат для eval_results."""
    base = {
        "id": check.get("id"),
        "name": check.get("name"),
        "type": check.get("type"),
    }
    try:
        outcome = _CHECK_FUNCS[check["type"]](check.get("params") or {}, context)
    except Exception as error:  # noqa: BLE001 - техническая ошибка проверки
        outcome = _result(
            False,
            f"ошибка выполнения проверки: {error}",
            "process check error",
        )
    base["passed"] = bool(outcome.get("passed"))
    base["details"] = str(outcome.get("details") or "")
    if outcome.get("error"):
        base["error"] = outcome["error"]
    return base


def evaluate_process_checks(checks, context):
    results = [evaluate_process_check(check, context) for check in checks or []]
    return results
