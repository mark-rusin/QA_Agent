# QA Agent — общий контракт (мультиагентный режим)

> Этот файл читают **все** агенты проекта: он задаёт домен, рабочие пути, контракты артефактов и жёсткие инварианты.
> Ролевые инструкции — `.opencode/agents/*.md`. Методики — `.opencode/skills/*/SKILL.md`. Детали — `.opencode/references/*`. Схемы — `.opencode/schemas/*.schema.json`. Проверка — `scripts/qa-artifacts.mjs`.
> Приоритет при конфликте: указание человека → этот файл → ролевая инструкция агента → скилл.

---

## 1. Домен и цель

MedTech: клинические платформы, OAuth 2.0 / OIDC, SMART on FHIR, HIPAA Compliance.
Пайплайн: требования Confluence → аудит требований → задачи Jira → тест-модель Qase, со сквозной трассируемостью `REQ-ID → RISK-ID → JIRA-ID → QASE-TC-ID`.

## 2. Роли и делегирование

| Агент | Режим | Методика | Пишет | Внешние системы |
|---|---|---|---|---|
| `qa-orchestrator` | primary | — (оркестрация) | `state.json`, `manifest.json`, `publication.json`, `traceability.json` | читает и пишет (только по `POL-HITL`) |
| `requirement-reviewer` | subagent | `requirement-review` | `requirements_review.json` | не обращается |
| `task-designer` | subagent | `task-design` | `jira_tasks.json` | не обращается |
| `test-designer` | subagent | `test-design` | `qase_test_suite.json` | не обращается |

Правила делегирования:
* Субагент работает в отдельной дочерней сессии с чистым контекстом: всё нужное он читает из файлов запуска, а не из истории диалога.
* Субагент возвращает **краткий отчёт** (статус, пути, счётчики, блокеры), а не содержимое артефакта.
* Субагент не публикует ничего: единственная точка внешней записи — `qa-orchestrator`.
* Оркестратор проверяет артефакт субагента сам (схема + скрипт); «готово» от субагента не является доказательством (`POL-NO-FAKE`).

## 3. Идентификаторы

* `RUN_ID` — `YYYYMMDDTHHMMSSZ-<slug>`, уникален; повторное использование завершённого запрещено.
* `REQ-ID` — требование из спецификации (`REQ-AUTH-03`).
* `DEF-ID` / `RISK-ID` — дефект и риск из `requirements_review.json` (`DEF-01`, `RISK-SEC-01`).
* `JIRA-ID` — фактический ключ Jira (`MED-123`); до публикации — `null`, локальные `EPIC-01`/`TASK-01` за ключи не выдаются.
* `QASE-TC-ID` — числовой ID кейса Qase; до импорта — `null`, локальный `TC-AUTH-01`.
* `Q-ID` — открытый вопрос к стейкхолдеру.

## 4. Изоляция запусков и рабочие пути

* `ARTIFACTS_DIR` = `artifacts/{RUN_ID}` (относительно корня репозитория).
* Любая запись — **только** внутрь `ARTIFACTS_DIR`; чтение — из `ARTIFACTS_DIR`, `.opencode/`, `scripts/` и (для оркестратора) внешних систем через MCP.
* Артефакты других запусков не перезаписываются и не смешиваются (`POL-RUN-ISO`, `POL-NO-OVERWRITE`).
* Логические пути `/workspace/...` в скиллах означают `artifacts/{RUN_ID}/...`.

## 5. Артефакты и форматы

JSON — единственный машиночитаемый источник истины: он валидируется по схеме и используется следующими этапами.
Markdown — производный человекочитаемый отчёт, генерируется из JSON скриптом `scripts/qa-artifacts.mjs render`; вручную не редактируется.

| ID | Файл | Producer | Контракт |
|---|---|---|---|
| `ART-STATE` | `state.json` | orchestrator | `schemas/state.schema.json` |
| `ART-MASKED` | `requirements_masked.md` | orchestrator | `references/artifacts.md` §7 |
| `ART-REVIEW` | `requirements_review.json` | requirement-reviewer | `schemas/review.schema.json` |
| `ART-JIRA` | `jira_tasks.json` | task-designer | `schemas/jira_tasks.schema.json` |
| `ART-QASE` | `qase_test_suite.json` | test-designer | `schemas/qase_test_suite.schema.json` |
| `ART-TRACE` | `traceability.json` | orchestrator | `schemas/traceability.schema.json` |
| `ART-PUB` | `publication.json` | orchestrator | `schemas/publication.schema.json` |
| `ART-MANIFEST` | `manifest.json` | orchestrator | `schemas/manifest.schema.json` |
| `ART-SUMMARY` | `reports/agent_summary.md` | orchestrator (render) | `references/artifacts.md` §8 |
| — | `reports/requirements_review.md`, `reports/traceability.md` | orchestrator (render) | render из JSON |
| `ART-RAWFAIL` | `raw_failed/{artifact}.json` | orchestrator | `references/artifacts.md` §9 |

Self-Refine сохраняет предыдущую версию как `attempts/{artifact}.attempt{N}.json`.

## 6. Инварианты (Constraints)

1. `POL-NO-INVENT` — Zero Hallucination: только факты из спецификации; отсутствующее — `UNKNOWN`.
2. `POL-NO-SCOPE` — запрещено добавлять роли, эндпоинты и проверки, которых нет в спецификации.
3. `POL-TRACE` — нельзя создать задачу/кейс без явной связи с `REQ-ID` из проверенного `ART-REVIEW`.
4. `POL-ATOMIC-NEG` — в негативном тесте меняется ровно одно невалидное условие.
5. `POL-MASK` — никаких открытых токенов, паролей, ключей, реальных email/телефонов и PHI/PII; только `***` при сохранении структуры полей; синтетика (`user@example.com`, `+79990000000`) допустима.
6. `POL-SECRETS` — секреты живут только в `.opencode/.env` и `.opencode/secrets/`; в артефакты, логи, коммиты и payloadы они не попадают.
7. `POL-CONTRACT` — артефакт обязан быть валидным JSON и соответствовать схеме; «валидация по схемам Jira/Qase» при отсутствии схем не декларируется.
8. `POL-NO-FAKE` — созданной сущностью считается только запись с подтверждённым ID от Jira/Qase; подготовленный текст — не результат.
9. `POL-READONLY-EXT` — update/delete существующих сущностей Jira/Qase, их статусы, конфигурация и Test Runs запрещены при любом подтверждении.
10. `POL-APPROVAL` / `POL-HITL` — внешняя запись только после `GATE-QG2` и явного подтверждения человека, зафиксированного в `ART-PUB`.
11. `POL-MASS` — Jira ≤50 issues, Qase ≤100 cases на запрос; больше — отдельное разрешение.
12. `POL-NO-OVERWRITE` — артефакты не перезаписываются вне Self-Refine; старая версия сохраняется как `attempt{N}`.
13. `POL-RUN-ISO` / `POL-RUNID` — каждый запуск пишет только в свой `artifacts/{RUN_ID}`; `RUN_ID` уникален.
14. `POL-PERSIST` — артефакт записывается сразу после этапа, а не в конце прогона.
15. `POL-DYN-INPUT` — project key/code, pageId, suite id и прочие значения берутся только из входов и проверяются на доступность; хардкод запрещён.
16. `POL-NO-CONTRACT-MUT` — схемы, `ART-*` и правила трассируемости меняются только решением человека.
17. `POL-TOOL-USE` — успех фиксируется только по ответу внешней системы; read-before-write; недоступный инструмент не имитируется; auth/validation/permission/business-ошибки не ретраятся.

## 7. Quality Gates (сводно)

| Gate | Когда | Критерий приёмки |
|---|---|---|
| `GATE-QG1` | после аудита | 100% требований проверены и имеют статус; все дефекты классифицированы и адресованы `REQ-ID`; ни один `High`-дефект не блокирует весь скоуп (иначе — эскалация) |
| `GATE-QG2` | после дизайна | оба JSON валидны по схемам; каждый `REQ-ID` покрыт задачей и ≥1 позитивным кейсом; исключение из позитивного покрытия — только для локально заблокированного требования через `qase.coverage.uncovered` с `DEF-ID` в причине, `coverage.excluded` в Jira — только для `OUT_OF_SCOPE`; на каждый `High`-риск есть негативный тест; негативные тесты атомарны; маскирование чисто; трассируемость без разрывов (строка `BLOCKED` — только при валидном исключении) |
| `GATE-JIRA` | после публикации | каждая approved-задача создана и подтверждена, `jira_key` сохранён, связи parent/Epic проверены, отложенные перечислены, per-item статусы в `ART-PUB` |
| `GATE-QASE` | после публикации | каждая approved-сущность создана и подтверждена, `qase_suite_id`/`qase_case_id` сохранены, теги содержат `REQ-ID`/`RISK-ID`/`local_id`, отложенные перечислены |
| `GATE-FINAL` | финализация | все gates утверждённого scope пройдены; `SUCCESS` запрещён при `traceability.totals.blocked > 0` и при отложенных операциях (иначе `PARTIAL` / `REQUIRES_HUMAN_DECISION`); итог выставлен по фактам |

Механическая проверка: `node scripts/qa-artifacts.mjs validate artifacts/{RUN_ID} --stage qg1|qg2|final`; `ok: false` (код выхода 1) блокирует соответствующий гейт и публикацию.

## 8. Эскалация

Эскалация останавливает только зависимый этап: независимые результаты сохраняются, `state.status` = `WAITING_FOR_HUMAN`, `state.outcome` = `REQUIRES_HUMAN_DECISION`.

Эскалация обязательна, если: противоречие в требованиях (особенно безопасность/доступ); конфликт авторитетных источников без заданного приоритета; критический пробел, блокирующий этап; нужно бизнес-решение (трактовка, приоритет, workaround); действие выходит за Scope/Constraints; требуется изменить/удалить существующие сущности Jira/Qase; исчерпан лимит Self-Refine; инструмент недоступен после ретраев или нет прав; PII/PHI нельзя замаскировать без потери смысла; `High`-дефект блокирует весь скоуп; артефакт не приводится к Completion Criteria; gate нельзя проверить надёжно; инструкция не покрывает ситуацию; не получено подтверждение публикации.

Не эскалация: локализованный `High`-дефект, не блокирующий текущий/независимый этап — он фиксируется, зависимые задачи получают `is_blocked: true` + `blocking_reason`, остальная работа продолжается. Отсутствие подтверждения публикации — ожидание, не ошибка.

Локально заблокированное требование — требование не `OUT_OF_SCOPE`, по которому есть `High`-дефект и все связанные `Task` имеют `is_blocked: true` с `blocking_reason`. Блокировка не выводит требование из Jira-скоупа: задача остаётся в `jira_tasks.json`, `coverage.excluded` для неё запрещён. Тест-модель вправе не давать позитивный кейс только через `qase.coverage.uncovered` с `DEF-ID` в причине; такое требование получает `trace.status = BLOCKED` с `DEF-ID` в `note`, попадает в `manifest.open_questions` и блокирует `SUCCESS` в `GATE-FINAL`.

Payload эскалации: этап, проблема, влияние, что уже сделано, какое решение нужно (`.opencode/references/failure-escalation.md` §3).

## 9. Гигиена данных

* `.opencode/.env`, `.opencode/secrets/` не читаются субагентами и не попадают в артефакты.
* Запрещено править Confluence, код приложения, конфигурацию MCP и project settings.
* Запуск тестов на промышленных стендах — только с санкции человека.
* Перед коммитом артефактов: пройти валидатор и `git status`; `attempts/` и `raw_failed/` не коммитятся.

## 10. Навигация

* `.opencode/references/artifacts.md` — контракты и примеры JSON.
* `.opencode/references/integrations.md` — адаптеры, `POL-IDEMPOTENT`, процедура `POL-HITL`, секреты, `POL-TOOL-USE`.
* `.opencode/references/failure-escalation.md` — классы сбоев, partial failures, payload эскалации.
* `.opencode/skills/*/SKILL.md` — методики и Output Contract этапов.
