# Матрица трассируемости

> RUN_ID: `20261225T120100Z-wearable-telemetry`. Сгенерировано из `traceability.json`.

| REQ-ID | RISK-ID | Jira (local=key) | Qase (local=id) | Статус | Комментарий |
|---|---|---|---|---|---|
| REQ-DEV-01 | RISK-SEC-01, RISK-PRIV-01, RISK-TOKEN-01 | TASK-01=—, TASK-02=— | TC-DEV-01=—, TC-DEV-02=—, TC-DEV-03=—, TC-DEV-04=—, TC-DEV-05=—, TC-DEV-06=—, TC-DEV-07=—, TC-DEV-08=—, TC-DEV-09=—, TC-DEV-10=— | COVERED | дефекты: DEF-05, DEF-06, DEF-07 |
| REQ-MEAS-01 | RISK-SEC-01, RISK-PRIV-01, RISK-BRUTE-01, RISK-TOKEN-01 | TASK-03=—, TASK-04=— | TC-MEAS-01=—, TC-MEAS-02=—, TC-MEAS-03=—, TC-MEAS-04=—, TC-MEAS-05=—, TC-MEAS-06=—, TC-MEAS-07=—, TC-MEAS-08=—, TC-MEAS-09=—, TC-MEAS-10=—, TC-MEAS-11=—, TC-MEAS-12=—, TC-MEAS-13=—, TC-MEAS-14=—, TC-MEAS-15=—, TC-MEAS-16=—, TC-MEAS-17=—, TC-MEAS-18=—, TC-MEAS-19=—, TC-MEAS-20=—, TC-MEAS-21=— | COVERED | дефекты: DEF-01, DEF-08, DEF-09, DEF-12, DEF-14 |
| REQ-MEAS-02 | — | TASK-05=— | TC-LIM-01=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-03: размер допустимого временного окна в минутах не определён (TBD; FACT-MEAS-AGE-WINDOW NOT_SPECIFIED), код ответа при отклонении не задан (DEF-10, Q-01, Q-08) — проверяемый позитивный контракт в спецификации отсутствует, позитивный приёмочный сценарий невозможен без додумывания. В модели — негативный кейс-проба TC-LIM-01 на отклонение заведомо устаревшего измерения.; High-дефекты: DEF-03; дефекты: DEF-03, DEF-10 |
| REQ-MEAS-03 | RISK-BRUTE-01 | TASK-06=— | TC-LIM-02=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-04: лимит запросов и окно rate limiting не определены (TBD; FACT-MEAS-RATE-LIMIT NOT_SPECIFIED), ключ лимита и код ответа не заданы (DEF-11, DEF-13, Q-02) — проверяемый позитивный контракт отсутствует, позитивный приёмочный сценарий невозможен без додумывания. В модели — негативный кейс-проба TC-LIM-02.; High-дефекты: DEF-04; дефекты: DEF-04, DEF-11, DEF-13 |

Итого: 4 требования, COVERED 2, PARTIAL 0, BLOCKED 2.
