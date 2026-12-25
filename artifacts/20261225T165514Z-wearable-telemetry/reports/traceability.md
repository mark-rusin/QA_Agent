# Матрица трассируемости

> RUN_ID: `20261225T165514Z-wearable-telemetry`. Сгенерировано из `traceability.json`.

| REQ-ID | RISK-ID | Jira (local=key) | Qase (local=id) | Статус | Комментарий |
|---|---|---|---|---|---|
| REQ-DEV-01 | RISK-PRIV-01 | TASK-01=— | TC-DEV-01=—, TC-DEV-02=—, TC-DEV-03=—, TC-DEV-04=—, TC-DEV-05=—, TC-DEV-06=— | COVERED | дефекты: DEF-02, DEF-03, DEF-04 |
| REQ-MEAS-01 | RISK-SEC-01, RISK-SEC-02, RISK-PRIV-01 | TASK-02=— | TC-MEAS-01=—, TC-MEAS-02=—, TC-MEAS-03=—, TC-MEAS-04=—, TC-MEAS-05=—, TC-MEAS-06=—, TC-MEAS-07=—, TC-MEAS-08=—, TC-MEAS-09=—, TC-MEAS-10=—, TC-MEAS-11=—, TC-MEAS-12=—, TC-MEAS-13=—, TC-MEAS-14=—, TC-MEAS-15=—, TC-MEAS-16=— | COVERED | дефекты: DEF-01, DEF-05, DEF-06 |
| REQ-MEAS-02 | RISK-SEC-04 | TASK-03=— | — | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-07 (Gap): размер допустимого временного окна для measuredAt в спецификации не определён («Размер окна (в минутах) — TBD, не определено», FACT-MEAS-WINDOW state=NOT_SPECIFIED, Q-01), код ответа при отклонении не задан (DEF-08), погрешность времени и будущие значения не описаны (DEF-09). Проверяемого позитивного контракта нет: определить, какое измерение «старше окна», без додумывания значений невозможно — требование локально заблокировано (AGENTS.md §8.1).; High-дефекты: DEF-07; дефекты: DEF-07, DEF-08, DEF-09 |
| REQ-MEAS-03 | RISK-SEC-03 | TASK-04=— | — | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-10 (Gap): лимит частоты запросов и окно rate limiting в спецификации не определены («Лимит запросов и окно — TBD, не определены», FACT-MEAS-RATE-LIMIT state=NOT_SPECIFIED, Q-02), ключ учёта и код ответа при превышении лимита не заданы (DEF-11, DEF-12). Проверяемого позитивного контракта нет: порог превышения лимита и ожидаемый код построить без додумывания значений невозможно — требование локально заблокировано (AGENTS.md §8.1).; High-дефекты: DEF-10; дефекты: DEF-10, DEF-11, DEF-12 |

Итого: 4 требования, COVERED 2, PARTIAL 0, BLOCKED 2.
