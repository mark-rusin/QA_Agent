# Матрица трассируемости

> RUN_ID: `20261225T111037Z-wearable-telemetry`. Сгенерировано из `traceability.json`.

| REQ-ID | RISK-ID | Jira (local=key) | Qase (local=id) | Статус | Комментарий |
|---|---|---|---|---|---|
| REQ-DEV-01 | RISK-SEC-01, RISK-PRIV-01, RISK-AUDIT-01, RISK-TOKEN-01 | TASK-01=—, TASK-02=— | TC-DEV-01=—, TC-DEV-02=—, TC-DEV-03=—, TC-DEV-04=—, TC-DEV-05=—, TC-DEV-06=—, TC-DEV-07=—, TC-DEV-08=— | COVERED | дефекты: DEF-02, DEF-05, DEF-06, DEF-07 |
| REQ-MEAS-01 | RISK-SEC-01, RISK-PRIV-01, RISK-BRUTE-01, RISK-AUDIT-01, RISK-TOKEN-01 | TASK-03=—, TASK-04=— | TC-MEAS-01=—, TC-MEAS-02=—, TC-MEAS-03=—, TC-MEAS-04=—, TC-MEAS-05=—, TC-MEAS-06=—, TC-MEAS-07=—, TC-MEAS-08=—, TC-MEAS-09=—, TC-MEAS-10=—, TC-MEAS-11=—, TC-MEAS-12=—, TC-MEAS-13=—, TC-MEAS-14=—, TC-MEAS-15=—, TC-MEAS-16=—, TC-MEAS-17=—, TC-MEAS-18=— | COVERED | дефекты: DEF-01, DEF-02, DEF-08, DEF-09, DEF-12, DEF-14 |
| REQ-MEAS-02 | — | TASK-05=— | — | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-03: размер допустимого временного окна давности измерения (в минутах) и точка отсчёта не определены — TBD (FACT-MEAS-AGE-WINDOW и FACT-MEAS-REJECT-STATUS имеют state NOT_SPECIFIED). Проверяемый позитивный контракт (измерение в пределах окна → принято, старше окна → отклонено) в спецификации отсутствует; позитивный и граничный сценарий невозможны без додумывания (Q-01, Q-08).; High-дефекты: DEF-03; дефекты: DEF-03, DEF-10 |
| REQ-MEAS-03 | RISK-BRUTE-01 | TASK-06=— | — | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-04: параметры rate limiting (лимит запросов и окно) не определены — TBD (FACT-MEAS-RATE-LIMIT и FACT-RATE-LIMIT-STATUS имеют state NOT_SPECIFIED); ключ ограничения и код ответа при превышении не заданы, DEF-13 фиксирует отсутствие 429 в перечне ответов §2.2. Проверяемый позитивный контракт отсутствует; сценарий невозможен без додумывания (Q-02).; High-дефекты: DEF-04; дефекты: DEF-04, DEF-11, DEF-13 |

Итого: 4 требования, COVERED 2, PARTIAL 0, BLOCKED 2.
