#!/usr/bin/env node
/**
 * qa-artifacts — детерминированные операции над артефактами запуска.
 *
 *   node scripts/qa-artifacts.mjs init <runDir> --run-id <RUN_ID> [--page-id <id>] [--url <url>]
 *        [--raw-text] [--jira-project <KEY>] [--qase-project <CODE>] [--suite-id <N>]
 *   node scripts/qa-artifacts.mjs validate <runDir> [--stage qg1|qg2|final]
 *   node scripts/qa-artifacts.mjs render <runDir>
 *
 * Скрипт не ходит в сеть и не пишет вне переданного каталога.
 */
import { existsSync, mkdirSync, readFileSync, readdirSync, renameSync, writeFileSync } from "node:fs"
import { dirname, join, relative } from "node:path"
import { SCHEMAS_DIR, nowIso, readJson, readSchema, scanMasking, validateBySchema, writeJson } from "./lib/artifacts.mjs"

const [, , command, target, ...rest] = process.argv

function flag(name) {
    const index = rest.indexOf(`--${name}`)
    return index === -1 ? undefined : rest[index + 1]
}

function hasFlag(name) {
    return rest.includes(`--${name}`)
}

function collectTextArtifacts(dir, root = dir) {
    const files = []
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
        const fullPath = join(dir, entry.name)
        if (entry.isDirectory()) {
            files.push(...collectTextArtifacts(fullPath, root))
        } else if (entry.isFile() && /\.(json|md)$/i.test(entry.name)) {
            files.push({ fullPath, relativePath: relative(root, fullPath).replaceAll("\\", "/") })
        }
    }
    return files
}

function fail(message) {
    console.error(`✗ ${message}`)
    process.exit(2)
}

function ensureDir(dir) {
    mkdirSync(dir, { recursive: true })
}

function requireTarget() {
    if (!target) fail("не указан каталог запуска: artifacts/{RUN_ID}")
    return target
}

/* ------------------------------------------------------------------ init */

function init() {
    const runDir = requireTarget()
    const runId = flag("run-id")
    if (!runId) fail("--run-id обязателен")
    if (!/^[0-9]{8}T[0-9]{6}Z-[a-z0-9-]+$/.test(runId)) fail(`RUN_ID не соответствует формату YYYYMMDDTHHMMSSZ-<slug>: ${runId}`)

    const stateFile = join(runDir, "state.json")
    if (existsSync(stateFile)) fail(`запуск уже инициализирован (${stateFile}) — resume, а не новый запуск (POL-RUNID)`)

    const timestamp = nowIso()
    const sourceType = hasFlag("raw-text") ? "raw_text" : "confluence"
    const pageId = flag("page-id") ?? null

    ensureDir(runDir)
    for (const sub of ["reports", "attempts", "raw_failed"]) ensureDir(join(runDir, sub))

    writeJson(stateFile, {
        run_id: runId,
        current_step: "STEP_0_MASKING",
        status: "IN_PROGRESS",
        outcome: "NOT_SET",
        quality_gate_1: "PENDING",
        quality_gate_2: "PENDING",
        publication_gate_jira: "NOT_STARTED",
        publication_gate_qase: "NOT_STARTED",
        final_gate: "PENDING",
        self_refine_attempts: { jira_tasks: 0, qase_test_suite: 0, requirements_review: 0 },
        open_questions: 0,
        artifacts_created: [],
        delegations: [],
        last_updated: timestamp
    })

    writeJson(join(runDir, "manifest.json"), {
        run_id: runId,
        artifact: "ART-MANIFEST",
        version: 1,
        created_at: timestamp,
        updated_at: timestamp,
        source: { type: sourceType, page_id: pageId, url: flag("url") ?? null, masked_file: "requirements_masked.md" },
        project: {
            jira_project_key: flag("jira-project") ?? null,
            qase_project_code: flag("qase-project") ?? null,
            qase_suite_id: flag("suite-id") ? Number(flag("suite-id")) : null
        },
        inputs: {},
        artifacts: [],
        gates: { qg1: "PENDING", qg2: "PENDING", jira: "NOT_STARTED", qase: "NOT_STARTED", final: "PENDING" },
        counts: {
            requirements: 0,
            findings: 0,
            high_findings: 0,
            risks: 0,
            questions: 0,
            epics: 0,
            tasks: 0,
            blocked_tasks: 0,
            suites: 0,
            cases: 0,
            positive_cases: 0,
            negative_cases: 0,
            published_jira: 0,
            published_qase: 0,
            deferred_jira: 0,
            deferred_qase: 0
        },
        coverage: {
            requirements_total: 0,
            jira_covered: 0,
            qase_positive_covered: 0,
            covered: 0,
            partial: 0,
            blocked: 0
        },
        open_questions: [],
        escalations: [],
        outcome: "NOT_SET",
        outcome_reason: "Запуск инициализирован, итог ещё не выставлен."
    })

    writeJson(join(runDir, "publication.json"), {
        run_id: runId,
        artifact: "ART-PUB",
        updated_at: timestamp,
        approvals: {},
        jira: {},
        qase: {}
    })

    console.log(`✓ init ${runDir} (run_id=${runId})`)
}

/* -------------------------------------------------------------- validate */

const SCHEMAS = {
    "state.json": "state.schema.json",
    "spec_facts.json": "spec_facts.schema.json",
    "requirements_review.json": "review.schema.json",
    "jira_tasks.json": "jira_tasks.schema.json",
    "qase_test_suite.json": "qase_test_suite.schema.json",
    "traceability.json": "traceability.schema.json",
    "publication.json": "publication.schema.json",
    "manifest.json": "manifest.schema.json"
}

const STAGE_REQUIRED = {
    qg1: ["state.json", "requirements_review.json"],
    qg2: ["state.json", "requirements_review.json", "jira_tasks.json", "qase_test_suite.json", "traceability.json"],
    final: [
        "state.json",
        "requirements_review.json",
        "jira_tasks.json",
        "qase_test_suite.json",
        "traceability.json",
        "publication.json",
        "manifest.json"
    ]
}

/* ART-SPEC требуется только в новых запусках: если артефакта нет, значение-сверки QG2 идут в legacy-режиме. */
const OPTIONAL_ARTIFACTS = ["spec_facts.json"]

function unique(list) {
    return [...new Set(list)]
}

function countBy(list, key) {
    return list.reduce((acc, item) => {
        const value = item[key]
        acc[value] = (acc[value] ?? 0) + 1
        return acc
    }, {})
}

/*
 * Локальная блокировка — определение из `AGENTS.md` §8.1. Условия (1) статус требования и
 * (2) High-дефект по REQ — из requirements_review.json. Условие (3) «нет проверяемого позитивного
 * контракта в спецификации» — оценочное: его заявляет сам субагент (locally_blocked/qase.coverage.uncovered),
 * а валидатор проверяет, что (1) и (2) действительно выполнены и что оба артефакта симметричны.
 *
 * ВАЖНО: валидатор НЕ выводит блокировку из is_blocked задач Jira. Иначе тест-модель зависела бы
 * от параллельно генерируемого артефакта. assertLocallyBlockedConsistent() сверяет позиции сторон.
 */
function highFindingIds(review, requirement) {
    const byReq = review.findings.filter(
        (finding) => finding.severity === "High" && (finding.req_ids ?? []).includes(requirement.id)
    )
    const byRef = review.findings.filter(
        (finding) => finding.severity === "High" && (requirement.finding_ids ?? []).includes(finding.id)
    )
    return unique([...byReq, ...byRef].map((finding) => finding.id))
}

function isLocalBlockCandidate(review, reqId) {
    const requirement = review.requirements.find((item) => item.id === reqId)
    if (!requirement) return { ok: false, reason: "unknown requirement" }
    if (requirement.status === "OUT_OF_SCOPE") return { ok: false, reason: "OUT_OF_SCOPE" }
    if (requirement.status === "OK") return { ok: false, reason: "статус OK — позитивный контракт есть" }
    const defIds = highFindingIds(review, requirement)
    if (!defIds.length) return { ok: false, reason: "нет High-дефекта по REQ" }
    return { ok: true, defIds, requirement }
}

/* Симметрия между артефактами: если оба заявляют блокировку одного REQ — Task обязана быть is_blocked. */
function assertLocallyBlockedConsistent(review, jira, qase, errors, stage) {
    if (!review) return
    const qaseBlocked = new Set((qase?.coverage?.uncovered ?? []).map((entry) => entry.req_id))
    const qaseFlag = new Set(
        (qase?.coverage?.uncovered ?? []).filter((entry) => entry.locally_blocked !== false).map((entry) => entry.req_id)
    )
    const jiraBlocked = new Set(
        (jira?.issues ?? []).filter((issue) => issue.issue_type === "Task" && issue.locally_blocked === true).map((issue) => issue.req_ids ?? [])
            .flat()
    )
    const usesNewFlag = (jira?.issues ?? []).some((issue) => typeof issue.locally_blocked === "boolean")
        || (qase?.coverage?.uncovered ?? []).some((entry) => typeof entry.locally_blocked === "boolean")
    for (const reqId of qaseBlocked) {
        const check = isLocalBlockCandidate(review, reqId)
        if (!check.ok) {
            errors.push(`QG2: qase.coverage.uncovered ${reqId} — ${check.reason}`)
        }
    }
    for (const reqId of jiraBlocked) {
        const check = isLocalBlockCandidate(review, reqId)
        if (!check.ok) {
            errors.push(`QG2: jira_tasks.json ${reqId} помечен locally_blocked — ${check.reason}`)
        }
    }
    if (!usesNewFlag) {
        /* Legacy-артефакты (до появления locally_blocked): считаем симметрию по is_blocked, а не падаем шумом. */
        if (stage !== "qg1" && qaseBlocked.size) {
            errors.push(
                `QG2: артефакты в legacy-формате (нет locally_blocked/def_id) — перегенерируйте qase_test_suite.json/test с новым контрактом ` +
                    "(references/spec-facts.md, AGENTS.md §8.1) перед публикацией"
            )
        }
        return
    }
    for (const reqId of jiraBlocked) {
        if (!qaseBlocked.has(reqId)) {
            errors.push(`QG2: асимметричная локальная блокировка — task-designer заблокировал ${reqId}, а qase.coverage.uncovered его нет; оба агента обязаны применить §8.1 одинаково`)
        }
    }
    for (const reqId of qaseFlag) {
        if (!jira?.issues?.length) continue
        const jiraTasksForReq = jira.issues.filter(
            (issue) => issue.issue_type === "Task" && (issue.req_ids ?? []).includes(reqId)
        )
        if (jiraTasksForReq.length && !jiraTasksForReq.some((issue) => issue.locally_blocked === true)) {
            errors.push(
                `QG2: асимметричная локальная блокировка — test-designer исключил ${reqId} из позитивного покрытия, но task-design не пометил ни одну задачу по нему locally_blocked`
            )
        }
    }
}

function validate() {
    const runDir = requireTarget()
    const stage = flag("stage") ?? "final"
    if (!STAGE_REQUIRED[stage]) fail(`неизвестный --stage: ${stage}`)

    const schemaFiles = unique(Object.values(SCHEMAS))
    for (const name of schemaFiles) {
        try {
            readSchema(name)
        } catch (error) {
            fail(error.message + " (POL-CONTRACT: набор схем артефактов неполный, gate нельзя проверить надёжно)")
        }
    }

    const errors = []
    const warnings = []
    const loaded = {}

    for (const [file, schema] of Object.entries(SCHEMAS)) {
        const path = join(runDir, file)
        if (!existsSync(path)) continue
        try {
            loaded[file] = readJson(path)
        } catch (error) {
            errors.push(`${file}: невалидный JSON — ${error.message}`)
            continue
        }
        const schemaErrors = validateBySchema(schema, loaded[file])
        for (const message of schemaErrors) {
            if (file === "manifest.json") {
                errors.push(`manifest.json${message.slice(1)}`)
                continue
            }
            warnings.push(`${file}${message.slice(1)} (схема-несовместимость: legacy-запуск, см. OPTIONAL_ARTIFACTS)`)
        }    }

    for (const file of STAGE_REQUIRED[stage]) {
        if (!existsSync(join(runDir, file))) errors.push(`этап ${stage}: отсутствует обязательный артефакт ${file}`)
    }

    const maskedFile = join(runDir, "requirements_masked.md")
    if (!existsSync(maskedFile)) errors.push("этап qg1: отсутствует requirements_masked.md (ART-MASKED)")

    // Masking scan covers root artifacts, generated reports, Self-Refine snapshots,
    // and raw failure payloads; metadata files are not exempt from POL-MASK.
    for (const file of collectTextArtifacts(runDir)) {
        const findings = scanMasking(file.relativePath, readFileSync(file.fullPath, "utf8"))
        for (const finding of findings) errors.push(`${finding.file}:${finding.line}: ${finding.rule} — ${finding.hint}`)
    }

    const state = loaded["state.json"]
    const specFacts = loaded["spec_facts.json"]
    const review = loaded["requirements_review.json"]
    const jira = loaded["jira_tasks.json"]
    const qase = loaded["qase_test_suite.json"]
    const trace = loaded["traceability.json"]
    const pub = loaded["publication.json"]
    const manifest = loaded["manifest.json"]

    const stats = { requirements: 0, findings: 0, issues: 0, cases: 0, published: 0 }

    if (state && loaded["manifest.json"] && state.run_id !== manifest.run_id) errors.push("run_id в state.json и manifest.json различаются")

    /* ---------------- review ---------------- */
    if (review) {
        const reqIds = review.requirements.map((item) => item.id)
        stats.requirements = reqIds.length
        stats.findings = review.findings.length

        for (const duplicate of unique(reqIds.filter((id, index) => reqIds.indexOf(id) !== index))) {
            errors.push(`requirements_review.json: дублирующийся REQ-ID ${duplicate}`)
        }
        for (const duplicate of unique(review.findings.map((item) => item.id).filter((id, i, all) => all.indexOf(id) !== i))) {
            errors.push(`requirements_review.json: дублирующийся DEF-ID ${duplicate}`)
        }

        const reqSet = new Set(reqIds)
        const findingSet = new Set(review.findings.map((item) => item.id))

        for (const finding of review.findings) {
            if (!finding.req_ids.length) errors.push(`requirements_review.json: ${finding.id} без REQ-ID`)
            for (const reqId of finding.req_ids) {
                if (!reqSet.has(reqId)) errors.push(`requirements_review.json: ${finding.id} ссылается на неизвестный ${reqId}`)
            }
        }
        for (const requirement of review.requirements) {
            for (const findingId of requirement.finding_ids) {
                if (!findingSet.has(findingId)) errors.push(`requirements_review.json: ${requirement.id} ссылается на неизвестный ${findingId}`)
            }
            if (requirement.status === "DEFECT" && requirement.finding_ids.length === 0) {
                errors.push(`requirements_review.json: ${requirement.id} имеет статус DEFECT без DEF-ID`)
            }
        }
        for (const risk of review.risks) {
            for (const reqId of risk.req_ids) {
                if (!reqSet.has(reqId)) errors.push(`requirements_review.json: ${risk.id} ссылается на неизвестный ${reqId}`)
            }
        }
        for (const question of review.questions) {
            if (question.ref && !reqSet.has(question.ref) && !/^§|^[0-9]/.test(question.ref)) {
                warnings.push(`requirements_review.json: ${question.id} ссылается на неизвестный ref ${question.ref}`)
            }
        }

        const summary = review.summary
        const derivedSeverity = countBy(review.findings, "severity")
        if (summary.requirements_total !== reqIds.length) errors.push(`requirements_review.json: summary.requirements_total=${summary.requirements_total}, фактически ${reqIds.length}`)
        if (summary.findings_total !== review.findings.length) errors.push(`requirements_review.json: summary.findings_total=${summary.findings_total}, фактически ${review.findings.length}`)
        for (const severity of ["High", "Medium", "Low"]) {
            if (summary.findings_by_severity[severity] !== (derivedSeverity[severity] ?? 0)) {
                errors.push(`requirements_review.json: findings_by_severity.${severity}=${summary.findings_by_severity[severity]}, фактически ${derivedSeverity[severity] ?? 0}`)
            }
        }
        if (summary.risks_total !== review.risks.length) errors.push("requirements_review.json: summary.risks_total не совпадает с risks[]")
        if (summary.questions_total !== review.questions.length) errors.push("requirements_review.json: summary.questions_total не совпадает с questions[]")
        if (summary.blocking_questions !== undefined && summary.blocking_questions !== review.questions.filter((item) => item.blocking).length) {
            errors.push(`requirements_review.json: summary.blocking_questions=${summary.blocking_questions}, фактически ${review.questions.filter((item) => item.blocking).length}`)
        }

        /* QG1: вердикт гейта обязан быть согласован с данными. «High блокирует весь скоуп» — только если High есть у КАЖДОГО in-scope требования. */
        const highReqs = review.requirements
            .filter((requirement) => requirement.status !== "OUT_OF_SCOPE")
            .filter((requirement) => {
                const byReq = (review.findings ?? []).some(
                    (finding) => finding.severity === "High" && (finding.req_ids ?? []).includes(requirement.id)
                )
                const byRef = (review.findings ?? []).some(
                    (finding) => finding.severity === "High" && (requirement.finding_ids ?? []).includes(finding.id)
                )
                return byReq || byRef
            })
        const inScopeCount = review.requirements.filter((requirement) => requirement.status !== "OUT_OF_SCOPE").length
        review._highReqs = highReqs.length
        review._inScope = inScopeCount
        const wholeScopeBlocked = inScopeCount > 0 && highReqs.length === inScopeCount
        if (review.gate.status === "FAILED" && !wholeScopeBlocked) {
            errors.push(
                `GATE-QG1: статус FAILED, но High-дефекты есть только у ${highReqs.length} из ${inScopeCount} in-scope требований — ` +
                    "скоуп не заблокирован целиком; локальные High фиксируются как блокировка задач, а не отказом гейта (AGENTS.md §7)"
            )
        }
        if (review.gate.status === "PASSED" && wholeScopeBlocked) {
            errors.push(
                `GATE-QG1: статус PASSED, но High-дефекты есть у всех ${inScopeCount} in-scope требований — скоуп заблокирован целиком, требуется эскалация`
            )
        }

        /* gate.reasons — человеческий текст; упомянутые в нём числа вопросов обязаны совпадать с реестром. */
        const blockingTotal = review.questions.filter((item) => item.blocking).length
        for (const reason of review.gate.reasons ?? []) {
            for (const match of reason.matchAll(/(\d+)\s*(?:блокирующ\w*\s+)?вопрос/gi)) {
                const mentioned = Number(match[1])
                const wording = /блокирующ/i.test(match[0])
                const expected = wording ? blockingTotal : review.questions.length
                if (mentioned !== expected) {
                    warnings.push(
                        `requirements_review.json: gate.reasons упоминает ${mentioned} ${wording ? "блокирующих " : ""}вопрос(ов), фактически ${expected} — текст гейта устарел`
                    )
                }
            }
        }

        if (stage !== "qg1" && review.gate.status !== "PASSED" && state?.quality_gate_1 === "PASSED") {
            errors.push("GATE-QG1 помечен PASSED в state.json, но в отчёте аудита FAILED")
        }
    }

    /* ---------------- jira ---------------- */
    if (jira && review) {
        const reqSet = new Set(review.requirements.map((item) => item.id))
        const localIds = jira.issues.map((item) => item.local_id)
        stats.issues = localIds.length

        for (const duplicate of unique(localIds.filter((id, index) => localIds.indexOf(id) !== index))) {
            errors.push(`jira_tasks.json: дублирующийся local_id ${duplicate}`)
        }
        const localSet = new Set(localIds)
        for (const issue of jira.issues) {
            if (issue.parent_local_id && !localSet.has(issue.parent_local_id)) {
                errors.push(`jira_tasks.json: ${issue.local_id} ссылается на несуществующий parent ${issue.parent_local_id}`)
            }
            if (!issue.req_ids.length) errors.push(`jira_tasks.json: ${issue.local_id} без REQ-ID (POL-TRACE)`)
            for (const reqId of issue.req_ids) {
                if (!reqSet.has(reqId)) errors.push(`jira_tasks.json: ${issue.local_id} ссылается на неизвестный ${reqId}`)
            }
            if (issue.issue_type === "Task") {
                const ac = (issue.functional_ac ?? []).join(" ")
                if (!/Given/i.test(ac) || !/When/i.test(ac) || !/Then/i.test(ac)) {
                    errors.push(`jira_tasks.json: ${issue.local_id} — functional_ac не содержит Given/When/Then`)
                }
                if (!issue.technical_ac) errors.push(`jira_tasks.json: ${issue.local_id} — отсутствует technical_ac`)
                if (issue.is_blocked && !issue.blocking_reason) {
                    errors.push(`jira_tasks.json: ${issue.local_id} заблокирована без blocking_reason`)
                }
                if (issue.locally_blocked === true) {
                    if (issue.is_blocked !== true) {
                        errors.push(`jira_tasks.json: ${issue.local_id} — locally_blocked=true при is_blocked!=true`)
                    }
                    const defIds = highFindingIds(review, { id: issue.req_ids?.[0], finding_ids: [] })
                    if (!defIds.length) {
                        errors.push(`jira_tasks.json: ${issue.local_id} — locally_blocked=true без High-дефекта по REQ (AGENTS.md §8.1)`)
                    }
                    const reason = String(issue.blocking_reason ?? "")
                    if (!defIds.some((id) => reason.includes(id))) {
                        errors.push(`jira_tasks.json: ${issue.local_id} — locally_blocked без DEF-ID High-дефекта в blocking_reason`)
                    }
                }
            }
            const labels = issue.labels ?? []
            if (!labels.some((label) => label.startsWith("local:"))) {
                warnings.push(`jira_tasks.json: ${issue.local_id} — нет label local:<id> (нужен для дедупликации)`)
            }
            if (jira.run_id && !labels.some((label) => label === `run:${jira.run_id}`)) {
                warnings.push(`jira_tasks.json: ${issue.local_id} — нет label run:<RUN_ID> (нужен для дедупликации)`)
            }
            if (jira.run_id && !labels.some((label) => label.startsWith("spec:"))) {
                warnings.push(`jira_tasks.json: ${issue.local_id} — нет label spec:<spec_key> (нужен для дедупликации между запусками)`)
            }
        }

        const totals = jira.totals
        if (totals.epics !== jira.issues.filter((item) => item.issue_type === "Epic").length) errors.push("jira_tasks.json: totals.epics не совпадает с issues[]")
        if (totals.tasks !== jira.issues.filter((item) => item.issue_type === "Task").length) errors.push("jira_tasks.json: totals.tasks не совпадает с issues[]")
        if (totals.blocked !== jira.issues.filter((item) => item.is_blocked).length) errors.push("jira_tasks.json: totals.blocked не совпадает с is_blocked")
        if (totals.deferred !== undefined) {
            const derivedDeferred = new Set((publication?.jira ? Object.values(publication.jira) : []).filter((entry) => entry.status === "DEFERRED_BLOCKED").map((entry) => entry.external_id))
            const requested = jira.issues.filter((item) => item.is_blocked)
            const mismatch = requested.filter((item) => derivedDeferred.has(item.jira_key ?? item.local_id))
            if (mismatch.length) {
                errors.push(`jira_tasks.json: totals.deferred — ${mismatch.map((item) => item.local_id).join(", ")} помечены отложенными в publication.json, но is_blocked=false`)
            }
        }

        if (jira.coverage.requirements_total !== review.requirements.length) errors.push("jira_tasks.json: coverage.requirements_total не совпадает с реестром требований")
        const excludedList = jira.coverage.excluded ?? []
        for (const duplicate of unique(excludedList.map((item) => item.req_id).filter((id, index, all) => all.indexOf(id) !== index))) {
            errors.push(`jira_tasks.json: дублирующееся исключение ${duplicate} в coverage.excluded`)
        }
        for (const entry of excludedList) {
            const requirement = review.requirements.find((item) => item.id === entry.req_id)
            if (!requirement) errors.push(`jira_tasks.json: coverage.excluded ссылается на неизвестный ${entry.req_id}`)
            else if (requirement.status !== "OUT_OF_SCOPE") {
                errors.push(`jira_tasks.json: coverage.excluded содержит ${entry.req_id} (status=${requirement.status}) — исключение Jira допустимо только для OUT_OF_SCOPE, локальная блокировка задачу не отменяет`)
            }
        }
        const excluded = new Set(excludedList.map((item) => item.req_id))
        let covered = 0
        for (const requirement of review.requirements) {
            if (requirement.status === "OUT_OF_SCOPE") continue
            const isCovered = jira.issues.some((issue) => issue.req_ids.includes(requirement.id))
            if (isCovered) covered += 1
            else if (!excluded.has(requirement.id)) errors.push(`jira_tasks.json: ${requirement.id} не покрыт задачей и не исключён`)
        }
        if (covered !== jira.coverage.covered) errors.push(`jira_tasks.json: coverage.covered=${jira.coverage.covered}, фактически ${covered}`)
    }

    /* ---------------- qase ---------------- */
    if (qase && review) {
        const reqSet = new Set(review.requirements.map((item) => item.id))
        const suites = qase.suites
        const cases = suites.flatMap((suite) => suite.cases)
        stats.cases = cases.length

        for (const duplicate of unique(suites.map((item) => item.local_id).filter((id, i, all) => all.indexOf(id) !== i))) {
            errors.push(`qase_test_suite.json: дублирующийся suite local_id ${duplicate}`)
        }
        for (const duplicate of unique(cases.map((item) => item.local_id).filter((id, i, all) => all.indexOf(id) !== i))) {
            errors.push(`qase_test_suite.json: дублирующийся case local_id ${duplicate}`)
        }

        for (const testCase of cases) {
            if (!testCase.req_ids.length) errors.push(`qase_test_suite.json: ${testCase.local_id} без REQ-ID (POL-TRACE)`)
            for (const reqId of testCase.req_ids) {
                if (!reqSet.has(reqId)) errors.push(`qase_test_suite.json: ${testCase.local_id} ссылается на неизвестный ${reqId}`)
            }
            testCase.steps.forEach((step, index) => {
                if (step.position !== index + 1) {
                    errors.push(`qase_test_suite.json: ${testCase.local_id} — позиции шагов не последовательны (${step.position} != ${index + 1})`)
                }
            })
        }

        const totals = qase.totals
        const byType = countBy(cases, "type")
        const bySeverity = countBy(cases, "severity")
        if (totals.suites !== suites.length) errors.push("qase_test_suite.json: totals.suites не совпадает с suites[]")
        if (totals.cases !== cases.length) errors.push("qase_test_suite.json: totals.cases не совпадает с suites[].cases[]")
        for (const type of ["positive", "negative", "boundary"]) {
            if (totals.by_type[type] !== (byType[type] ?? 0)) errors.push(`qase_test_suite.json: by_type.${type}=${totals.by_type[type]}, фактически ${byType[type] ?? 0}`)
        }
        for (const severity of ["critical", "high", "medium", "low"]) {
            if (totals.by_severity[severity] !== (bySeverity[severity] ?? 0)) errors.push(`qase_test_suite.json: by_severity.${severity}=${totals.by_severity[severity]}, фактически ${bySeverity[severity] ?? 0}`)
        }

        const uncoveredList = qase.coverage.uncovered ?? []
        for (const duplicate of unique(uncoveredList.map((item) => item.req_id).filter((id, index, all) => all.indexOf(id) !== index))) {
            errors.push(`qase_test_suite.json: дублирующееся исключение ${duplicate} в coverage.uncovered`)
        }
        const blockMap = new Map()
        for (const requirement of review.requirements) {
            const check = isLocalBlockCandidate(review, requirement.id)
            blockMap.set(requirement.id, { blocked: check.ok, defIds: check.defIds ?? [] })
        }
        for (const entry of uncoveredList) {
            const requirement = review.requirements.find((item) => item.id === entry.req_id)
            if (!requirement) {
                errors.push(`qase_test_suite.json: coverage.uncovered ссылается на неизвестный ${entry.req_id}`)
                continue
            }
            if (requirement.status === "OUT_OF_SCOPE") {
                errors.push(`qase_test_suite.json: coverage.uncovered содержит OUT_OF_SCOPE ${entry.req_id} — исключение не требуется`)
                continue
            }
            const info = blockMap.get(entry.req_id)
            if (!info?.blocked) {
                errors.push(
                    `qase_test_suite.json: ${entry.req_id} в coverage.uncovered, но не является локально заблокированным (нужен статус DEFECT/UNKNOWN и High-дефект по REQ) — QG2 требует позитивный кейс`
                )
                continue
            }
            /*
             * def_id обязателен в новом контракте (AGENTS.md §8.1). Legacy-артефакт без def_id принимается
             * только если reason сам называет High-дефект этого REQ — иначе это необоснованное исключение.
             */
            if (!entry.def_id) {
                const mentioned = info.defIds.filter((defId) => String(entry.reason ?? "").includes(defId))
                if (!mentioned.length) {
                    errors.push(
                        `qase_test_suite.json: coverage.uncovered ${entry.req_id} — нет def_id и reason не ссылается на High-дефект (${info.defIds.join(", ")})`
                    )
                } else {
                    warnings.push(
                        `qase_test_suite.json: coverage.uncovered ${entry.req_id} — legacy-формат без def_id (принят по reason: ${mentioned.join(", ")}); перегенерируйте с def_id`
                    )
                }
            } else if (!info.defIds.includes(entry.def_id)) {
                errors.push(`qase_test_suite.json: coverage.uncovered ${entry.req_id} — def_id=${entry.def_id} не является High-дефектом этого REQ (${info.defIds.join(", ")})`)
            }
        }

        const policy = specFacts
            ? { mode: "spec_facts", specs: new Map((specFacts.facts ?? []).map((fact) => [fact.id, fact])) }
            : { mode: "legacy-review", specs: new Map() }
        if (!specFacts && stage !== "qg1" && qase && STAGE_REQUIRED[stage].includes("jira_tasks.json")) {
            warnings.push(
                "spec_facts.json отсутствует: значения проверяются в режиме обратной совместимости через requirements_review.json (legacy); для новых запусков ART-SPEC обязателен (references/spec-facts.md)"
            )
        }
        if (policy.mode === "spec_facts") {
            for (const testCase of cases) {
                const refs = testCase.spec_refs ?? []
                for (const ref of refs) {
                    const fact = policy.specs.get(ref.fact_id)
                    if (!fact) {
                        errors.push(`qase_test_suite.json: ${testCase.local_id} ссылается на неизвестный ${ref.fact_id}`)
                    } else if (fact.state !== "FOUND") {
                        errors.push(
                            `qase_test_suite.json: ${testCase.local_id} использует ${ref.fact_id} со state=${fact.state} — значение не задано спецификацией, проверка невозможна (POL-NO-INVENT)`
                        )
                    }
                }
                if (testCase.type === "boundary" && !refs.length) {
                    errors.push(
                        `qase_test_suite.json: ${testCase.local_id} — граничный кейс без spec_refs (нужен FACT-* state=FOUND из spec_facts.json)`
                    )
                }
            }
            const boundaryValues = new Set()
            for (const fact of specFacts.facts ?? []) {
                if (fact.state !== "FOUND" || !fact.values || typeof fact.values !== "object") continue
                const candidates = fact.values.boundary_candidates ?? []
                for (const value of candidates) boundaryValues.add(String(value))
            }
            for (const testCase of cases) {
                if (testCase.type !== "boundary") continue
                const steps = (testCase.steps ?? []).map((step) => `${step.input_data ?? ""} ${step.action ?? ""}`).join(" ")
                const numbers = new Set()
                for (const ref of testCase.spec_refs ?? []) {
                    const rawValue = String(ref.value ?? "")
                    /* Имя поля факта (min/max) разрешается в значение; производные формулы (min-1/max+1) — по boundary_candidates. */
                    const byName = policy.specs.get(ref.fact_id)?.values?.[rawValue]
                    const source = byName !== undefined ? String(byName) : rawValue
                    for (const match of source.matchAll(/(?<![A-Za-z0-9])[+-]?\d+(?![A-Za-z0-9])/g)) {
                        if (!/^[a-z]+[+-]\d+$/i.test(rawValue)) numbers.add(match[0])
                    }
                }
                for (const numMatch of steps.matchAll(/[0-9]+/g)) {
                    const token = numMatch[0]
                    const start = numMatch.index
                    const before = steps.slice(Math.max(0, start - 24), start)
                    if (!/(password|code|length|длина|символ)/i.test(before)) continue
                    if (/:[0-9]{2}/.test(before.slice(-4))) continue
                    numbers.add(token)
                }
                for (const number of numbers) {
                    if (!boundaryValues.has(number)) {
                        errors.push(
                            `qase_test_suite.json: ${testCase.local_id} — значение границы ${number} отсутствует среди boundary_candidates в spec_facts.json (spec_refs не покрывает значение шага)`
                        )
                    }
                }
            }
        }
        for (const testCase of cases) {
            if (!testCase.spec_key) {
                /* spec_key — требование нового контракта; отсутствие в legacy-артефакте фиксируется предупреждением. */
                warnings.push(`qase_test_suite.json: ${testCase.local_id} — нет spec_key (нужен для дедупликации между запусками, AGENTS.md §7.1)`)
                continue
            }
            if (!/^\S+#(positive|negative|boundary)#[0-9a-f]{6,16}$/i.test(testCase.spec_key)) {
                errors.push(`qase_test_suite.json: ${testCase.local_id} — spec_key должен иметь вид <REQ-ID>#<type>#<hash> (AGENTS.md §7.1)`)
            }
            const tags = testCase.tags ?? []
            if (!tags.includes(`spec:${testCase.spec_key}`)) {
                errors.push(`qase_test_suite.json: ${testCase.local_id} — в tags отсутствует spec:${testCase.spec_key} (нужен для дедупликации между запусками)`)
            }
        }
        stats.spec_ref_mode = policy.mode

        const positiveReqs = new Set(cases.filter((item) => item.type === "positive").flatMap((item) => item.req_ids))
        const allReqs = new Set(cases.flatMap((item) => item.req_ids))
        const uncovered = new Set(uncoveredList.map((item) => item.req_id))
        for (const requirement of review.requirements) {
            if (requirement.status === "OUT_OF_SCOPE") continue
            if (!allReqs.has(requirement.id) && !uncovered.has(requirement.id)) {
                errors.push(`qase_test_suite.json: ${requirement.id} без тест-кейса и без обоснованного исключения`)
            }
            if (!positiveReqs.has(requirement.id) && !uncovered.has(requirement.id)) {
                errors.push(`qase_test_suite.json: ${requirement.id} без позитивного тест-кейса`)
            }
        }
        if (qase.coverage.requirements_total !== review.requirements.length) errors.push("qase_test_suite.json: coverage.requirements_total не совпадает с реестром требований")
        if (qase.coverage.covered !== allReqs.size) warnings.push(`qase_test_suite.json: coverage.covered=${qase.coverage.covered}, фактически ${allReqs.size}`)
        if (qase.coverage.positive_coverage !== positiveReqs.size) errors.push(`qase_test_suite.json: coverage.positive_coverage=${qase.coverage.positive_coverage}, фактически ${positiveReqs.size}`)

        const negativeRiskIds = new Set(cases.filter((item) => item.type === "negative").flatMap((item) => item.risk_ids ?? []))
        for (const risk of review.risks.filter((item) => item.severity === "High")) {
            if (!negativeRiskIds.has(risk.id)) errors.push(`qase_test_suite.json: High-риск ${risk.id} без негативного теста`)
        }
        for (const requirement of review.findings.filter((item) => item.severity === "High").flatMap((item) => item.req_ids)) {
            const coveredByNegative = cases.some((item) => item.type !== "positive" && item.req_ids.includes(requirement))
            if (!coveredByNegative) warnings.push(`qase_test_suite.json: High-дефект по ${requirement} без негативного/граничного теста`)
        }

        for (const [key, value] of Object.entries(qase.self_verification)) {
            if (typeof value === "boolean" && value === false && key !== "notes") {
                warnings.push(`qase_test_suite.json: self_verification.${key}=false`)
            }
        }
        if (qase.self_verification?.spec_facts_checked !== true && specFacts) {
            warnings.push("qase_test_suite.json: self_verification.spec_facts_checked не подтверждён — сверка значений с спецификацией не выполнена")
        }    }

    /* ---------------- traceability ---------------- */
    if (trace && review) {
        const reqIds = new Set(review.requirements.map((item) => item.id))
        const rowIds = trace.rows.map((row) => row.req_id)
        for (const duplicate of unique(rowIds.filter((id, index) => rowIds.indexOf(id) !== index))) {
            errors.push(`traceability.json: дублирующаяся строка ${duplicate}`)
        }
        for (const requirement of review.requirements) {
            if (requirement.status === "OUT_OF_SCOPE") continue
            if (!rowIds.includes(requirement.id)) errors.push(`traceability.json: нет строки для ${requirement.id}`)
        }
        for (const row of trace.rows) {
            if (!reqIds.has(row.req_id)) errors.push(`traceability.json: строка для неизвестного ${row.req_id}`)
            if (row.status === "COVERED" && (!row.jira.local_ids.length || !row.qase.local_ids.length)) {
                errors.push(`traceability.json: ${row.req_id} помечен COVERED без покрытия Jira+Qase`)
            }
            if (row.status === "BLOCKED" && !row.note) warnings.push(`traceability.json: ${row.req_id} BLOCKED без причины`)
        }

        const uncoveredReqs = new Map((qase?.coverage?.uncovered ?? []).map((item) => [item.req_id, item]))
        for (const row of trace.rows) {
            if (row.status !== "BLOCKED") continue
            const exemption = uncoveredReqs.get(row.req_id)
            if (!exemption) {
                errors.push(`traceability.json: ${row.req_id} BLOCKED без согласованного исключения в qase.coverage.uncovered — QG2 требует позитивный тест-кейс`)
                continue
            }
            const check = isLocalBlockCandidate(review, row.req_id)
            if (!check.ok) {
                errors.push(`traceability.json: ${row.req_id} BLOCKED — исключение не подтверждено локальной блокировкой (${check.reason})`)
                continue
            }
            if (row.note && !check.defIds.some((id) => String(row.note).includes(id)) && !String(exemption.reason ?? "").includes(row.note)) {
                warnings.push(`traceability.json: ${row.req_id} BLOCKED — note не содержит DEF-ID High-дефекта (${check.defIds.join(", ")})`)
            }
        }
        assertLocallyBlockedConsistent(review, jira, qase, errors, stage)
        const totals = trace.totals
        const derived = countBy(trace.rows, "status")
        if (totals.requirements !== trace.rows.length) errors.push("traceability.json: totals.requirements не совпадает с rows[]")
        if (totals.covered !== (derived.COVERED ?? 0)) errors.push("traceability.json: totals.covered не совпадает с rows[]")
        if (totals.partial !== (derived.PARTIAL ?? 0)) errors.push("traceability.json: totals.partial не совпадает с rows[]")
        if (totals.blocked !== (derived.BLOCKED ?? 0)) errors.push("traceability.json: totals.blocked не совпадает с rows[]")

        if (jira) {
            const jiraIds = new Set(jira.issues.map((item) => item.local_id))
            for (const row of trace.rows) {
                for (const localId of row.jira.local_ids) {
                    if (!jiraIds.has(localId)) errors.push(`traceability.json: ${row.req_id} ссылается на несуществующую задачу ${localId}`)
                }
            }
        }
        if (qase) {
            const caseIds = new Set(qase.suites.flatMap((suite) => suite.cases.map((item) => item.local_id)))
            for (const row of trace.rows) {
                for (const localId of row.qase.local_ids) {
                    if (!caseIds.has(localId)) errors.push(`traceability.json: ${row.req_id} ссылается на несуществующий кейс ${localId}`)
                }
            }
        }
    }

    /* ---------------- publication ---------------- */
    if (pub && stage === "final") {
        const entries = [...Object.entries(pub.jira ?? {}), ...Object.entries(pub.qase ?? {})]
        stats.published = entries.filter(([, entry]) => entry.status === "CREATED").length

        for (const [localId, entry] of Object.entries(pub.jira ?? {})) {
            if (entry.status === "CREATED" && entry.external_id === null) {
                errors.push(`publication.json: ${localId} помечен CREATED без external_id (POL-NO-FAKE)`)
            }
            if (entry.status !== "CREATED" && entry.status !== "SKIPPED_DUPLICATE" && !entry.error) {
                errors.push(`publication.json: ${localId} имеет статус ${entry.status} без причины в error`)
            }
        }
        for (const [localId, entry] of Object.entries(pub.qase ?? {})) {
            if (entry.status === "CREATED" && entry.external_id === null) {
                errors.push(`publication.json: ${localId} помечен CREATED без external_id (POL-NO-FAKE)`)
            }
            if (entry.status !== "CREATED" && entry.status !== "SKIPPED_DUPLICATE" && !entry.error) {
                errors.push(`publication.json: ${localId} имеет статус ${entry.status} без причины в error`)
            }
        }

        if (entries.length && !pub.approvals?.jira && !pub.approvals?.qase) {
            errors.push("publication.json: есть операции публикации без записанного approval (POL-HITL)")
        }

        if (jira && pub.approvals?.jira) {
            for (const issue of jira.issues) {
                if (!pub.jira?.[issue.local_id]) {
                    errors.push(`publication.json: нет per-item статуса для задачи ${issue.local_id} (нужен для resume и GATE-JIRA)`)
                }
            }
        }
        if (qase && pub.approvals?.qase) {
            for (const testCase of qase.suites.flatMap((suite) => suite.cases)) {
                if (!pub.qase?.[testCase.local_id]) {
                    errors.push(`publication.json: нет per-item статуса для кейса ${testCase.local_id} (нужен для GATE-QASE)`)
                }
            }
        }
    }

    /* ---------------- manifest ---------------- */
    if (manifest) {
        if (state) {
            if (manifest.outcome !== state.outcome) errors.push(`manifest.outcome=${manifest.outcome} не совпадает с state.outcome=${state.outcome}`)
            for (const [key, value] of [["qg1", "quality_gate_1"], ["qg2", "quality_gate_2"], ["jira", "publication_gate_jira"], ["qase", "publication_gate_qase"], ["final", "final_gate"]]) {
                if (manifest.gates[key] !== state[value]) warnings.push(`manifest.gates.${key}=${manifest.gates[key]}, state.${value}=${state[value]}`)
            }
        }
        if (review) {
            if (manifest.counts.requirements !== review.requirements.length) errors.push("manifest.counts.requirements не совпадает с реестром требований")
            if (manifest.counts.findings !== review.findings.length) errors.push("manifest.counts.findings не совпадает с findings[]")
            if (manifest.counts.high_findings !== review.findings.filter((item) => item.severity === "High").length) errors.push("manifest.counts.high_findings не совпадает с findings[]")
            if (manifest.counts.risks !== review.risks.length) errors.push("manifest.counts.risks не совпадает с risks[]")
        }
        if (jira) {
            if (manifest.counts.epics !== jira.totals.epics) errors.push("manifest.counts.epics не совпадает с jira totals")
            if (manifest.counts.tasks !== jira.totals.tasks) errors.push("manifest.counts.tasks не совпадает с jira totals")
        }
        if (qase) {
            if (manifest.counts.suites !== qase.totals.suites) errors.push("manifest.counts.suites не совпадает с qase totals")
            if (manifest.counts.cases !== qase.totals.cases) errors.push("manifest.counts.cases не совпадает с qase totals")
        }
        if (trace) {
            if (manifest.coverage.covered !== trace.totals.covered) errors.push("manifest.coverage.covered не совпадает с traceability totals")
            if (manifest.coverage.partial !== trace.totals.partial) errors.push("manifest.coverage.partial не совпадает с traceability totals")
            if (manifest.coverage.blocked !== trace.totals.blocked) errors.push("manifest.coverage.blocked не совпадает с traceability totals")
        }
        for (const artifact of manifest.artifacts) {
            if (artifact.status === "OK" && !existsSync(join(runDir, artifact.path))) {
                errors.push(`manifest.json: артефакт ${artifact.id} указан как OK, но файла ${artifact.path} нет`)
            }
        }
        if (manifest.outcome === "SUCCESS" && (manifest.counts.deferred_jira > 0 || manifest.counts.deferred_qase > 0)) {
            errors.push("manifest.json: outcome=SUCCESS при отложенных операциях (POL-NO-FAKE)")
        }
        if (stage === "final" && manifest.outcome === "SUCCESS" && trace && trace.totals.blocked > 0) {
            errors.push("manifest.json: outcome=SUCCESS при traceability.totals.blocked>0 — блокированные требования не дают SUCCESS (PARTIAL/REQUIRES_HUMAN_DECISION)")
        }
        if (stage === "final" && trace?.totals?.all_in_scope_blocked && manifest.outcome === "PARTIAL") {
            errors.push("manifest.json: outcome=PARTIAL, но все in-scope требования локально заблокированы — нужен REQUIRES_HUMAN_DECISION (AGENTS.md §8.1)")
        }
        if (manifest.outcome === "SUCCESS" && jira && jira.totals.blocked > 0) {
            warnings.push(`manifest.json: outcome=SUCCESS при ${jira.totals.blocked} заблокированных задачах Jira — проверь, не отложена ли блокировка по дефекту требований`)
        }
        if (stage === "final" && qase) {
            const openRefs = new Set((manifest.open_questions ?? []).map((item) => item.ref).filter(Boolean))
            for (const entry of qase.coverage.uncovered ?? []) {
                if (!openRefs.has(entry.req_id)) errors.push(`manifest.json: ${entry.req_id} исключён из покрытия, но отсутствует в open_questions (нужен вопрос с ref=${entry.req_id})`)
            }
        }
        if (stage === "final" && manifest.outcome === "NOT_SET") {
            errors.push("manifest.json: outcome не выставлен — запуск нельзя считать завершённым (GATE-FINAL)")
        }
    }

    const report = { stage, runDir, ok: errors.length === 0, schemas: { dir: SCHEMAS_DIR, loaded: schemaFiles.length }, errors, warnings, stats }
    console.log(JSON.stringify(report, null, 2))
    process.exit(report.ok ? 0 : 1)
}

/* --------------------------------------------------------------- trace */

function externalIdFor(pub, system, localId) {
    const entry = pub?.[system]?.[localId]
    if (!entry) return null
    if (entry.status !== "CREATED" && entry.status !== "SKIPPED_DUPLICATE") return null
    return entry.external_id ?? null
}

function trace() {
    const runDir = requireTarget()
    const reviewFile = join(runDir, "requirements_review.json")
    if (!existsSync(reviewFile)) fail("нет requirements_review.json — трассировку строить не из чего")

    const review = readJson(reviewFile)
    const jira = existsSync(join(runDir, "jira_tasks.json")) ? readJson(join(runDir, "jira_tasks.json")) : undefined
    const qase = existsSync(join(runDir, "qase_test_suite.json")) ? readJson(join(runDir, "qase_test_suite.json")) : undefined
    const pub = existsSync(join(runDir, "publication.json")) ? readJson(join(runDir, "publication.json")) : undefined

    const issues = jira?.issues ?? []
    const cases = (qase?.suites ?? []).flatMap((suite) => suite.cases ?? [])
    const uncoveredByReq = new Map((qase?.coverage?.uncovered ?? []).map((item) => [item.req_id, item]))

    const risksByReq = new Map()
    for (const risk of review.risks ?? []) {
        for (const reqId of risk.req_ids ?? []) {
            if (!risksByReq.has(reqId)) risksByReq.set(reqId, [])
            risksByReq.get(reqId).push(risk.id)
        }
    }

    const rows = review.requirements
        .filter((requirement) => requirement.status !== "OUT_OF_SCOPE")
        .map((requirement) => {
            const reqIssues = issues.filter(
                (issue) => issue.issue_type !== "Epic" && (issue.req_ids ?? []).includes(requirement.id)
            )
            const reqCases = cases.filter((testCase) => (testCase.req_ids ?? []).includes(requirement.id))
            const blocked = reqIssues.filter((issue) => issue.is_blocked).map((issue) => issue.local_id)
            const positives = reqCases.filter((testCase) => testCase.type === "positive")
            const notes = []

            let status
            if (!reqIssues.length && !reqCases.length) {
                status = "BLOCKED"
                notes.push("нет ни задач Jira, ни тест-кейсов")
            } else if (!positives.length) {
                status = "BLOCKED"
                notes.push("нет позитивного тест-кейса")
            } else if (!reqIssues.length) {
                status = "PARTIAL"
                notes.push("нет задач Jira")
            } else if (blocked.length === reqIssues.length) {
                status = "PARTIAL"
                notes.push(`все задачи заблокированы: ${blocked.join(", ")}`)
            } else {
                status = "COVERED"
            }
            if (blocked.length && status === "COVERED") notes.push(`заблокированы: ${blocked.join(", ")}`)
            const exemption = uncoveredByReq.get(requirement.id)
            if (status === "BLOCKED" && exemption) notes.push(`исключено из QG2: ${exemption.reason}`)
            const highDefs = (review.findings ?? [])
                .filter(
                    (finding) =>
                        finding.severity === "High" &&
                        ((finding.req_ids ?? []).includes(requirement.id) || (requirement.finding_ids ?? []).includes(finding.id))
                )
                .map((finding) => finding.id)
            if (status === "BLOCKED" && highDefs.length) notes.push(`High-дефекты: ${highDefs.join(", ")}`)
            const defectIds = (requirement.finding_ids ?? []).join(", ")
            if (defectIds) notes.push(`дефекты: ${defectIds}`)

            return {
                req_id: requirement.id,
                risk_ids: risksByReq.get(requirement.id) ?? [],
                jira: {
                    local_ids: reqIssues.map((issue) => issue.local_id),
                    keys: reqIssues.map((issue) => externalIdFor(pub, "jira", issue.local_id))
                },
                qase: {
                    local_ids: reqCases.map((testCase) => testCase.local_id),
                    ids: reqCases.map((testCase) => externalIdFor(pub, "qase", testCase.local_id))
                },
                status,
                note: notes.length ? notes.join("; ") : null
            }
        })

    const totals = { requirements: rows.length, covered: 0, partial: 0, blocked: 0 }
    for (const row of rows) {
        if (row.status === "COVERED") totals.covered += 1
        else if (row.status === "PARTIAL") totals.partial += 1
        else totals.blocked += 1
    }

    const pubEntries = (system) => Object.values(pub?.[system] ?? {})
    totals.published_jira = pubEntries("jira").filter((entry) => entry.status === "CREATED").length
    totals.published_qase = pubEntries("qase").filter((entry) => entry.status === "CREATED").length
    totals.deferred_jira = pubEntries("jira").filter((entry) => entry.status === "DEFERRED_BLOCKED").length
    totals.deferred_qase = pubEntries("qase").filter((entry) => entry.status === "DEFERRED_BLOCKED").length
    totals.high_blocked_requirements = review.requirements
        .filter((requirement) => requirement.status !== "OUT_OF_SCOPE")
        .filter((requirement) =>
            (review.findings ?? []).some(
                (finding) =>
                    finding.severity === "High" &&
                    ((finding.req_ids ?? []).includes(requirement.id) || (requirement.finding_ids ?? []).includes(finding.id))
            )
        ).length
    totals.requires_human_decision = totals.blocked > 0
    totals.all_in_scope_blocked = totals.requirements > 0 && totals.blocked === totals.requirements

    writeJson(join(runDir, "traceability.json"), {
        run_id: review.run_id,
        artifact: "ART-TRACE",
        generated_at: nowIso(),
        rows,
        totals
    })

    console.log(
        `✓ trace ${runDir}: ${totals.requirements} in-scope, COVERED ${totals.covered}, PARTIAL ${totals.partial}, BLOCKED ${totals.blocked}` +
            ` | High-Req ${totals.high_blocked_requirements} | published Jira ${totals.published_jira} / Qase ${totals.published_qase}` +
            ` | deferred Jira ${totals.deferred_jira} / Qase ${totals.deferred_qase}`
    )
}

/* ---------------------------------------------------------------- render */

function cell(value) {
    if (value === null || value === undefined || value === "") return "—"
    return String(value).replace(/\|/g, "\\|").replace(/\r?\n/g, "<br>")
}

function plural(count, one, few, many) {
    const mod10 = count % 10
    const mod100 = count % 100
    if (mod10 === 1 && mod100 !== 11) return one
    if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return few
    return many
}

function table(headers, rows) {
    const head = `| ${headers.join(" | ")} |`
    const divider = `|${headers.map(() => "---").join("|")}|`
    const body = rows.map((row) => `| ${row.map(cell).join(" | ")} |`)
    return [head, divider, ...body].join("\n")
}

function render() {
    const runDir = requireTarget()
    ensureDir(join(runDir, "reports"))
    const written = []
    const load = (file) => {
        const path = join(runDir, file)
        return existsSync(path) ? readJson(path) : undefined
    }

    const review = load("requirements_review.json")
    const trace = load("traceability.json")
    const manifest = load("manifest.json")
    const state = load("state.json")
    const jira = load("jira_tasks.json")
    const qase = load("qase_test_suite.json")
    const pub = load("publication.json")

    if (review) {
        const lines = []
        lines.push("# Отчет по анализу и аудиту требований (Requirements Review Report)")
        lines.push("")
        lines.push(`> RUN_ID: \`${review.run_id}\`  `)
        lines.push(`> Источник: ${review.source.type}${review.source.page_id ? ` \`${review.source.page_id}\`` : ""}${review.source.title ? ` — «${review.source.title}»` : ""}  `)
        lines.push(`> Замаскированный вход: \`${review.source.masked_file}\`  `)
        if (review.compliance_standards?.length) lines.push(`> Стандарты: ${review.compliance_standards.join(", ")}  `)
        lines.push("> Отчет сгенерирован из `requirements_review.json`; правки вносятся в JSON.")
        lines.push("")
        lines.push("## 1. Краткая выжимка и Scope")
        lines.push("")
        lines.push(`* **Цель системы:** ${review.summary.goal}`)
        if (review.project_context) lines.push(`* **Контекст:** ${review.project_context}`)
        lines.push(`* **In-Scope:** ${review.scope.in_scope.join("; ") || "—"}`)
        lines.push(`* **Out-of-Scope:** ${review.scope.out_of_scope.join("; ") || "—"}`)
        lines.push(
            `* **Итог:** требований ${review.summary.requirements_total}, дефектов ${review.summary.findings_total} ` +
                `(High ${review.summary.findings_by_severity.High}, Medium ${review.summary.findings_by_severity.Medium}, ` +
                `Low ${review.summary.findings_by_severity.Low}), рисков ${review.summary.risks_total}, вопросов ${review.summary.questions_total}.`
        )
        lines.push("")
        lines.push("## 2. Матрица классифицированных проблем")
        lines.push("")
        lines.push(
            table(
                ["№", "DEF-ID", "REQ-ID / Раздел", "Тип", "Описание", "Влияние", "Критичность", "Статус"],
                review.findings.map((item, index) => [
                    index + 1,
                    item.id,
                    `${item.req_ids.join(", ") || "—"} / ${item.section}`,
                    item.category,
                    item.description,
                    item.impact,
                    item.severity,
                    item.status
                ])
            )
        )
        lines.push("")
        lines.push("## 3. Реестр рисков")
        lines.push("")
        lines.push(
            table(
                ["Risk-ID", "Категория", "Стандарт", "Описание", "Рекомендация", "Критичность", "REQ-ID"],
                review.risks.map((item) => [
                    item.id,
                    item.category,
                    item.standard,
                    item.description,
                    item.recommendation,
                    item.severity,
                    item.req_ids.join(", ")
                ])
            )
        )
        lines.push("")
        lines.push("## 4. Вопросы к стейкхолдерам")
        lines.push("")
        const audiences = { analyst: "Системный аналитик", backend: "Backend", frontend: "Frontend", security: "ИБ / Комплаенс" }
        for (const [audience, title] of Object.entries(audiences)) {
            const items = review.questions.filter((item) => item.audience === audience)
            if (!items.length) continue
            lines.push(`### ${title}`)
            items.forEach((item, index) => {
                const blocking = item.blocking ? " **[blocking]**" : ""
                lines.push(`${index + 1}. **${item.id}${item.ref ? ` / ${item.ref}` : ""}**: ${item.question}${blocking}`)
            })
            lines.push("")
        }
        lines.push("## 5. Реестр требований")
        lines.push("")
        lines.push(
            table(
                ["REQ-ID", "Раздел", "Требование", "Статус", "Дефекты"],
                review.requirements.map((item) => [item.id, item.section, item.title, item.status, item.finding_ids.join(", ")])
            )
        )
        lines.push("")
        lines.push("## 6. Вывод по GATE-QG1")
        lines.push("")
        lines.push(`* **Статус:** ${review.gate.status}`)
        if (review.gate.checked_at) lines.push(`* **Проверено:** ${review.gate.checked_at}`)
        for (const reason of review.gate.reasons ?? []) lines.push(`* ${reason}`)
        lines.push("")

        const file = join(runDir, "reports", "requirements_review.md")
        writeText(file, lines.join("\n"))
        written.push("reports/requirements_review.md")
    }

    if (trace) {
        const lines = []
        lines.push("# Матрица трассируемости")
        lines.push("")
        lines.push(`> RUN_ID: \`${trace.run_id}\`. Сгенерировано из \`traceability.json\`.`)
        lines.push("")
        lines.push(
            table(
                ["REQ-ID", "RISK-ID", "Jira (local=key)", "Qase (local=id)", "Статус", "Комментарий"],
                trace.rows.map((row) => [
                    row.req_id,
                    (row.risk_ids ?? []).join(", "),
                    row.jira.local_ids.map((localId, index) => `${localId}=${row.jira.keys[index] ?? "—"}`).join(", "),
                    row.qase.local_ids.map((localId, index) => `${localId}=${row.qase.ids[index] ?? "—"}`).join(", "),
                    row.status,
                    row.note
                ])
            )
        )
        lines.push("")
        lines.push(
            `Итого: ${trace.totals.requirements} ${plural(trace.totals.requirements, "требование", "требования", "требований")}, ` +
                `COVERED ${trace.totals.covered}, PARTIAL ${trace.totals.partial}, BLOCKED ${trace.totals.blocked}.`
        )
        lines.push("")
        const file = join(runDir, "reports", "traceability.md")
        writeText(file, lines.join("\n"))
        written.push("reports/traceability.md")
    }

    if (manifest) {
        const lines = []
        const gates = manifest.gates
        lines.push("# Agent Summary")
        lines.push("")
        lines.push(`> RUN_ID: \`${manifest.run_id}\` — итог **${manifest.outcome}**`)
        lines.push(`> ${manifest.outcome_reason}`)
        lines.push("> Сгенерировано из `manifest.json`; правки вносятся в JSON.")
        lines.push("")
        lines.push("## 1. Gates")
        lines.push("")
        lines.push(
            table(
                ["Gate", "Статус"],
                [
                    ["GATE-QG1 (аудит требований)", gates.qg1],
                    ["GATE-QG2 (дизайн)", gates.qg2],
                    ["GATE-JIRA (публикация)", gates.jira],
                    ["GATE-QASE (публикация)", gates.qase],
                    ["GATE-FINAL", gates.final]
                ]
            )
        )
        lines.push("")
        lines.push("## 2. Счётчики")
        lines.push("")
        const c = manifest.counts
        lines.push(
            table(
                ["Показатель", "Значение"],
                [
                    ["Требований", c.requirements],
                    ["Дефектов (High)", `${c.findings} (${c.high_findings})`],
                    ["Рисков", c.risks],
                    ["Открытых вопросов", c.questions ?? manifest.open_questions.length],
                    ["Epic / Task", `${c.epics} / ${c.tasks}`],
                    ["Заблокированных задач", c.blocked_tasks ?? 0],
                    ["Сьютов / кейсов", `${c.suites} / ${c.cases}`],
                    ["Позитивных / негативных кейсов", `${c.positive_cases ?? 0} / ${c.negative_cases ?? 0}`],
                    ["Опубликовано Jira / Qase", `${c.published_jira ?? 0} / ${c.published_qase ?? 0}`],
                    ["Отложено Jira / Qase", `${c.deferred_jira ?? 0} / ${c.deferred_qase ?? 0}`]
                ]
            )
        )
        lines.push("")
        lines.push("## 3. Покрытие")
        lines.push("")
        lines.push(
            table(
                ["Показатель", "Значение"],
                [
                    ["Требований всего", manifest.coverage.requirements_total],
                    ["Покрыто задачами Jira", manifest.coverage.jira_covered],
                    ["Покрыто позитивными тестами", manifest.coverage.qase_positive_covered],
                    ["COVERED", manifest.coverage.covered],
                    ["PARTIAL", manifest.coverage.partial],
                    ["BLOCKED", manifest.coverage.blocked]
                ]
            )
        )
        lines.push("")

        const created = Object.entries(pub?.jira ?? {}).filter(([, entry]) => entry.status === "CREATED")
        const createdQase = Object.entries(pub?.qase ?? {}).filter(([, entry]) => entry.status === "CREATED")
        const deferredJira = Object.entries(pub?.jira ?? {}).filter(([, entry]) => entry.status !== "CREATED")
        const deferredQase = Object.entries(pub?.qase ?? {}).filter(([, entry]) => entry.status !== "CREATED")

        lines.push("## 4. Операции публикации")
        lines.push("")
        lines.push(`* Создано Jira: ${created.length ? created.map(([localId, entry]) => `${localId}=${entry.external_id}`).join(", ") : "—"}`)
        lines.push(`* Создано Qase: ${createdQase.length ? createdQase.map(([localId, entry]) => `${localId}=${entry.external_id}`).join(", ") : "—"}`)
        lines.push(`* Отложено/неуспешно Jira: ${deferredJira.length ? deferredJira.map(([localId, entry]) => `${localId}:${entry.status}`).join(", ") : "—"}`)
        lines.push(`* Отложено/неуспешно Qase: ${deferredQase.length ? deferredQase.map(([localId, entry]) => `${localId}:${entry.status}`).join(", ") : "—"}`)
        lines.push("")
        lines.push("## 5. Открытые вопросы")
        lines.push("")
        if (manifest.open_questions.length) {
            lines.push(
                table(
                    ["ID", "Адресат", "Ссылка", "Вопрос", "Блокирует"],
                    manifest.open_questions.map((item) => [item.id, item.audience, item.ref, item.question, item.blocking ? "да" : "нет"])
                )
            )
        } else {
            lines.push("Открытых вопросов нет.")
        }
        lines.push("")
        lines.push("## 6. Эскалации")
        lines.push("")
        if (manifest.escalations.length) {
            for (const item of manifest.escalations) {
                lines.push(`* **${item.step}** — ${item.problem}. Влияние: ${item.impact}. Нужно: ${item.need}.`)
            }
        } else {
            lines.push("Эскалаций нет.")
        }
        lines.push("")
        lines.push("## 7. Артефакты запуска")
        lines.push("")
        lines.push(table(["ID", "Файл", "Producer", "Статус"], manifest.artifacts.map((item) => [item.id, item.path, item.producer, item.status])))
        lines.push("")
        if (state) {
            lines.push(`Последнее обновление состояния: \`${state.last_updated}\`, шаг \`${state.current_step}\`, status \`${state.status}\`.`)
            lines.push("")
        }
        const file = join(runDir, "reports", "agent_summary.md")
        writeText(file, lines.join("\n"))
        written.push("reports/agent_summary.md")
    }

    if (jira && qase) {
        // быстрый marker-check: данные для публикации собраны
        const issues = jira.issues.length
        const cases = qase.suites.reduce((sum, suite) => sum + suite.cases.length, 0)
        console.log(`ℹ к публикации подготовлено: Jira ${issues}, Qase ${cases}`)
    }

    if (!written.length) fail("нечего рендерить: нет requirements_review.json / traceability.json / manifest.json")
    console.log(`✓ render ${runDir}: ${written.join(", ")}`)
}

function writeText(file, content) {
    mkdirSync(dirname(file), { recursive: true })
    const tmp = `${file}.tmp`
    writeFileSync(tmp, `${content.trimEnd()}\n`, "utf8")
    renameSync(tmp, file)
}

/* ------------------------------------------------------------------ main */

switch (command) {
    case "init":
        init()
        break
    case "validate":
        validate()
        break
    case "trace":
        trace()
        break
    case "render":
        render()
        break
    default:
        fail("использование: node scripts/qa-artifacts.mjs <init|validate|trace|render> <runDir> [опции]")
}
