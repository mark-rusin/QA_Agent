# Матрица трассируемости

> RUN_ID: `20261225T130610Z-session-management`. Сгенерировано из `traceability.json`.

| REQ-ID | RISK-ID | Jira (local=key) | Qase (local=id) | Статус | Комментарий |
|---|---|---|---|---|---|
| REQ-AUTH-01 | RISK-SEC-01, RISK-SEC-02 | TASK-01=— | TC-AUTH-01=—, TC-AUTH-02=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: Высокий дефект DEF-01 (Gap): спецификация не определяет контракт запроса POST /api/v1/session/login — схему тела, имена и формат полей логина и пароля, Content-Type (FACT-LOGIN-BODY, FACT-CREDENTIALS-POLICY NOT_SPECIFIED, Q-01). Проверяемый позитивный контракт входа отсутствует: позитивный сценарий нельзя сформулировать без додумывания имён полей; в модели — негативные проверки отказа входа (401 Unauthorized, FACT-LOGIN-STATUS).; High-дефекты: DEF-01; дефекты: DEF-01, DEF-02, DEF-03 |
| REQ-AUTH-02 | RISK-ARCH-01 | TASK-02=— | TC-AUTH-03=— | COVERED | дефекты: DEF-06 |
| REQ-AUTH-03 | RISK-SEC-01 | TASK-03=— | TC-AUTH-04=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: Высокий дефект DEF-07 (Ambiguity): критерии «подозрительной активности» не определены (FACT-SUSPICIOUS-CRITERIA NOT_SPECIFIED, Q-05); порог попыток, окно, длительность блокировки и порядок разблокировки не заданы (FACT-LOCKOUT-POLICY NOT_SPECIFIED, Q-06); канал и содержание уведомления не заданы (FACT-NOTIFICATION-CHANNEL NOT_SPECIFIED, Q-07); код ответа для заблокированной учётной записи не задан (FACT-LOCK-RESPONSE NOT_SPECIFIED, Q-09). Детерминированный позитивный сценарий блокировки невозможен; в модели — негативная проверка входа в заблокированную учётную запись.; High-дефекты: DEF-07; дефекты: DEF-04, DEF-05, DEF-07, DEF-08, DEF-09 |
| REQ-AUTH-04 | — | TASK-04=— | TC-AUTH-05=— | COVERED | дефекты: DEF-10 |

Итого: 4 требования, COVERED 2, PARTIAL 0, BLOCKED 2.
