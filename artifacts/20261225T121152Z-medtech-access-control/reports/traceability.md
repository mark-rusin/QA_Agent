# Матрица трассируемости

> RUN_ID: `20261225T121152Z-medtech-access-control`. Сгенерировано из `traceability.json`.

| REQ-ID | RISK-ID | Jira (local=key) | Qase (local=id) | Статус | Комментарий |
|---|---|---|---|---|---|
| REQ-REG-01 | — | TASK-01=— | TC-REG-01=— | COVERED | дефекты: DEF-12 |
| REQ-REG-02 | RISK-SEC-05 | TASK-01=— | TC-REG-01=—, TC-REG-02=—, TC-REG-03=—, TC-REG-04=— | COVERED | дефекты: DEF-13 |
| REQ-REG-03 | — | TASK-01=— | TC-REG-01=—, TC-REG-05=—, TC-REG-06=—, TC-REG-07=—, TC-REG-08=—, TC-REG-09=—, TC-REG-10=—, TC-REG-11=— | COVERED | дефекты: DEF-14 |
| REQ-REG-04 | RISK-SEC-05 | TASK-01=— | TC-REG-01=—, TC-REG-12=—, TC-REG-13=—, TC-REG-14=— | COVERED | — |
| REQ-AUTH-01 | — | TASK-02=— | TC-AUTH-01=—, TC-AUTH-03=—, TC-AUTH-04=— | COVERED | дефекты: DEF-05, DEF-13, DEF-19 |
| REQ-AUTH-02 | RISK-SEC-01, RISK-SEC-03 | TASK-02=— | TC-AUTH-02=—, TC-AUTH-05=—, TC-AUTH-06=—, TC-AUTH-07=—, TC-AUTH-08=— | COVERED | дефекты: DEF-06, DEF-07, DEF-08, DEF-19 |
| REQ-AUTH-03 | RISK-SEC-02 | TASK-03=— | — | BLOCKED | нет позитивного тест-кейса; исключено из QG2: Дефект High DEF-18 (Ambiguity): спецификация не задаёт лимит неудачных попыток, окно подсчёта, длительность блокировки и порядок разблокировки (FACT-BRUTEFORCE-LIMIT, FACT-LOCKOUT-DURATION — NOT_SPECIFIED, Q-01). Позитивный контракт «блокировка при превышении лимита → 423 Locked» проверяем без додумывания невозможен: неизвестно, сколько попыток должно привести к блокировке.; High-дефекты: DEF-18; дефекты: DEF-18 |
| REQ-2FA-01 | — | TASK-04=— | — | BLOCKED | нет позитивного тест-кейса; исключено из QG2: Дефект High DEF-19 (Contradiction): REQ-2FA-01 требует обязательную 2FA для ADMIN и SUPPORT_LEAD, но контракт POST /api/v1/auth/login (§3.2) сразу выдаёт пару токенов (200 OK) без шага OTP-challenge и статусов для незавершённой 2FA. Проверяемого позитивного контракта для обязательной 2FA нет (Q-03); позитивный сценарий невозможен без додумывания.; High-дефекты: DEF-19; дефекты: DEF-09, DEF-15, DEF-19 |
| REQ-2FA-02 | — | TASK-05=— | TC-2FA-01=— | COVERED | дефекты: DEF-03, DEF-16 |
| REQ-2FA-03 | RISK-SEC-04 | TASK-06=— | TC-2FA-02=—, TC-2FA-03=— | COVERED | дефекты: DEF-04, DEF-09 |
| REQ-2FA-04 | RISK-SEC-04 | TASK-07=— | TC-2FA-04=— | COVERED | — |
| REQ-CLINIC-01 | RISK-PRIV-01 | TASK-08=—, TASK-09=—, TASK-10=—, TASK-11=—, TASK-12=— | TC-CLINIC-01=—, TC-CLINIC-02=—, TC-CLINIC-03=—, TC-CLINIC-04=—, TC-CLINIC-05=—, TC-CLINIC-06=—, TC-CLINIC-09=—, TC-CLINIC-10=—, TC-CLINIC-11=—, TC-CLINIC-12=—, TC-CLINIC-13=—, TC-CLINIC-17=—, TC-CLINIC-18=—, TC-CLINIC-19=—, TC-CLINIC-20=— | COVERED | дефекты: DEF-09, DEF-10 |
| REQ-CLINIC-02 | — | TASK-08=—, TASK-10=— | TC-CLINIC-01=—, TC-CLINIC-07=—, TC-CLINIC-08=—, TC-CLINIC-14=—, TC-CLINIC-15=—, TC-CLINIC-16=— | COVERED | дефекты: DEF-01, DEF-11 |
| REQ-CLINIC-03 | RISK-SEC-01 | TASK-13=— | — | BLOCKED | нет позитивного тест-кейса; исключено из QG2: Дефект High DEF-20 (Contradiction): GET /api/v1/measurements/export объявляет query-параметр departmentId, тогда как REQ-CLINIC-03 требует брать departmentId строго из JWT и игнорировать значения из URI. Источник идентификатора и проверяемое поведение не определены (Q-04); дополнительно DEF-01 (patientId из тела не привязан к JWT) и DEF-08 (claims JWT не описаны) не дают наблюдаемого позитивного контракта.; High-дефекты: DEF-01, DEF-20; дефекты: DEF-01, DEF-08, DEF-20 |
| REQ-AUDIT-01 | RISK-COMP-01, RISK-PRIV-01 | TASK-14=— | TC-AUDIT-01=— | COVERED | дефекты: DEF-02, DEF-17 |
| REQ-AUDIT-02 | RISK-COMP-01 | TASK-15=— | TC-AUDIT-02=— | COVERED | — |

Итого: 16 требований, COVERED 13, PARTIAL 0, BLOCKED 3.
