# Agent Summary

> RUN_ID: `20261225T160959Z-medtech-auth-access` — итог **REQUIRES_HUMAN_DECISION**
> GATE-QG1 и GATE-QG2 PASSED; артефакты готовы (5 Epic / 17 Task, 5 suites / 63 cases, покрытие COVERED 14, BLOCKED 2). На STEP_4_PUBLICATION человек выбрал «Не публиковать» (2026-12-25) — внешние записи не выполнялись, GATE-JIRA/GATE-QASE NOT_STARTED, GATE-FINAL BLOCKED. Требуются ответы на 14 открытых вопросов (8 блокирующих) и отдельное решение о публикации.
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
| Дефектов (High) | 15 (2) |
| Рисков | 5 |
| Открытых вопросов | 14 |
| Epic / Task | 5 / 17 |
| Заблокированных задач | 2 |
| Сьютов / кейсов | 5 / 63 |
| Позитивных / негативных кейсов | 21 / 38 |
| Опубликовано Jira / Qase | 0 / 0 |
| Отложено Jira / Qase | 0 / 0 |

## 3. Покрытие

| Показатель | Значение |
|---|---|
| Требований всего | 16 |
| Покрыто задачами Jira | 16 |
| Покрыто позитивными тестами | 14 |
| COVERED | 14 |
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
| Q-01 | analyst | REQ-AUTH-03 | Каковы точные значения: лимит неудачных попыток, окно подсчёта, длительность блокировки и механизм разблокировки (автоматический по времени или ручной)? | да |
| Q-02 | analyst | REQ-2FA-01 | Как выполняется 2FA при входе для ролей с обязательной 2FA: какой эндпоинт проверяет OTP, какой статус/ответ возвращает POST /api/v1/auth/login до подтверждения второго фактора? | да |
| Q-03 | analyst | REQ-2FA-02 | Каковы параметры OTP (длина, срок жизни, число попыток ввода, повторная отправка) и правило выбора канала SMS или Telegram-бот (кто выбирает, есть ли fallback)? | да |
| Q-04 | analyst | REQ-AUTH-02 | Каким эндпоинтом обновляется access_token по refresh_token и отзывается сессия; каков формат refresh_token, выполняется ли ротация и какой срок жизни у нового access_token? | да |
| Q-05 | analyst | REQ-AUDIT-01 | Какие именно операции фиксируются в аудите, каковы формат и место хранения записей, срок хранения и кто имеет доступ к журналу аудита? | нет |
| Q-06 | analyst | REQ-CLINIC-01 | Какие права у ролей USER и SUPPORT_LEAD на эндпоинтах measurement-service (и какие OAuth scopes они получают)? Какие конкретно операции входят в «техническую настройку системы» для ADMIN? | да |
| Q-07 | analyst | REQ-2FA-01 | Входит ли роль CHIEF (заведующий отделением) в «врачей», для которых 2FA опциональна, или для неё 2FA обязательна? | нет |
| Q-08 | analyst | REQ-CLINIC-03 | Query-параметр departmentId в GET /api/v1/measurements/export (§3.3.5): должен приниматься и сверяться с JWT, игнорироваться или удаляться из контракта? | да |
| Q-09 | analyst | REQ-CLINIC-01 | Каковы допустимые диапазоны и правила валидации systolic, diastolic, bpm и patientId; каков состав тела PATCH /api/v1/measurements/{id}; какова пагинация и схема ответа GET /api/v1/measurements; как выбирается формат CSV/JSON при экспорте? | нет |
| Q-10 | analyst | REQ-REG-01 | Какая роль присваивается пользователю при регистрации и каким образом назначаются роли (врачи, CHIEF, ADMIN, SUPPORT_LEAD)? | нет |
| Q-11 | backend | REQ-CLINIC-03 | Какие имена и типы claims JWT используются для doctorId, departmentId, роли и OAuth scopes; какие проверки токена обязательны (подпись RS256, exp, aud/iss) и какой код возвращается при истёкшем токене? | да |
| Q-12 | backend | REQ-2FA-03 | Каков REST-контракт сброса 2FA: эндпоинт, способ передачи причины и её валидация, коды ответов при отсутствии причины и при отсутствии роли SUPPORT_LEAD? | да |
| Q-13 | backend | REQ-CLINIC-03 | Проверяется ли patientId из тела POST/PATCH измерения на соответствие ABAC (закреплённый врач / отделение) до выполнения операции, и какой код возвращается при несоответствии? | нет |
| Q-14 | security | REQ-AUDIT-02 | Каков объективный критерий приёмки запрета открытых Bearer-токенов, паролей и PHI/PII в логах: какие логи проверяются, каким инструментом и что считается допустимым форматом маскирования? | нет |

## 6. Эскалации

* **STEP_4_PUBLICATION** — Публикация не подтверждена: человек выбрал «Не публиковать» при запросе подтверждения (POL-HITL).. Влияние: 22 сущности Jira (5 Epic, 17 Task) и 68 сущностей Qase (5 suites, 63 cases) не созданы; GATE-JIRA/GATE-QASE NOT_STARTED, GATE-FINAL BLOCKED.. Нужно: Явное подтверждение публикации с указанием scope (all / unblocked_only / selected) либо корректировка артефактов по открытым вопросам Q-01..Q14..

## 7. Артефакты запуска

| ID | Файл | Producer | Статус |
|---|---|---|---|
| ART-MASKED | requirements_masked.md | qa-orchestrator | OK |
| ART-SPEC | spec_facts.json | qa-orchestrator | OK |
| ART-SECURITY | security_review.json | security-guardrail | OK |
| ART-REVIEW | requirements_review.json | requirement-reviewer | OK |
| ART-JIRA | jira_tasks.json | task-designer | OK |
| ART-QASE | qase_test_suite.json | test-designer | OK |
| ART-TRACE | traceability.json | qa-orchestrator | OK |
| ART-PUB | publication.json | qa-orchestrator | OK |
| ART-SUMMARY | reports/agent_summary.md | qa-orchestrator | OK |

Последнее обновление состояния: `2026-12-25T16:27:30Z`, шаг `STEP_5_FINALIZE`, status `WAITING_FOR_HUMAN`.
