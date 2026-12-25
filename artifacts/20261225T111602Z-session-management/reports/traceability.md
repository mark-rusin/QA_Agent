# Матрица трассируемости

> RUN_ID: `20261225T111602Z-session-management`. Сгенерировано из `traceability.json`.

| REQ-ID | RISK-ID | Jira (local=key) | Qase (local=id) | Статус | Комментарий |
|---|---|---|---|---|---|
| REQ-AUTH-01 | RISK-SEC-01, RISK-JWT-01, RISK-ABAC-01, RISK-AUDIT-01, RISK-SEC-03, RISK-TRANSPORT-01, RISK-OAUTH-01 | TASK-01=—, TASK-02=— | TC-AUTH-01=—, TC-AUTH-02=—, TC-AUTH-03=—, TC-AUTH-04=—, TC-AUTH-05=—, TC-AUTH-06=—, TC-AUTH-11=— | COVERED | дефекты: DEF-01, DEF-02, DEF-03, DEF-04, DEF-05, DEF-13 |
| REQ-AUTH-02 | — | TASK-03=— | — | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-14 (Untestable): требование не содержит измеримой величины времени отклика, перцентиля и условий нагрузки (FACT-AUTH-PERF=NOT_SPECIFIED, Q-03); проверяемый позитивный контракт отсутствует, границы и порог не заданы (boundary_candidates отсутствуют). Позитивный приёмочный сценарий невозможен без додумывания, кейсы не созданы.; High-дефекты: DEF-14; дефекты: DEF-14 |
| REQ-AUTH-03 | RISK-SEC-01, RISK-AUDIT-01, RISK-SEC-03, RISK-ARCH-01, RISK-PRIV-01 | TASK-04=—, TASK-05=— | TC-AUTH-07=—, TC-AUTH-08=—, TC-AUTH-09=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефекты DEF-06, DEF-07: не определены критерии «подозрительной активности» и параметры блокировки (порог, окно, длительность, разблокировка) (FACT-SUSPICIOUS-CRITERIA, FACT-LOCKOUT-POLICY = NOT_SPECIFIED; Q-04, Q-05); проверяемый позитивный контракт отсутствует. В модели — негативные кейсы TC-AUTH-07, TC-AUTH-08, TC-AUTH-09 с blocked_by и без выдуманных кодов.; High-дефекты: DEF-06, DEF-07; дефекты: DEF-05, DEF-06, DEF-07, DEF-08, DEF-09, DEF-12 |
| REQ-AUTH-04 | RISK-ABAC-01, RISK-SEC-02, RISK-TRANSPORT-01 | TASK-06=—, TASK-07=— | TC-AUTH-10=—, TC-AUTH-11=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-10: не определены «контекст пользователя» и матрица «контекст → страница портала», не задан механизм перенаправления (FACT-REDIRECT-CONTEXT-MAP, FACT-REDIRECT-MECHANISM = NOT_SPECIFIED; Q-07, Q-12). Позитивный приёмочный сценарий невозможен без додумывания; в модели — негативные кейсы TC-AUTH-10, TC-AUTH-11 с blocked_by.; High-дефекты: DEF-10; дефекты: DEF-10, DEF-11, DEF-13 |

Итого: 4 требования, COVERED 1, PARTIAL 0, BLOCKED 3.
