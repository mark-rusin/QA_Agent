# Матрица трассируемости

> RUN_ID: `20261225T125713Z-wearable-telemetry`. Сгенерировано из `traceability.json`.

| REQ-ID | RISK-ID | Jira (local=key) | Qase (local=id) | Статус | Комментарий |
|---|---|---|---|---|---|
| REQ-DEV-01 | RISK-OWNER-01 | TASK-01=—, TASK-02=— | TC-DEV-01=—, TC-DEV-02=—, TC-DEV-03=—, TC-DEV-04=—, TC-DEV-05=—, TC-DEV-06=—, TC-DEV-07=— | COVERED | дефекты: DEF-02, DEF-03, DEF-04, DEF-05 |
| REQ-MEAS-01 | RISK-IDOR-01, RISK-AUTHZ-01 | TASK-03=—, TASK-04=— | TC-MEAS-01=—, TC-MEAS-02=—, TC-MEAS-03=—, TC-MEAS-04=—, TC-MEAS-05=—, TC-MEAS-06=—, TC-MEAS-07=—, TC-MEAS-08=—, TC-MEAS-09=—, TC-MEAS-10=—, TC-MEAS-11=—, TC-MEAS-12=—, TC-MEAS-B01=—, TC-MEAS-B02=—, TC-MEAS-B03=—, TC-MEAS-B04=—, TC-MEAS-B05=—, TC-MEAS-B06=—, TC-MEAS-B07=—, TC-MEAS-B08=— | COVERED | дефекты: DEF-01, DEF-05, DEF-06, DEF-07, DEF-08, DEF-13 |
| REQ-MEAS-02 | RISK-TIME-01 | TASK-05=— | TC-FRESH-01=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-09: размер допустимого временного окна в REQ-MEAS-02 указан как TBD («Размер окна (в минутах) — TBD, не определено»), статус отклонения не описан. Проверяемый позитивный контракт в requirements_masked.md отсутствует (FACT-MEAS-AGE-WINDOW, FACT-MEAS-REJECT-STATUS = NOT_SPECIFIED): позитивный приёмочный сценарий нельзя сформулировать без додумывания. В модели — негативный кейс TC-FRESH-01 на наблюдаемое поведение (отклонение устаревшего измерения).; High-дефекты: DEF-09; дефекты: DEF-09, DEF-10, DEF-14 |
| REQ-MEAS-03 | RISK-FLOOD-01 | TASK-06=— | TC-RATE-01=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-11: лимит запросов и окно rate limiting в REQ-MEAS-03 указаны как TBD («Лимит запросов и окно — TBD, не определены»), ответ при превышении не описан. Проверяемый позитивный контракт в requirements_masked.md отсутствует (FACT-MEAS-RATE-LIMIT, FACT-MEAS-RATE-LIMIT-STATUS = NOT_SPECIFIED): позитивный сценарий «в пределах лимита» нельзя построить без додумывания. В модели — негативный кейс TC-RATE-01 на наблюдаемое поведение без числового порога.; High-дефекты: DEF-11; дефекты: DEF-11, DEF-12, DEF-15 |

Итого: 4 требования, COVERED 2, PARTIAL 0, BLOCKED 2.
