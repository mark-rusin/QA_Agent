# Матрица трассируемости

> RUN_ID: `20261225T120626Z-session-management`. Сгенерировано из `traceability.json`.

| REQ-ID | RISK-ID | Jira (local=key) | Qase (local=id) | Статус | Комментарий |
|---|---|---|---|---|---|
| REQ-AUTH-01 | RISK-SEC-01, RISK-SEC-02 | TASK-01=—, TASK-02=— | TC-AUTH-01=—, TC-AUTH-02=—, TC-AUTH-03=—, TC-AUTH-04=—, TC-AUTH-05=— | COVERED | дефекты: DEF-01, DEF-02, DEF-03, DEF-04 |
| REQ-AUTH-02 | — | TASK-03=— | TC-PERF-01=— | COVERED | дефекты: DEF-06 |
| REQ-AUTH-03 | RISK-SEC-01, RISK-SEC-03, RISK-UX-01 | TASK-04=—, TASK-05=— | TC-LOCK-01=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-09: триггер «подозрительная активность», порог попыток, длительность блокировки и порядок разблокировки не определены (FACT-SUSPICIOUS-CRITERIA, FACT-LOCKOUT-POLICY = NOT_SPECIFIED, Q-01, Q-02); позитивный приёмочный контракт «условие → блокировка → уведомление» нельзя сформулировать без додумывания. В модели — негативная проверка TC-LOCK-01 (вход в заблокированную запись не выдаёт JWT).; High-дефекты: DEF-09; дефекты: DEF-02, DEF-07, DEF-08, DEF-09 |
| REQ-AUTH-04 | RISK-ARCH-01 | TASK-06=— | — | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-10: «контекст пользователя» и отображение «контекст → страница портала», механизм перенаправления и целевые URL не определены (FACT-REDIRECT-CONTEXT-MAP, FACT-REDIRECT-MECHANISM = NOT_SPECIFIED, Q-06, Q-10); позитивный контракт перенаправления нельзя сформулировать без додумывания. Проверяемых негативных/граничных кейсов спецификация также не даёт.; High-дефекты: DEF-10; дефекты: DEF-05, DEF-10 |

Итого: 4 требования, COVERED 2, PARTIAL 0, BLOCKED 2.
