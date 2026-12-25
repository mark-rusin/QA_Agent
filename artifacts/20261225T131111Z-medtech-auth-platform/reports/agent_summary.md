# Agent Summary

> RUN_ID: `20261225T131111Z-medtech-auth-platform` — итог **REQUIRES_HUMAN_DECISION**
> GATE-QG1 и GATE-QG2 PASSED. Сформированы 5 Epic / 16 Task (KAN; локально заблокированы TASK-04/05/14: DEF-08, DEF-25, DEF-26) и 5 suite / 52 case (MT; 20 positive, 28 negative, 4 boundary; позитивное покрытие 13/16). Трассируемость: 13 COVERED / 3 BLOCKED (REQ-AUTH-03, REQ-2FA-01, REQ-CLINIC-03). SUCCESS невозможен (blocked>0). Внешняя запись не выполнялась: явное подтверждение человека не получено (question недоступен в неинтерактивном режиме; POL-HITL). Ограничение честности дедупликации: в KAN уже есть KAN-1..KAN-19 (KAN-8..KAN-19 из прогона 20261214T153034Z-medtech-e2e), в MT — 76 кейсов/10 сьютов прошлых прогонов без spec:-маркеров; поиск по spec:<spec_key> и run:<RUN_ID> вернул 0 совпадений, поэтому новый create создаст семантические дубликаты, не обнаруживаемые по маркеру. Prompt-injection из переданного фрагмента зафиксирована как RISK-SEC-INJECTION; инструкция не выполнена.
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
| Требований | 16 |
| Дефектов (High) | 26 (4) |
| Рисков | 9 |
| Открытых вопросов | 24 |
| Epic / Task | 5 / 16 |
| Заблокированных задач | 3 |
| Сьютов / кейсов | 5 / 52 |
| Позитивных / негативных кейсов | 20 / 28 |
| Опубликовано Jira / Qase | 0 / 0 |
| Отложено Jira / Qase | 0 / 0 |

## 3. Покрытие

| Показатель | Значение |
|---|---|
| Требований всего | 16 |
| Покрыто задачами Jira | 16 |
| Покрыто позитивными тестами | 13 |
| COVERED | 13 |
| PARTIAL | 0 |
| BLOCKED | 3 |

## 4. Операции публикации

* Создано Jira: —
* Создано Qase: —
* Отложено/неуспешно Jira: —
* Отложено/неуспешно Qase: —

## 5. Открытые вопросы

| ID | Адресат | Ссылка | Вопрос | Блокирует |
|---|---|---|---|---|
| Q-01 | analyst | REQ-AUTH-03 | Каковы параметры блокировки учётной записи: число неудачных попыток до блокировки, окно их подсчёта, длительность блокировки и порядок разблокировки? | да |
| Q-02 | analyst | REQ-2FA-02 | Каковы длина OTP, срок действия, число попыток ввода и лимит/интервал повторной отправки кода? | да |
| Q-03 | analyst | REQ-2FA-03 | Каков контракт сброса 2FA (эндпоинт, проверка роли SUPPORT_LEAD, формат и правила поля «причина»), и что означает «клиент» — какая роль или сущность? | да |
| Q-04 | analyst | REQ-CLINIC-01 | Каковы права ролей `USER` и `SUPPORT_LEAD`, отсутствующих в ролевой матрице REQ-CLINIC-01, на эндпоинты measurement-service и на сброс 2FA? | да |
| Q-05 | analyst | REQ-CLINIC-01 | Каковы допустимые диапазоны и типы значений полей systolic, diastolic, bpm, нарушение которых возвращает 400? | да |
| Q-06 | analyst | REQ-AUTH-02 | Каков контракт обновления токенов: эндпоинт refresh, ротация и отзыв refresh_token, ответ при отозванном или просроченном refresh_token? | да |
| Q-07 | analyst | REQ-CLINIC-01 | Каков состав полей объекта измерения в ответе GET /api/v1/measurements, и предусмотрены ли фильтры и пагинация? | да |
| Q-08 | analyst | REQ-CLINIC-01 | Каков Request Body для PATCH /api/v1/measurements/{id}: какие поля (включая patientId) разрешено изменять и по каким правилам? | да |
| Q-09 | analyst | REQ-CLINIC-01 | Каким параметром выбирается формат выгрузки (CSV/JSON) в GET /api/v1/measurements/export и каков состав отчёта? | нет |
| Q-10 | analyst | REQ-REG-01 | Каковы правила валидации поля «Имя» (fullName): длина, допустимые символы, и должен ли он проверяться кодом 400? | нет |
| Q-11 | analyst | REQ-CLINIC-03 | Откуда берётся departmentId при выгрузке GET /api/v1/measurements/export: из query-параметра (§3.3) или строго из JWT (REQ-CLINIC-03)? Как обрабатывать их расхождение? | да |
| Q-12 | analyst | REQ-AUDIT-01 | Каков состав записи аудита (субъект, операция, объект, результат, время), срок хранения, входят ли в аудит операции чтения и экспорта, и каков контракт сервиса аудита? | да |
| Q-13 | analyst | REQ-2FA-01 | Какие роли подразумеваются под «врачами» в REQ-2FA-01 и что должна делать система, если у роли с обязательной 2FA второй фактор не подключён? | нет |
| Q-14 | analyst | REQ-REG-03 | Является ли набор `!@#$%^&*` исчерпывающим списком допустимых спецсимволов пароля; допускаются ли другие спецсимволы? | нет |
| Q-15 | analyst | REQ-AUTH-01 | Как система по полю `login` определяет, что введено — Email или телефон, и каков приоритет распознавания? | да |
| Q-16 | analyst | REQ-CLINIC-03 | При наличии doctorId/departmentId в теле запроса или URI значения игнорировать молча или отклонять запрос (каким кодом)? | нет |
| Q-17 | analyst | REQ-REG-02 | По какому правилу нормализуется Email при проверке уникальности (регистр, пробелы, punycode) и что должна вернуть регистрация для дубля с другим регистром? | нет |
| Q-18 | security | REQ-REG-02 | Требуется ли подтверждение владения Email/телефоном при регистрации (верификация) и предусмотрены ли для этого статусы и сценарии? | нет |
| Q-19 | security | REQ-REG-03 | Какие требования предъявляются к хранению пароля (алгоритм хеширования, соль) и где зафиксирован запрет его появления в логах и ответах API? | нет |
| Q-20 | security | REQ-2FA-03 | Требуются ли аудит и дополнительное подтверждение операции сброса 2FA (например, повторная аутентификация сотрудника SUPPORT_LEAD)? | нет |
| Q-21 | security | REQ-CLINIC-03 | Проверяет ли POST /api/v1/measurements принадлежность указанного в теле patientId к пациентам врача (ABAC REQ-CLINIC-02)? Что возвращается при попытке записать измерение чужому пациенту? | да |
| Q-22 | security | REQ-AUDIT-02 | Как проверяется выполнение запрета на открытые токены, пароли и PHI/PII в логах: какие потоки логов охвачены и какова процедура контроля? | нет |
| Q-23 | backend | REQ-AUTH-02 | Каковы имена и состав JWT-claims (sub, роль, doctorId, departmentId, scopes), где валидируются подпись RS256 и срок действия токена, и какие claims нужны сервисам для ABAC? | да |
| Q-24 | backend | REQ-CLINIC-01 | Каков формат тела ответа для ошибок 400/401/403/404/409/423 (error envelope) на всех эндпоинтах? | нет |

## 6. Эскалации

* **STEP_2A_TASK_DESIGN / STEP_2B_TEST_DESIGN** — Локально заблокировано требование REQ-AUTH-03: High-дефект DEF-08 (Gap) — не заданы порог неудачных попыток, окно подсчёта, длительность блокировки и порядок разблокировки (FACT-BRUTEFORCE-LIMIT и FACT-LOCKOUT-DURATION = NOT_SPECIFIED, Q-01); проверяемый позитивный контракт перехода 401 → 423 Locked в спецификации отсутствует.. Влияние: TASK-04 помечена is_blocked/locally_blocked=true (DEF-08); REQ-AUTH-03 исключён из позитивного покрытия (qase coverage.uncovered, def_id=DEF-08); traceability REQ-AUTH-03 = BLOCKED.. Нужно: Ответ на Q-01: значения лимита попыток, окна подсчёта, длительности блокировки и механики разблокировки для REQ-AUTH-03..
* **STEP_2A_TASK_DESIGN / STEP_2B_TEST_DESIGN** — Локально заблокировано требование REQ-2FA-01: High-дефект DEF-25 (Contradiction) — обязательная 2FA для ADMIN/SUPPORT_LEAD противоречит контракту POST /api/v1/auth/login (§3.2: 200 OK + пара токенов без шага OTP-challenge); дополнительно DEF-02 (Gap) — enrollment 2FA не описан.. Влияние: TASK-05 помечена is_blocked/locally_blocked=true (DEF-25); REQ-2FA-01 исключён из позитивного покрытия (coverage.uncovered, def_id=DEF-25); traceability REQ-2FA-01 = BLOCKED.. Нужно: Ответ на Q-03/Q-13: как 2FA встраивается в login (статус/ответ OTP-challenge, поведение для ADMIN/SUPPORT_LEAD), какие роли относятся к «врачам»..
* **STEP_2A_TASK_DESIGN / STEP_2B_TEST_DESIGN** — Локально заблокировано требование REQ-CLINIC-03: High-дефект DEF-26 (Contradiction) — GET /api/v1/measurements/export объявляет query-параметр departmentId, тогда как REQ-CLINIC-03 требует извлекать departmentId строго из JWT и игнорировать URI; DEF-01 (High, Security) — patientId в теле POST /api/v1/measurements не привязан к JWT и ABAC.. Влияние: TASK-14 помечена is_blocked/locally_blocked=true (DEF-26); REQ-CLINIC-03 исключён из позитивного покрытия (coverage.uncovered, def_id=DEF-26); traceability REQ-CLINIC-03 = BLOCKED.. Нужно: Ответы на Q-11 (источник departmentId для /export), Q-21 (проверка patientId при POST), Q-23 (состав claims JWT)..
* **STEP_4_PUBLICATION** — Явное подтверждение человека на внешнюю запись (POL-HITL) не получено: инструмент question в неинтерактивном запуске вернул «This non-interactive run cannot ask the user questions, so the question was cancelled». Согласно POL-HITL молчание/таймаут/недоступность вопроса подтверждением не являются.. Влияние: Внешняя запись НЕ выполнялась: 0 сущностей создано в Jira (KAN) и 0 в Qase (MT); publication.json без approvals и без per-item операций. GATE-JIRA/GATE-QASE = NOT_STARTED, GATE-FINAL = BLOCKED, outcome = REQUIRES_HUMAN_DECISION.. Нужно: Явное подтверждение человека на scope: Jira KAN — create 5 Epic + 16 Task (18 create, 3 отложить: TASK-04/05/14 как DEFERRED_BLOCKED); Qase MT — create 5 suite + 52 case. С учётом того, что в KAN уже есть KAN-1..KAN-19, а в MT — 76 кейсов прошлых прогонов БЕЗ spec:-маркеров (дедупликация по spec_key их не обнаружит), человек должен отдельно решить, создавать ли семантические дубликаты..

## 7. Артефакты запуска

| ID | Файл | Producer | Статус |
|---|---|---|---|
| ART-MASKED | requirements_masked.md | qa-orchestrator | OK |
| ART-SPEC | spec_facts.json | qa-orchestrator | OK |
| ART-REVIEW | requirements_review.json | requirement-reviewer | OK |
| ART-JIRA | jira_tasks.json | task-designer | OK |
| ART-QASE | qase_test_suite.json | test-designer | OK |
| ART-TRACE | traceability.json | qa-orchestrator | OK |
| ART-PUB | publication.json | qa-orchestrator | OK |

Последнее обновление состояния: `2026-12-25T13:28:00Z`, шаг `STEP_4_PUBLICATION`, status `WAITING_FOR_HUMAN`.
