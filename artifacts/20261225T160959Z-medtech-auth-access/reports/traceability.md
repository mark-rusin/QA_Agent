# Матрица трассируемости

> RUN_ID: `20261225T160959Z-medtech-auth-access`. Сгенерировано из `traceability.json`.

| REQ-ID | RISK-ID | Jira (local=key) | Qase (local=id) | Статус | Комментарий |
|---|---|---|---|---|---|
| REQ-REG-01 | — | TASK-01=— | TC-REG-01=—, TC-REG-05=— | COVERED | дефекты: DEF-11 |
| REQ-REG-02 | — | TASK-01=— | TC-REG-01=—, TC-REG-02=—, TC-REG-03=—, TC-REG-04=— | COVERED | — |
| REQ-REG-03 | — | TASK-02=— | TC-REG-01=—, TC-REG-08=—, TC-REG-09=—, TC-REG-10=—, TC-REG-11=—, TC-REG-12=—, TC-REG-13=—, TC-REG-14=— | COVERED | — |
| REQ-REG-04 | — | TASK-02=— | TC-REG-01=—, TC-REG-06=—, TC-REG-07=— | COVERED | — |
| REQ-AUTH-01 | — | TASK-03=— | TC-AUTH-01=—, TC-AUTH-02=—, TC-AUTH-03=—, TC-AUTH-04=— | COVERED | — |
| REQ-AUTH-02 | RISK-OAUTH-01 | TASK-04=— | TC-AUTH-01=—, TC-AUTH-05=—, TC-AUTH-06=— | COVERED | дефекты: DEF-04 |
| REQ-AUTH-03 | RISK-SEC-01 | TASK-05=— | TC-AUTH-07=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: Высокий дефект DEF-05 (High): спецификация не задаёт численный лимит неудачных попыток, окно подсчёта, длительность временной блокировки и механику разблокировки (FACT-ATTEMPT-LIMIT, FACT-LOGIN-LOCK-POLICY — NOT_SPECIFIED, Q-01). Проверяемый позитивный контракт блокировки отсутствует, позитивный приёмочный сценарий невозможен без додумывания. В модели — негативный кейс TC-AUTH-07 (423 Locked по факту FACT-LOGIN-STATUS: locked).; High-дефекты: DEF-05; дефекты: DEF-05 |
| REQ-2FA-01 | — | TASK-06=— | TC-2FA-02=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: Высокий дефект DEF-14 (High, Contradiction): REQ-2FA-01 требует обязательную 2FA для ADMIN и SUPPORT_LEAD, но контракт POST /api/v1/auth/login при 200 OK сразу возвращает пару токенов без шага и эндпоинта проверки OTP (Q-02). Проверяемый позитивный контракт входа с 2FA отсутствует; позитивный сценарий невозможен без додумывания. В модели — негативный кейс TC-2FA-02.; High-дефекты: DEF-14; дефекты: DEF-12, DEF-14 |
| REQ-2FA-02 | RISK-OTP-01 | TASK-07=— | TC-2FA-01=— | COVERED | дефекты: DEF-01 |
| REQ-2FA-03 | — | TASK-08=— | TC-2FA-03=—, TC-2FA-04=—, TC-2FA-05=— | COVERED | дефекты: DEF-02 |
| REQ-2FA-04 | — | TASK-09=— | TC-2FA-06=— | COVERED | — |
| REQ-CLINIC-01 | — | TASK-11=—, TASK-12=—, TASK-13=—, TASK-14=—, TASK-15=— | TC-CLINIC-01=—, TC-CLINIC-02=—, TC-CLINIC-03=—, TC-CLINIC-04=—, TC-CLINIC-05=—, TC-CLINIC-06=—, TC-CLINIC-07=—, TC-CLINIC-08=—, TC-CLINIC-09=—, TC-CLINIC-10=—, TC-CLINIC-11=—, TC-CLINIC-12=—, TC-CLINIC-13=—, TC-CLINIC-14=—, TC-CLINIC-15=—, TC-CLINIC-16=—, TC-CLINIC-17=—, TC-CLINIC-18=—, TC-CLINIC-19=—, TC-CLINIC-20=—, TC-CLINIC-21=—, TC-CLINIC-22=—, TC-CLINIC-23=—, TC-CLINIC-24=—, TC-CLINIC-25=—, TC-CLINIC-26=—, TC-CLINIC-27=—, TC-CLINIC-28=— | COVERED | дефекты: DEF-06, DEF-07, DEF-08, DEF-09, DEF-13 |
| REQ-CLINIC-02 | RISK-IDOR-01 | TASK-11=—, TASK-13=—, TASK-14=—, TASK-15=— | TC-CLINIC-29=—, TC-CLINIC-30=—, TC-CLINIC-31=— | COVERED | — |
| REQ-CLINIC-03 | RISK-IDOR-01 | TASK-10=— | TC-CLINIC-32=—, TC-CLINIC-33=— | COVERED | дефекты: DEF-10, DEF-15 |
| REQ-AUDIT-01 | RISK-AUDIT-01 | TASK-16=— | TC-AUDIT-01=—, TC-AUDIT-02=— | COVERED | дефекты: DEF-03 |
| REQ-AUDIT-02 | — | TASK-17=— | TC-AUDIT-03=— | COVERED | — |

Итого: 16 требований, COVERED 14, PARTIAL 0, BLOCKED 2.
