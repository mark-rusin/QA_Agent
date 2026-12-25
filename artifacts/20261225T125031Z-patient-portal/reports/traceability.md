# Матрица трассируемости

> RUN_ID: `20261225T125031Z-patient-portal`. Сгенерировано из `traceability.json`.

| REQ-ID | RISK-ID | Jira (local=key) | Qase (local=id) | Статус | Комментарий |
|---|---|---|---|---|---|
| REQ-PORTAL-01 | RISK-SEC-02, RISK-SEC-03, RISK-API-01 | TASK-01=—, TASK-03=—, TASK-04=— | TC-AUTH-01=—, TC-AUTH-02=—, TC-AUTH-03=—, TC-AUTH-04=—, TC-SEC-01=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-08 (Contradiction): REQ-PORTAL-01/§2.1 требует OAuth 2.0 Bearer JWT и 401 Unauthorized без валидного access_token, тогда как REQ-PORTAL-02/§2.2 объявляет эндпоинты публичными; High-дефекты DEF-08/DEF-09/DEF-10 делают позитивный приёмочный контракт аутентификации непротиворечиво не определённым (FACT-PORTAL-AUTH-MODEL state=CONTRADICTION, Q-01/Q-08). Позитивный кейс невозможен без выбора трактовки; в модели — негативные кейсы, документирующие оба кандидата ожидания.; High-дефекты: DEF-01, DEF-08, DEF-09, DEF-10; дефекты: DEF-01, DEF-02, DEF-03, DEF-05, DEF-06, DEF-08, DEF-09, DEF-10 |
| REQ-PORTAL-02 | RISK-SEC-01, RISK-API-01 | TASK-02=—, TASK-03=—, TASK-04=— | TC-AUTH-01=—, TC-AUTH-02=—, TC-AUTH-04=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-08 (Contradiction): REQ-PORTAL-02 объявляет эндпоинты публичными (чтение профиля и медицинских документов без заголовка Authorization), что прямо противоречит REQ-PORTAL-01/§2.1 (Bearer JWT, 401 Unauthorized) — High-дефекты DEF-08/DEF-09/DEF-10, FACT-PORTAL-AUTH-MODEL state=CONTRADICTION, Q-01/Q-08. Проверяемый позитивный приёмочный контракт не определён; в модели — негативные кейсы, документирующие оба кандидата ожидания.; High-дефекты: DEF-08, DEF-09, DEF-10; дефекты: DEF-05, DEF-06, DEF-08, DEF-09, DEF-10 |
| REQ-PORTAL-03 | RISK-AUDIT-01 | TASK-05=— | TC-AUDIT-01=—, TC-AUDIT-02=—, TC-AUDIT-03=— | COVERED | дефекты: DEF-04, DEF-07 |

Итого: 3 требования, COVERED 1, PARTIAL 0, BLOCKED 2.
