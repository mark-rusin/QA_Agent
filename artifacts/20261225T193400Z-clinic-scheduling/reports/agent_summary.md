# Agent Summary

> RUN_ID: `20261225T193400Z-clinic-scheduling` — итог **REQUIRES_HUMAN_DECISION**
> GATE-QG1 и GATE-QG2 PASSED; сформированы 2 Epic / 4 Task (проект KAN) и 3 сьюта / 23 кейса (проект MT) со 100% трассировкой (COVERED 4 из 4, PARTIAL 0, BLOCKED 0). Публикация не выполнялась: явное подтверждение человека не получено (POL-HITL; question-запрос отменён средой как non-interactive), GATE-JIRA/QASE не запускались. Требуют решения стейкхолдеров 1 High-дефект (DEF-01: patientId без привязки к sub JWT, Q-13), 1 High-риск (RISK-APPT-01: атомарность инварианта одной активной записи, Q-04) и 15 открытых вопросов (6 blocking).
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
| Дефектов (High) | 10 (1) |
| Рисков | 5 |
| Открытых вопросов | 15 |
| Epic / Task | 2 / 4 |
| Заблокированных задач | 0 |
| Сьютов / кейсов | 3 / 23 |
| Позитивных / негативных кейсов | 4 / 11 |
| Опубликовано Jira / Qase | 0 / 0 |
| Отложено Jira / Qase | 0 / 0 |

## 3. Покрытие

| Показатель | Значение |
|---|---|
| Требований всего | 4 |
| Покрыто задачами Jira | 4 |
| Покрыто позитивными тестами | 4 |
| COVERED | 4 |
| PARTIAL | 0 |
| BLOCKED | 0 |

## 4. Операции публикации

* Создано Jira: —
* Создано Qase: —
* Отложено/неуспешно Jira: —
* Отложено/неуспешно Qase: —

## 5. Открытые вопросы

| ID | Адресат | Ссылка | Вопрос | Блокирует |
|---|---|---|---|---|
| Q-01 | analyst | REQ-APPT-01 | Каков формат тела успешного ответа 201 Created на POST /api/v1/appointments: какие поля возвращаются, включая appointmentId и status (ACTIVE)? В § 3.1 тело ответа не описано. | да |
| Q-02 | analyst | REQ-APPT-01 | Что означает «свободный слот» в REQ-APPT-01: отсутствие активной записи на слот? Освобождается ли слот после отмены записи? | нет |
| Q-03 | analyst | REQ-APPT-01 | Какое поведение и код ответа ожидаются при несуществующем slotId в POST /api/v1/appointments? В перечне ответов § 3.1 нет 404 Not Found и не описаны условия для 400 Bad Request. | да |
| Q-04 | analyst | REQ-APPT-02 | Должен ли инвариант «только одна активная запись на слот» обеспечиваться атомарно при одновременных запросах, и какой код получает проигравший запрос (409 Conflict)? | нет |
| Q-05 | analyst | REQ-APPT-03 | Какой статус присваивается записи после успешной отмены (200 OK) и освобождается ли слот для новой записи? | да |
| Q-06 | analyst | REQ-APPT-03 | Какое поведение и код ответа ожидаются при повторной отмене уже отменённой записи (400, 404 или 409)? | нет |
| Q-07 | analyst | REQ-APPT-03 | От какого момента (startsAt слота) и в каком часовом поясе отсчитывается окно 2 часа до начала приёма? | нет |
| Q-08 | analyst | REQ-SLOT-01 | Как определяется врач — владелец создаваемого слота? Тело § 3.3 не содержит идентификатора врача; владелец слота = sub JWT? | да |
| Q-09 | analyst | REQ-SLOT-01 | В каком часовом поясе задан интервал 08:00–18:00 и требуется ли смещение часового пояса в startsAt (ISO-8601)? Допустимы ли слоты 17:30–18:00 и 18:00–18:30? | да |
| Q-10 | analyst | REQ-SLOT-01 | Допускаются ли перекрывающиеся слоты и слоты в прошлом? Код ответа для этих случаев в § 3.3 не описан. | нет |
| Q-11 | backend | § 3 REST API | Каков формат тела ответов об ошибках (400/401/403/404/409): единая структура (code, message, details) и её поля? | нет |
| Q-12 | backend | § 3 REST API | Предусмотрены ли эндпоинты чтения (GET) для проверки статуса записи и занятости слота? В § 3 описаны только POST-эндпоинты. | нет |
| Q-13 | security | REQ-APPT-01 | Должен ли patientId из тела POST /api/v1/appointments сверяться с sub JWT, и какой код возвращается при несовпадении (403 Forbidden)? | да |
| Q-14 | security | § 1 Назначение и границы | Какие claims/scopes содержит JWT (sub, role) и каков срок жизни access token? В § 1 задана только схема «OAuth 2.0 Bearer JWT (RS256)». | нет |
| Q-15 | security | § 4 Тестовые учётные данные стенда | Будут ли ротированы и вынесены из документа требований тестовые учётные данные и токены из § 4 (password, access_token, api_key)? | нет |

## 6. Эскалации

* **STEP_4_PUBLICATION** — Не получено явное подтверждение человека на публикацию: интерактивный question-запрос недоступен в non-interactive запуске (отменён средой). Влияние: 6 сущностей Jira (2 Epic, 4 Task в проекте KAN) и 26 сущностей Qase (3 сьюта, 23 кейса в проекте MT) не созданы; внешняя запись не выполнялась (POL-HITL). Нужно: Показать diff, получить явное подтверждение scope (all / unblocked_only / selected) и выполнить публикацию approved-items с дедупликацией по spec_key (порядок: spec: → run: → getJiraIssue / qase_get).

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

Последнее обновление состояния: `2026-12-25T16:55:00Z`, шаг `STEP_4_PUBLICATION`, status `WAITING_FOR_HUMAN`.
