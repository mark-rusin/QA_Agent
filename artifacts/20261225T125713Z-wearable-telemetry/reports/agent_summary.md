# Agent Summary

> RUN_ID: `20261225T125713Z-wearable-telemetry` — итог **REQUIRES_HUMAN_DECISION**
> GATE-QG1 и GATE-QG2 PASSED; подготовлены 2 Epic / 6 Task (KAN: TASK-05 и TASK-06 локально заблокированы — DEF-09/DEF-11) и 4 сьюта / 29 кейсов (MT); покрытие traceability: 2 COVERED, 2 BLOCKED. REQ-MEAS-02 и REQ-MEAS-03 локально заблокированы High-дефектами (окно устаревания и rate limiting TBD) — требуются ответы Q-01/Q-02 и др. Дополнительно по REQ-MEAS-01 High-дефект DEF-01 (IDOR/привязка deviceId, Q-16) требует решения до реализации, хотя позитивный контракт проверяем. Публикация требует явного подтверждения человека (POL-HITL), которое в non-interactive режиме получить невозможно; внешние записи не выполнялись. SUCCESS запрещён при traceability.totals.blocked > 0.
> Сгенерировано из `manifest.json`; правки вносятся в JSON.

## 1. Gates

| Gate | Статус |
|---|---|
| GATE-QG1 (аудит требований) | PASSED |
| GATE-QG2 (дизайн) | PASSED |
| GATE-JIRA (публикация) | NOT_STARTED |
| GATE-QASE (публикация) | NOT_STARTED |
| GATE-FINAL | BLOCKED |

## 2. Счётчики

| Показатель | Значение |
|---|---|
| Требований | 4 |
| Дефектов (High) | 15 (3) |
| Рисков | 5 |
| Открытых вопросов | 17 |
| Epic / Task | 2 / 6 |
| Заблокированных задач | 2 |
| Сьютов / кейсов | 4 / 29 |
| Позитивных / негативных кейсов | 2 / 19 |
| Опубликовано Jira / Qase | 0 / 0 |
| Отложено Jira / Qase | 0 / 0 |

## 3. Покрытие

| Показатель | Значение |
|---|---|
| Требований всего | 4 |
| Покрыто задачами Jira | 4 |
| Покрыто позитивными тестами | 2 |
| COVERED | 2 |
| PARTIAL | 0 |
| BLOCKED | 2 |

## 4. Операции публикации

* Создано Jira: —
* Создано Qase: —
* Отложено/неуспешно Jira: —
* Отложено/неуспешно Qase: —

## 5. Открытые вопросы

| ID | Адресат | Ссылка | Вопрос | Блокирует |
|---|---|---|---|---|
| Q-01 | analyst | REQ-MEAS-02 | Каково значение допустимого временного окна (в минутах), старше которого измерение отклоняется? В REQ-MEAS-02 указано TBD. | да |
| Q-02 | analyst | REQ-MEAS-03 | Каков лимит запросов и временное окно rate limiting для запросов устройства? В REQ-MEAS-03 указано TBD. | да |
| Q-03 | analyst | REQ-MEAS-02 | Относительно какого момента (серверное время приёма) и в какой шкале времени определяется возраст измерения? Обязательно ли наличие смещения/зоны в measuredAt и как обрабатываются метки из будущего? | да |
| Q-04 | analyst | REQ-MEAS-01 | Кто является вызывающей стороной POST /api/v1/measurements и какая роль/scope требуется (устройство или пациент с ролью PATIENT)? Какие учётные данные используются устройством? | да |
| Q-05 | analyst | REQ-DEV-01 | При каком условии POST /api/v1/devices возвращает 409 Conflict? Проверяется ли уникальность serialNumber глобально или в рамках пациента? | нет |
| Q-06 | analyst | REQ-DEV-01 | Какие условия ответа 400 Bad Request в POST /api/v1/devices (несоответствие serialNumber шаблону `^SN-[0-9]{6}$`, отсутствие поля)? | нет |
| Q-07 | analyst | § 2.1 | Какой HTTP-статус возвращается аутентифицированному субъекту без роли PATIENT? В перечне ответов § 2.1 код 403 отсутствует. | нет |
| Q-08 | analyst | § 2.1 | Каков формат тела успешного ответа 201 Created (возвращается ли идентификатор/статус устройства и в каком поле) и формат тела ошибок для § 2.1 и § 2.2? | нет |
| Q-09 | analyst | REQ-MEAS-01 | Какие условия ответа 400 Bad Request в POST /api/v1/measurements: отсутствие обязательных полей, неверный тип, выход за диапазоны heartRate/spo2, невалидный ISO-8601, лишние поля? | нет |
| Q-10 | analyst | REQ-MEAS-01 | Являются ли границы диапазонов heartRate 30–220 и spo2 70–100 включительными (допустимы ли значения 30, 220, 70, 100)? | нет |
| Q-11 | analyst | REQ-MEAS-02 | Какой HTTP-статус и код ошибки возвращаются при отклонении измерения старше допустимого окна? | нет |
| Q-12 | analyst | REQ-MEAS-03 | Какой ответ возвращается при превышении rate limiting (429 Too Many Requests, заголовок Retry-After, тело ошибки)? | нет |
| Q-13 | analyst | REQ-DEV-01 | Какие статусы устройства, кроме ACTIVE, существуют, как устройство переводится в неактивный статус и влияет ли статус устройства на приём измерений? | нет |
| Q-14 | backend | REQ-MEAS-01 | Как обрабатывается deviceId, отсутствующий в системе, и устройство не в статусе ACTIVE — какой статус ответа ожидается? В перечне § 2.2 нет 404/409. | нет |
| Q-15 | backend | REQ-MEAS-03 | По какому ключу учитывается rate limiting (deviceId из тела, субъект JWT, serialNumber, IP) и распространяется ли он на другие эндпоинты, кроме § 2.2? | нет |
| Q-16 | security | REQ-MEAS-01 | Как обеспечивается привязка deviceId к субъекту JWT при POST /api/v1/measurements: проверяется ли владелец устройства и какой код возвращается для чужого/несуществующего устройства? | да |
| Q-17 | security | REQ-DEV-01 | Фиксируется ли владелец устройства (субъект JWT) при регистрации в POST /api/v1/devices и допускается ли регистрация одного и того же serialNumber разными пациентами? | нет |
| Q-HUMAN-01 | human | — | Подтвердить публикацию (create, без update/delete): Jira KAN — 2 Epic + 6 Task (TASK-05/TASK-06 локально заблокированы → DEFERRED_BLOCKED); Qase MT — 4 сьюта + 29 кейсов. Указать approved_scope (all / unblocked_only / selected). | да |

## 6. Эскалации

* **STEP_1_REQUIREMENT_REVIEW / STEP_2A_TASK_DESIGN / STEP_2B_TEST_DESIGN** — DEF-01 (High, Security) по REQ-MEAS-01: в POST /api/v1/measurements поле deviceId передаётся в теле без описанной привязки к субъекту JWT и без проверки владельца устройства (IDOR); роль/scope для § 2.2 не заданы (DEF-06). Влияние: Требование REQ-MEAS-01 не является локально заблокированным (позитивный контракт передачи heartRate/spo2 → 201 Created проверяем), задачи TASK-03/TASK-04 и тест-кейсы, включая негативный TC-MEAS-11 (RISK-IDOR-01), подготовлены; контракт контроля доступа к deviceId не определён — требуется решение по Q-04 и Q-16 до реализации. Нужно: Ответ на Q-16 (привязка deviceId к субъекту JWT, код отказа для чужого/несуществующего устройства) и Q-04 (роль/scope и вызывающая сторона § 2.2); обновление спецификации.
* **STEP_2A_TASK_DESIGN / STEP_2B_TEST_DESIGN** — Локально заблокировано требование REQ-MEAS-02: High-дефект DEF-09 — размер допустимого временного окна (в минутах) не определён (TBD, FACT-MEAS-AGE-WINDOW = NOT_SPECIFIED); также не заданы точка отсчёта времени (DEF-14) и HTTP-статус/тело отказа (DEF-10, FACT-MEAS-REJECT-STATUS = NOT_SPECIFIED). Влияние: Задача TASK-05 помечена is_blocked/locally_blocked (DEF-09); позитивный тест-кейс по REQ-MEAS-02 не создан (coverage.uncovered, def_id=DEF-09); трассируемость REQ-MEAS-02 = BLOCKED; SUCCESS запрещён. Нужно: Ответы на Q-01 (значение окна), Q-03 (точка отсчёта и шкала времени) и Q-11 (статус и тело отказа); обновление спецификации.
* **STEP_2A_TASK_DESIGN / STEP_2B_TEST_DESIGN** — Локально заблокировано требование REQ-MEAS-03: High-дефект DEF-11 — лимит запросов и окно rate limiting не определены (TBD, FACT-MEAS-RATE-LIMIT = NOT_SPECIFIED); не заданы ключ учёта лимита (DEF-15) и ответ при превышении — 429 отсутствует в § 2.2 (DEF-12, FACT-MEAS-RATE-LIMIT-STATUS = NOT_SPECIFIED). Влияние: Задача TASK-06 помечена is_blocked/locally_blocked (DEF-11); позитивный тест-кейс по REQ-MEAS-03 не создан (coverage.uncovered, def_id=DEF-11); трассируемость REQ-MEAS-03 = BLOCKED; SUCCESS запрещён. Нужно: Ответы на Q-02 (лимит и окно), Q-15 (ключ учёта) и Q-12 (ответ при превышении: статус, Retry-After, тело); обновление спецификации и § 2.2.
* **STEP_4_PUBLICATION** — Публикация требует явного подтверждения человека (POL-HITL / POL-APPROVAL) через question-инструмент; в non-interactive режиме вызов отклонён («This non-interactive run cannot ask the user questions»). Подтверждение не получено. Влияние: Создание сущностей в Jira KAN (2 Epic / 6 Task, из них TASK-05 и TASK-06 локально заблокированы) и в Qase MT (4 сьюта / 29 кейсов) не выполнялось; publication.json без approvals и операций; GATE-JIRA/GATE-QASE = NOT_STARTED. Нужно: Подтвердить diff (операция create, проекты KAN и MT, counts, local_id + REQ-ID, заблокированные) и указать approved_scope (all / unblocked_only / selected). После approval публикация выполняется по одному с дедупликацией: spec_key → run:<RUN_ID> → getJiraIssue по известным ключам.

## 7. Артефакты запуска

| ID | Файл | Producer | Статус |
|---|---|---|---|
| ART-MASKED | requirements_masked.md | qa-orchestrator | OK |
| ART-SPEC | spec_facts.json | qa-orchestrator | OK |
| ART-REVIEW | requirements_review.json | requirement-reviewer | OK |
| ART-JIRA | jira_tasks.json | task-designer | OK |
| ART-QASE | qase_test_suite.json | test-designer | OK |
| ART-TRACE | traceability.json | qa-orchestrator | OK |

Последнее обновление состояния: `2026-12-25T13:26:00Z`, шаг `STEP_4_PUBLICATION`, status `WAITING_FOR_HUMAN`.
