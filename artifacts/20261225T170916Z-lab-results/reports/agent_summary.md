# Agent Summary

> RUN_ID: `20261225T170916Z-lab-results` — итог **REQUIRES_HUMAN_DECISION**
> GATE-QG1 и GATE-QG2 PASSED; сформированы 4 Epic / 7 Task (проект KAN) и 5 сьютов / 35 кейсов (проект MT) со 100% трассировкой (COVERED 6 из 6, PARTIAL 0, BLOCKED 0). Публикация не выполнялась: явное подтверждение человека не получено (POL-HITL; question-запрос отменён средой как non-interactive), GATE-JIRA/QASE не запускались. Требуют решения стейкхолдеров 1 High-дефект (DEF-01: выдача GET /api/v1/lab-results без привязки к sub JWT, Q-01), 1 High-риск (RISK-SEC-01) и 12 открытых вопросов (7 blocking).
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
| Требований | 6 |
| Дефектов (High) | 14 (1) |
| Рисков | 4 |
| Открытых вопросов | 12 |
| Epic / Task | 4 / 7 |
| Заблокированных задач | 0 |
| Сьютов / кейсов | 5 / 35 |
| Позитивных / негативных кейсов | 6 / 11 |
| Опубликовано Jira / Qase | 0 / 0 |
| Отложено Jira / Qase | 0 / 0 |

## 3. Покрытие

| Показатель | Значение |
|---|---|
| Требований всего | 6 |
| Покрыто задачами Jira | 6 |
| Покрыто позитивными тестами | 6 |
| COVERED | 6 |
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
| Q-01 | security | REQ-LAB-03 | Как GET /api/v1/lab-results ограничивает выборку результатами текущего пациента (привязка к sub JWT)? Какой ответ (403/404) ожидается при обращении к результату другого пациента? Нужно для проверки отсутствия IDOR и утечки PHI. | да |
| Q-02 | analyst | REQ-LAB-01 | Возвращает ли POST /api/v1/lab-orders идентификатор созданного заказа (orderId) в теле ответа 201 Created? Где клиент получает orderId, обязательный в теле POST /api/v1/lab-results (§ 3.2)? | да |
| Q-03 | analyst | REQ-LAB-01 | Какой HTTP-код и тело ответа ожидаются при вызове эндпоинта с ролью, не указанной в его контракте (например, LAB_TECH для POST /api/v1/lab-orders)? В § 3.1–3.3 код 403 не перечислен. | нет |
| Q-04 | analyst | REQ-LAB-04 | Какое поведение и код ответа ожидаются при повторной отправке результата после истечения окна 24 часа? Включительна ли граница «ровно 24 часа» (отправка в момент creation + 24h)? | да |
| Q-05 | analyst | REQ-LAB-04 | Что считается «попыткой» в лимите «не более 3 попыток»: входит ли первичная отправка, по какому ключу ведётся счёт (заказ, субъект, окно 24 часа), учитываются ли отклонённые попытки с 422? | да |
| Q-06 | analyst | REQ-LAB-04 | Кто и каким действием/эндпоинтом переводит результат в статус VERIFIED? Что возвращает GET /api/v1/lab-results для результата в статусе, отличном от VERIFIED: исключается из списка или ошибка (какой код)? | да |
| Q-07 | analyst | REQ-LAB-02 | Какой HTTP-код ожидается от POST /api/v1/lab-results для несуществующего orderId и для orderId невалидного формата? В перечне ответов § 3.2 нет 404. | да |
| Q-08 | analyst | REQ-LAB-05 | Что операционально означает «заказ архивируется» на уровне API (доступность через GET, приём результата через POST /api/v1/lab-results, коды ответов) и от какой метки времени отсчитываются 364/365 дней? | нет |
| Q-09 | analyst | REQ-LAB-01 | Какие статусы заказа существуют помимо CREATED и какие переходы между ними допустимы (включая статус после архивации)? | нет |
| Q-10 | analyst | REQ-LAB-06 | Как разрешить противоречие REQ-LAB-06: «время жизни access_token — ровно 900 секунд» против «токен с exp <= iat + 900 считается валидным»? Какой токен (exp = iat + 600) валиден; какой код ответа при exp > iat + 900 и при exp == now? | да |
| Q-11 | backend | REQ-LAB-01 | Каков формат тела ответа при ошибках 400/401/422/429 (единая схема: поля code/message/details) и каков код для невалидного параметра offset? | нет |
| Q-12 | analyst | REQ-LAB-03 | Каков формат тела ответа 200 OK GET /api/v1/lab-results: поля элемента (включая collectedAt и status), структура обёртки и наличие метаданных пагинации (total/limit/offset)? | нет |

## 6. Эскалации

* **STEP_4_PUBLICATION** — Не получено явное подтверждение человека на публикацию: интерактивный question-запрос недоступен в non-interactive запуске (отменён средой). Влияние: 11 сущностей Jira (4 Epic, 7 Task в проекте KAN) и 40 сущностей Qase (5 сьютов, 35 кейсов в проекте MT) не созданы; внешняя запись не выполнялась (POL-HITL). Нужно: Показать diff, получить явное подтверждение scope (all / unblocked_only / selected) и выполнить публикацию approved-items с дедупликацией по spec_key (порядок: spec: → run: → getJiraIssue / qase_get).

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

Последнее обновление состояния: `2026-12-25T18:05:00Z`, шаг `STEP_5_FINALIZE`, status `WAITING_FOR_HUMAN`.
