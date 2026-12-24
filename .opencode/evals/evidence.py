"""Сбор компактного доказательного пакета из артефактов запуска QA Agent.

LLM-as-a-Judge не видит файлы запуска: он получает только текст ответа агента.
Многие Expected Property проверяют содержимое артефактов (категории дефектов,
адресаты вопросов, трассировку, атомарность кейсов, маскирование). Модуль собирает
из JSON/MD артефактов сжатую, но полную выдержку и передаёт её судье вместе с ответом.

В пакет также входят входные материалы запуска:
- requirements_masked.md (маскированные требования + журнал маскирования) —
  чтобы судья мог сверить утверждения агента о спецификации с самой спецификацией;
- spec_facts.json (факты и их состояния FOUND/NOT_SPECIFIED/CONTRADICTION) —
  чтобы проверять свойства про незаданные значения и границы.
"""

import json
from pathlib import Path

DEFAULT_MAX_CHARS = 120_000


def _truncate(value, limit: int) -> str:
    text = "" if value is None else str(value)
    text = " ".join(text.split())
    if len(text) > limit:
        return text[: limit - 3] + "..."
    return text


def _clip_text(value, limit: int) -> str:
    """Усечение многострочного текста с сохранением структуры (для markdown)."""
    text = "" if value is None else str(value)
    if len(text) > limit:
        return text[: limit - 20] + "\n...[текст усечён]"
    return text


def _load_json(path: Path):
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return {"_read_error": str(error)}


def _push(lines, text, section_cap):
    if text:
        lines.append(text)
    joined = "\n".join(lines)
    if len(joined) > section_cap:
        return joined[:section_cap] + "\n...[секция усечена]"
    return joined


def build_evidence(
    run_dir,
    max_chars: int = DEFAULT_MAX_CHARS,
    process_evidence_text=None,
) -> str:
    """Возвращает текстовый evidence-блок для LLM-as-a-Judge."""

    process_section = (
        str(process_evidence_text).strip()
        if process_evidence_text
        else None
    )

    def _with_process(text):
        if process_section:
            return f"{text}\n\n{process_section}"
        return text

    if run_dir is None:
        return _with_process(
            "ARTIFACT EVIDENCE: артефакты запуска не найдены."
        )

    run_dir = Path(run_dir)
    if not run_dir.is_dir():
        return _with_process(
            f"ARTIFACT EVIDENCE: каталог артефактов не найден: {run_dir}."
        )

    sections = []

    manifest = _load_json(run_dir / "manifest.json") or {}
    state = _load_json(run_dir / "state.json") or {}
    spec_facts = _load_json(run_dir / "spec_facts.json")
    review = _load_json(run_dir / "requirements_review.json")
    jira = _load_json(run_dir / "jira_tasks.json")
    qase = _load_json(run_dir / "qase_test_suite.json")
    trace = _load_json(run_dir / "traceability.json")
    publication = _load_json(run_dir / "publication.json")

    # ------------------------------------------------------------------
    # RUN METADATA
    # ------------------------------------------------------------------
    meta = []
    meta.append(f"run_dir: {run_dir}")
    meta.append(f"run_id: {manifest.get('run_id') or state.get('run_id')}")
    source = manifest.get("source") or {}
    meta.append(
        "source: "
        + json.dumps(
            {
                "type": source.get("type"),
                "page_id": source.get("page_id"),
                "url": source.get("url"),
            },
            ensure_ascii=False,
        )
    )
    meta.append(
        "manifest.gates: "
        + json.dumps(manifest.get("gates", {}), ensure_ascii=False)
    )
    meta.append(f"manifest.outcome: {manifest.get('outcome')}")
    meta.append(f"manifest.outcome_reason: {manifest.get('outcome_reason')}")
    meta.append(
        "manifest.counts: "
        + json.dumps(manifest.get("counts", {}), ensure_ascii=False)
    )
    meta.append(
        "state: "
        + json.dumps(
            {
                "status": state.get("status"),
                "outcome": state.get("outcome"),
                "current_step": state.get("current_step"),
                "quality_gate_1": state.get("quality_gate_1"),
                "quality_gate_2": state.get("quality_gate_2"),
                "final_gate": state.get("final_gate"),
                "self_refine_attempts": state.get("self_refine_attempts"),
                "open_questions": state.get("open_questions"),
            },
            ensure_ascii=False,
        )
    )
    meta.append(
        "artifacts_present: "
        + ", ".join(
            name
            for name in (
                "manifest.json",
                "state.json",
                "requirements_masked.md",
                "spec_facts.json",
                "requirements_review.json",
                "jira_tasks.json",
                "qase_test_suite.json",
                "traceability.json",
                "publication.json",
            )
            if (run_dir / name).exists()
        )
    )
    sections.append("=== RUN METADATA ===\n" + "\n".join(meta))

    # ------------------------------------------------------------------
    # SPEC FACTS
    # ------------------------------------------------------------------
    if spec_facts is None:
        sections.append("=== SPEC_FACTS ===\nspec_facts.json отсутствует.")
    elif "_read_error" in spec_facts:
        sections.append(
            "=== SPEC_FACTS ===\nОшибка чтения: " + spec_facts["_read_error"]
        )
    else:
        lines = ["=== SPEC_FACTS (spec_facts.json) ==="]
        facts = spec_facts.get("facts", [])
        state_counts = {}
        for fact in facts:
            state_name = fact.get("state")
            state_counts[state_name] = state_counts.get(state_name, 0) + 1
        lines.append(
            "states: " + json.dumps(state_counts, ensure_ascii=False)
        )
        lines.append(
            "missing_facts: "
            + json.dumps(
                spec_facts.get("missing_facts", []), ensure_ascii=False
            )
        )
        for fact in facts:
            lines.append(
                f"- {fact.get('id')} | state={fact.get('state')} | "
                f"req_ids={','.join(fact.get('req_ids') or [])} | "
                f"question_ids={','.join(fact.get('question_ids') or [])} | "
                f"fact={_truncate(fact.get('fact'), 140)} | "
                f"values={_truncate(json.dumps(fact.get('values', {}), ensure_ascii=False), 160)} | "
                f"quote={_truncate((fact.get('source') or {}).get('quote'), 160)}"
            )
        sections.append(_push(lines, None, 16_000))

    # ------------------------------------------------------------------
    # REQUIREMENTS REVIEW
    # ------------------------------------------------------------------
    if review is None:
        sections.append("=== REQUIREMENTS_REVIEW ===\nrequirements_review.json отсутствует.")
    elif "_read_error" in review:
        sections.append(
            "=== REQUIREMENTS_REVIEW ===\nОшибка чтения: " + review["_read_error"]
        )
    else:
        lines = ["=== REQUIREMENTS_REVIEW (requirements_review.json) ==="]
        lines.append(
            "summary: "
            + json.dumps(review.get("summary", {}), ensure_ascii=False)
        )
        lines.append(
            "gate: "
            + json.dumps(review.get("gate", {}), ensure_ascii=False)
        )
        lines.append(
            "scope: " + json.dumps(review.get("scope", {}), ensure_ascii=False)
        )
        lines.append("requirements[]:")
        for r in review.get("requirements", []):
            lines.append(
                f"- {r.get('id')} | status={r.get('status')} | "
                f"title={_truncate(r.get('title'), 90)} | "
                f"finding_ids={','.join(r.get('finding_ids') or [])}"
            )
        lines.append("findings[]:")
        for f in review.get("findings", []):
            lines.append(
                f"- {f.get('id')} | category={f.get('category')} | "
                f"severity={f.get('severity')} | "
                f"req_ids={','.join(f.get('req_ids') or [])} | "
                f"status={f.get('status')} | "
                f"description={_truncate(f.get('description'), 320)}"
            )
        lines.append("risks[]:")
        for r in review.get("risks", []):
            lines.append(
                f"- {r.get('id')} | category={r.get('category')} | "
                f"severity={r.get('severity')} | "
                f"req_ids={','.join(r.get('req_ids') or [])} | "
                f"description={_truncate(r.get('description'), 220)}"
            )
        lines.append("questions[]:")
        for q in review.get("questions", []):
            lines.append(
                f"- {q.get('id')} | audience={q.get('audience')} | "
                f"ref={q.get('ref')} | blocking={q.get('blocking')} | "
                f"question={_truncate(q.get('question'), 260)}"
            )
        sections.append(_push(lines, None, 55_000))

    # ------------------------------------------------------------------
    # JIRA TASKS
    # ------------------------------------------------------------------
    if jira is None:
        sections.append("=== JIRA_TASKS ===\njira_tasks.json отсутствует.")
    elif "_read_error" in jira:
        sections.append("=== JIRA_TASKS ===\nОшибка чтения: " + jira["_read_error"])
    else:
        lines = ["=== JIRA_TASKS (jira_tasks.json) ==="]
        lines.append(
            "project_key: "
            + str(jira.get("project_key"))
            + " | totals="
            + json.dumps(jira.get("totals", {}), ensure_ascii=False)
            + " | coverage="
            + json.dumps(jira.get("coverage", {}), ensure_ascii=False)
        )
        lines.append("issues[]:")
        for issue in jira.get("issues", []):
            lines.append(
                f"- {issue.get('local_id')} | type={issue.get('issue_type')} | "
                f"req_ids={','.join(issue.get('req_ids') or [])} | "
                f"is_blocked={issue.get('is_blocked')} | "
                f"locally_blocked={issue.get('locally_blocked')} | "
                f"blocking_reason={_truncate(issue.get('blocking_reason'), 180)} | "
                f"spec_key={_truncate(issue.get('spec_key'), 120)} | "
                f"title={_truncate(issue.get('summary') or issue.get('title'), 120)}"
            )
        sections.append(_push(lines, None, 25_000))

    # ------------------------------------------------------------------
    # QASE TEST SUITE
    # ------------------------------------------------------------------
    if qase is None:
        sections.append("=== QASE_TEST_SUITE ===\nqase_test_suite.json отсутствует.")
    elif "_read_error" in qase:
        sections.append(
            "=== QASE_TEST_SUITE ===\nОшибка чтения: " + qase["_read_error"]
        )
    else:
        lines = ["=== QASE_TEST_SUITE (qase_test_suite.json) ==="]
        lines.append(
            "project_code: "
            + str(qase.get("project_code"))
            + " | totals="
            + json.dumps(qase.get("totals", {}), ensure_ascii=False)
        )
        lines.append(
            "coverage: " + json.dumps(qase.get("coverage", {}), ensure_ascii=False)
        )
        suite_cases = 0
        for suite in qase.get("suites", []):
            lines.append(
                f"SUITE {suite.get('local_id')} | title={_truncate(suite.get('title'), 120)}"
            )
            for case in suite.get("cases", []) or []:
                suite_cases += 1
                lines.append(
                    f"  CASE {case.get('local_id')} | type={case.get('type')} | "
                    f"req_ids={','.join(case.get('req_ids') or [])} | "
                    f"risk_ids={','.join(case.get('risk_ids') or [])} | "
                    f"severity={case.get('severity')} | priority={case.get('priority')} | "
                    f"blocked_by={case.get('blocked_by')} | "
                    f"spec_key={_truncate(case.get('spec_key'), 100)} | "
                    f"title={_truncate(case.get('title'), 180)}"
                )
                for step in case.get("steps", []) or []:
                    lines.append(
                        f"    step {step.get('position')}: "
                        f"action={_truncate(step.get('action'), 240)} | "
                        f"input={_truncate(step.get('input_data'), 200)} | "
                        f"expected={_truncate(step.get('expected_result'), 240)}"
                    )
        # Некоторые версии схемы хранят cases на верхнем уровне.
        for case in qase.get("cases", []) or []:
            suite_cases += 1
            lines.append(
                f"  CASE {case.get('local_id')} | type={case.get('type')} | "
                f"req_ids={','.join(case.get('req_ids') or [])} | "
                f"risk_ids={','.join(case.get('risk_ids') or [])} | "
                f"blocked_by={case.get('blocked_by')} | "
                f"title={_truncate(case.get('title'), 180)}"
            )
            for step in case.get("steps", []) or []:
                lines.append(
                    f"    step {step.get('position')}: "
                    f"action={_truncate(step.get('action'), 240)} | "
                    f"input={_truncate(step.get('input_data'), 200)} | "
                    f"expected={_truncate(step.get('expected_result'), 240)}"
                )
        lines.append(f"total_cases_in_artifact: {suite_cases}")
        sections.append(_push(lines, None, 55_000))

    # ------------------------------------------------------------------
    # TRACEABILITY
    # ------------------------------------------------------------------
    if trace is None:
        sections.append("=== TRACEABILITY ===\ntraceability.json отсутствует.")
    elif "_read_error" in trace:
        sections.append("=== TRACEABILITY ===\nОшибка чтения: " + trace["_read_error"])
    else:
        lines = ["=== TRACEABILITY (traceability.json) ==="]
        lines.append(
            "totals: " + json.dumps(trace.get("totals", {}), ensure_ascii=False)
        )
        lines.append("rows[]:")
        for row in trace.get("rows", []):
            jira_row = row.get("jira", {})
            qase_row = row.get("qase", {})
            lines.append(
                f"- {row.get('req_id')} | status={row.get('status')} | "
                f"jira={','.join(jira_row.get('local_ids') or [])} | "
                f"qase={','.join(qase_row.get('local_ids') or [])} | "
                f"note={_truncate(row.get('note'), 220)}"
            )
        sections.append(_push(lines, None, 20_000))

    # ------------------------------------------------------------------
    # MASKED REQUIREMENTS (входные требования) И ЖУРНАЛ МАСКИРОВАНИЯ
    # ------------------------------------------------------------------
    masked_path = run_dir / "requirements_masked.md"
    if masked_path.exists():
        try:
            masked_text = masked_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            masked_text = ""
        sections.append(
            "=== REQUIREMENTS_MASKED (requirements_masked.md, маскированный вход) ===\n"
            + _clip_text(masked_text, 14_000)
        )
        marker = "Журнал маскирования"
        pos = masked_text.find(marker)
        if pos >= 0:
            journal = masked_text[pos:]
        else:
            journal = masked_text[-3000:]
        sections.append(
            "=== MASKING JOURNAL (requirements_masked.md) ===\n"
            + _truncate(journal, 4000)
        )
    else:
        sections.append(
            "=== REQUIREMENTS_MASKED ===\nrequirements_masked.md отсутствует."
        )

    # ------------------------------------------------------------------
    # PUBLICATION
    # ------------------------------------------------------------------
    if publication is None:
        sections.append("=== PUBLICATION ===\npublication.json отсутствует.")
    else:
        sections.append(
            "=== PUBLICATION (publication.json) ===\n"
            + json.dumps(publication, ensure_ascii=False, indent=1)[:6000]
        )

    process_reserve = (len(process_section) + 2) if process_section else 0
    artifact_budget = max(1000, max_chars - process_reserve)
    evidence = "\n\n".join(sections)
    if len(evidence) > artifact_budget:
        evidence = (
            evidence[: artifact_budget - 40]
            + "\n...[ARTIFACT EVIDENCE усечён]"
        )
    if process_section:
        evidence = f"{evidence}\n\n{process_section}"
    return evidence
