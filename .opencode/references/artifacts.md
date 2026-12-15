# Artifact Contracts (reference)

> Детализация §5 `.opencode/AGENTS.md`. Читать при создании, чтении или проверке артефакта запуска.
> Все пути — относительно `artifacts/{RUN_ID}`. Контракты — `.opencode/schemas/*.schema.json`; проверка — `node scripts/qa-artifacts.mjs validate artifacts/{RUN_ID}`.
> Менять контракты, схемы и правила трассируемости самостоятельно запрещено (`POL-NO-CONTRACT-MUT`).

---

## 1. Инвентарь

| ID | Файл | Producer | Consumer | Проверка |
|---|---|---|---|---|
| `ART-STATE` | `state.json` | qa-orchestrator | resume, гейты | схема + enum |
| `ART-MASKED` | `requirements_masked.md` | qa-orchestrator | все дизайн-этапы | скан `POL-MASK` |
| `ART-SPEC` | `spec_facts.json` | qa-orchestrator | task-designer, test-designer | схема + `spec_refs` в Qase |
| `ART-REVIEW` | `requirements_review.json` | requirement-reviewer | task-designer, test-designer | `GATE-QG1` + схема |
| `ART-JIRA` | `jira_tasks.json` | task-designer | публикация Jira | `GATE-QG2`/`GATE-JIRA` + схема |
| `ART-QASE` | `qase_test_suite.json` | test-designer | публикация Qase | `GATE-QG2`/`GATE-QASE` + схема |
| `ART-TRACE` | `traceability.json` | qa-orchestrator | человек, публикация | покрытие 100% REQ + схема |
| `ART-PUB` | `publication.json` | qa-orchestrator | resume, аудит | per-item статусы + схема |
| `ART-MANIFEST` | `manifest.json` | qa-orchestrator | человек, итог запуска | `GATE-FINAL` + схема |
| `ART-SUMMARY` | `reports/agent_summary.md` | render | человек | генерируется из `manifest.json` |
| — | `reports/requirements_review.md`, `reports/traceability.md` | render | человек | генерируются из JSON |
| — | `attempts/{artifact}.attempt{N}.json` | qa-orchestrator | разбор Self-Refine | сохраняется до правки |
| `ART-RAWFAIL` | `raw_failed/{artifact}.json` | qa-orchestrator | человек | при исчерпании Self-Refine |

## 2. Правила форматов

* **JSON — единственный машиночитаемый источник истины.** Markdown в `reports/` — производный рендер, вручную не правится: любая правка должна попасть в JSON и быть перерендерена.
* Каждый JSON-артефакт: `run_id`, `artifact` (`ART-*`), `version` (растёт при Self-Refine), `generated_at` (ISO-8601 UTC, `...Z`). Исключение — `state.json` (там `run_id` + `last_updated`).
* Кодировка UTF-8, отступ 2 пробела, ключи `snake_case`, массивы не смешивают типы.
* Неизвестное значение — `null` (не `""`, не `"UNKNOWN"`, не выдуманный ID). Внешние ID (`jira_key`, `qase_suite_id`, `qase_case_id`) до публикации — `null`.
* Все JSON обязаны проходить схему; ошибка схемы блокирует гейт.
* Запрещены незамаскированные секреты и реальные PII/PHI (`POL-MASK`); валидатор сканирует и JSON, и Markdown.
* Артефакты других запусков читать можно, перезаписывать — нельзя (`POL-RUN-ISO`, `POL-NO-OVERWRITE`).

## 3. `state.json` (`ART-STATE`)

Обновляется атомарно при каждом переходе шага и изменении гейта.

| Поле | Значения |
|---|---|
| `run_id` | `YYYYMMDDTHHMMSSZ-<slug>` |
| `current_step` | `STEP_0_MASKING`, `STEP_1_REQUIREMENT_REVIEW`, `STEP_2A_TASK_DESIGN`, `STEP_2B_TEST_DESIGN`, `STEP_3_SUMMARY`, `STEP_4_PUBLICATION`, `STEP_5_FINALIZE` |
| `status` | `NOT_STARTED`, `IN_PROGRESS`, `QUALITY_GATE_CHECK`, `WAITING_FOR_HUMAN`, `DONE`, `FAILED`, `PARTIAL` |
| `outcome` | `NOT_SET`, `SUCCESS`, `PARTIAL`, `FAILED`, `REQUIRES_HUMAN_DECISION` |
| `quality_gate_1`/`quality_gate_2` | `PENDING`, `PASSED`, `FAILED`, `ESCALATED` |
| `publication_gate_jira`/`publication_gate_qase` | `NOT_STARTED`, `PENDING`, `PASSED`, `PARTIAL`, `FAILED` |
| `final_gate` | `PENDING`, `PASSED`, `PARTIAL`, `FAILED`, `BLOCKED` |
| `self_refine_attempts` | `{ requirements_review, jira_tasks, qase_test_suite }`, 0…2 |
| `open_questions` | число записей `UNKNOWN`/вопросов |
| `artifacts_created` | пути относительно `artifacts/{RUN_ID}` |
| `delegations` | `[{ agent, step, status: RUNNING|DONE|BLOCKED|FAILED, session_id, started_at, finished_at }]` |
| `last_updated` | ISO-8601 UTC |

`status` ≠ `outcome`: `DONE` означает «этап завершён», а не «успех».

```json
{
  "run_id": "20261214T120000Z-fixture",
  "current_step": "STEP_2B_TEST_DESIGN",
  "status": "IN_PROGRESS",
  "outcome": "NOT_SET",
  "quality_gate_1": "PASSED",
  "quality_gate_2": "PENDING",
  "publication_gate_jira": "NOT_STARTED",
  "publication_gate_qase": "NOT_STARTED",
  "final_gate": "PENDING",
  "self_refine_attempts": { "jira_tasks": 0, "qase_test_suite": 0 },
  "open_questions": 0,
  "artifacts_created": ["requirements_review.json", "jira_tasks.json"],
  "delegations": [{ "agent": "task-designer", "step": "STEP_2A", "status": "DONE", "session_id": "ses_..." }],
  "last_updated": "2026-12-14T12:05:00Z"
}
```

## 4. `manifest.json` (`ART-MANIFEST`)

Единственный машиночитаемый итог запуска; из него рендерится `reports/agent_summary.md`.

| Блок | Содержание |
|---|---|
| `source` | `type` (`confluence`/`raw_text`), `page_id`, `url`, `masked_file`, `masked_at` |
| `project` | `jira_project_key`, `qase_project_code`, `qase_suite_id` |
| `inputs` | входные параметры запуска (`compliance_standards`, `project_context`, …) |
| `artifacts[]` | `{ id, path, producer, status: OK|MISSING|INVALID|SUPERSEDED }` |
| `gates` | `qg1`, `qg2`, `jira`, `qase`, `final` — те же enum, что в `state.json` |
| `counts` | требования, дефекты (всего/High), риски, вопросы, epics, tasks, blocked, suites, cases, positive/negative, published/deferred |
| `coverage` | `requirements_total`, `jira_covered`, `qase_positive_covered`, `covered`, `partial`, `blocked` |
| `open_questions[]` | `{ id, audience, ref, question, blocking }` |
| `escalations[]` | `{ step, problem, impact, need, done_so_far }` |
| `outcome` / `outcome_reason` | итог и его обоснование по фактам |

Валидатор сверяет `counts`/`coverage` с фактическими массивами артефактов: ручные «красивые» числа не пройдут.

## 5. `publication.json` (`ART-PUB`)

Обязателен при любой внешней записи. Атомарно обновляется **после каждой** операции, а не в конце батча. Источник истины для resume и аудита.

```json
{
  "run_id": "20261214T120000Z-fixture",
  "artifact": "ART-PUB",
  "updated_at": "2026-12-14T12:30:00Z",
  "approvals": {
    "jira": { "approved_by": "user@example.com", "approved_at": "2026-12-14T12:28:00Z", "approved_scope": "unblocked_only", "mode": "create" },
    "qase": { "approved_by": "user@example.com", "approved_at": "2026-12-14T12:28:00Z", "approved_scope": "all", "mode": "create" }
  },
  "jira": {
    "TASK-01": { "external_id": "TEST-11", "type": "Task", "spec_key": "REQ-A-01#login-endpoint", "req_ids": ["REQ-A-01"], "status": "CREATED", "timestamp": "2026-12-14T12:31:00Z" },
    "TASK-02": { "external_id": null, "type": "Task", "spec_key": "REQ-A-02#registration", "req_ids": ["REQ-A-02"], "status": "DEFERRED_BLOCKED", "timestamp": "2026-12-14T12:31:00Z", "error": "blocked by DEF-01 (High)" }
  },
  "qase": {
    "SUITE-A": { "external_id": 7, "type": "suite", "spec_key": "SUITE#registration", "status": "CREATED", "timestamp": "2026-12-14T12:32:00Z" },
    "TC-A-01": { "external_id": null, "type": "case", "spec_key": "REQ-A-01#positive#3f2a91c0", "suite_local_id": "SUITE-A", "req_ids": ["REQ-A-01"], "risk_ids": [], "status": "SKIPPED_DUPLICATE", "timestamp": "2026-12-14T12:32:10Z", "error": "spec_key already exists: external_id 12 (run 20260501T090000Z-medtech-auth)" }
  }
}
```

Per-item статусы (`references/failure-escalation.md` §2): `CREATED`, `SKIPPED_DUPLICATE`, `DEFERRED_BLOCKED`, `FAILED_RETRYABLE`, `FAILED_PERMANENT`, `UNKNOWN`.

`spec_key` — обязательное поле каждой записи (`AGENTS.md` §7.1): бизнес-ключ, по которому выполняется дедупликация при повторном запуске. Для `SKIPPED_DUPLICATE` в `error` указывается, по какому именно ключу найдено совпадение (`spec_key already exists` / `run marker already exists`).

Инварианты:
* `CREATED` без `external_id` — ложный успех (`POL-NO-FAKE`), валидатор блокирует.
* Любой не-`CREATED` статус требует `error` с причиной.
* Плоская карта `{"TASK-01": "TEST-11"}` **недопустима**: без `status`/`timestamp`/`req_ids` невозможен resume и `GATE-JIRA`/`GATE-QASE`.
* `approvals` пишутся **до** первой записи; approval не разрешает `update`/`delete` (`POL-READONLY-EXT`).
* `spec_key` обязателен: без него повторный запуск не сможет отличить «новую сущность» от «уже созданной в прошлом прогоне» и создаст дубликат.

## 6. `traceability.json` (`ART-TRACE`)

| Поле | Содержание |
|---|---|
| `rows[]` | `req_id`, `risk_ids[]`, `jira{local_ids[], keys[]}`, `qase{local_ids[], ids[]}`, `status`, `note` |
| `status` | `COVERED` (задача + кейс), `PARTIAL` (покрытие неполное), `BLOCKED` (с причиной в `note`) |
| `totals` | `requirements`, `covered`, `partial`, `blocked` |

До публикации `keys`/`ids` — `null`; после — фактические значения (`TASK-01` = `TEST-11`, `TC-A-01` = `1`).
Строки строятся по требованиям **in-scope**; `OUT_OF_SCOPE` не трассируются. Генератор: `node scripts/qa-artifacts.mjs trace artifacts/{RUN_ID}` (детерминированно, руками не собирается).

```json
{
  "run_id": "20261214T120000Z-fixture",
  "artifact": "ART-TRACE",
  "generated_at": "2026-12-14T12:40:00Z",
  "rows": [
    {
      "req_id": "REQ-A-01",
      "risk_ids": [],
      "jira": { "local_ids": ["TASK-01"], "keys": ["TEST-11"] },
      "qase": { "local_ids": ["TC-A-01"], "ids": [1] },
      "status": "COVERED",
      "note": null
    }
  ],
  "totals": { "requirements": 1, "covered": 1, "partial": 0, "blocked": 0 }
}
```

## 7. `requirements_masked.md` (`ART-MASKED`)

Снимок входа после маскирования; единый источник текста для всех дизайн-этапов.

* Заголовок: `run_id`, источник (`confluence_page_url`/`page_id` или `raw_text`), время маскирования.
* Структура требований и имена полей сохранены; чувствительные значения → `***` (например, `phone: "+7999***"`).
* Журнал маскирования: категории данных без значений.
* Текст требований не редактируется по существу — только маскируется. Пересоздаётся только в новом `run_id`.
* Сканер `validate` исключает из проверки `POL-MASK` блок под заголовком, содержащим «журнал маскирования» (до следующего заголовка того же уровня). Это осознанное исключение для самого журнала: реальные значения там не хранятся, но синтетические примеры и названия категорий раньше давали ложные срабатывания. Строки вне журнала проверяются полностью, включая E.164-телефоны любого кода страны.

## 7.1. `spec_facts.json` (`ART-SPEC`)

Извлечённые из `requirements_masked.md` проверяемые факты: длины, коды, лимиты, TTL — с цитатой и состоянием `FOUND` / `NOT_SPECIFIED` / `CONTRADICTION`. Полная процедура — `.opencode/references/spec-facts.md`; схема — `spec_facts.schema.json`.

* Producer — qa-orchestrator (фаза маскирования), consumer — `task-designer` и `test-designer`.
* Назначение — устранить вторую истину: конкретные значения не живут в инструкциях агентов, только в спецификации.
* Каждая граница и ожидаемый код в `qase_test_suite.json` ссылаются на `FACT-*` через `spec_refs[]`; валидатор проверяет, что `fact_id` существует, его `state` = `FOUND`, а кейс не использует значение из `NOT_SPECIFIED` факта.
* Пустого файла «для галочки» не бывает: если спецификация не описывает ни одной границы/кода — файл содержит `facts` с `state: NOT_SPECIFIED`, и это видно в отчёте.

## 8. `reports/` (производные документы)

| Файл | Источник | Обязательные блоки |
|---|---|---|
| `reports/requirements_review.md` | `requirements_review.json` | scope, матрица дефектов, реестр рисков, вопросы по адресатам, реестр требований, вывод `GATE-QG1` |
| `reports/spec_facts.md` | `spec_facts.json` | таблица фактов: ID, категория, состояние, значения, цитата, Q-ID |
| `reports/traceability.md` | `traceability.json` | матрица `REQ → RISK → Jira → Qase`, итоги покрытия |
| `reports/agent_summary.md` | `manifest.json` | outcome, gates, счётчики, покрытие, созданные/отложенные операции, открытые вопросы, эскалации, список артефактов |

Рендер: `node scripts/qa-artifacts.mjs render artifacts/{RUN_ID}`. Ручные правки отчётов запрещены — они исчезнут при следующем рендере.

## 9. `attempts/` и `raw_failed/`

* Перед Self-Refine артефакт копируется в `attempts/{artifact}.attempt{N}.json`; исходная версия не удаляется (`POL-NO-OVERWRITE`).
* После 2 неудачных попыток сырой вывод и текст ошибок пишутся в `raw_failed/{artifact}.json`.
* Оба каталога не коммитятся (`.gitignore`): там могут быть нефильтрованные данные.

## 10. Схемы и проверка

| Схема | Артефакт |
|---|---|
| `state.schema.json` | `state.json` |
| `review.schema.json` | `requirements_review.json` |
| `jira_tasks.schema.json` | `jira_tasks.json` |
| `qase_test_suite.schema.json` | `qase_test_suite.json` |
| `traceability.schema.json` | `traceability.json` |
| `publication.schema.json` | `publication.json` |
| `manifest.schema.json` | `manifest.json` |
| `spec_facts.schema.json` | `spec_facts.json` |

Схемы — часть контракта (`POL-CONTRACT`), а не опциональное дополнение: `validate` первым делом проверяет, что каждая схема присутствует и читается как JSON, и только затем валидирует артефакты. Отсутствующая или повреждённая схема — остановка с кодом 2 и сообщением, какая схема недоступна (пропуска проверки не бывает); число загруженных схем печатается в отчёте (`schemas.loaded`). Сами схемы меняются только решением человека (`POL-NO-CONTRACT-MUT`).

Команды:

```sh
node scripts/qa-artifacts.mjs init artifacts/{RUN_ID} --run-id {RUN_ID} --page-id <id>
node scripts/qa-artifacts.mjs validate artifacts/{RUN_ID} --stage qg1
node scripts/qa-artifacts.mjs trace artifacts/{RUN_ID}
node scripts/qa-artifacts.mjs validate artifacts/{RUN_ID} --stage qg2
node scripts/qa-artifacts.mjs validate artifacts/{RUN_ID} --stage final
node scripts/qa-artifacts.mjs render artifacts/{RUN_ID}
```

`validate` кроме схем проверяет: уникальность `local_id`, разрешимость `parent_local_id`, покрытие `REQ-ID`, наличие негативных тестов на `High`-риски, согласованность счётчиков, per-item статусы публикации, маскирование. Код выхода 1 — гейт не пройден.
