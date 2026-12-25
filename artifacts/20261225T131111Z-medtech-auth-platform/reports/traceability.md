# Матрица трассируемости

> RUN_ID: `20261225T131111Z-medtech-auth-platform`. Сгенерировано из `traceability.json`.

| REQ-ID | RISK-ID | Jira (local=key) | Qase (local=id) | Статус | Комментарий |
|---|---|---|---|---|---|
| REQ-REG-01 | — | TASK-01=— | TC-REG-01=—, TC-REG-05=— | COVERED | дефекты: DEF-15 |
| REQ-REG-02 | RISK-SEC-02 | TASK-01=—, TASK-02=— | TC-REG-02=—, TC-REG-03=—, TC-REG-04=— | COVERED | дефекты: DEF-16 |
| REQ-REG-03 | RISK-SEC-03 | TASK-01=— | TC-REG-06=—, TC-REG-07=—, TC-REG-08=—, TC-REG-09=—, TC-REG-10=—, TC-REG-11=—, TC-REG-12=—, TC-REG-13=— | COVERED | дефекты: DEF-24 |
| REQ-REG-04 | — | TASK-01=—, TASK-02=— | TC-REG-14=—, TC-REG-15=—, TC-REG-16=— | COVERED | дефекты: DEF-17 |
| REQ-AUTH-01 | — | TASK-03=— | TC-AUTH-01=—, TC-AUTH-02=—, TC-AUTH-03=—, TC-AUTH-04=— | COVERED | дефекты: DEF-22, DEF-25 |
| REQ-AUTH-02 | RISK-SEC-01, RISK-ARCH-01 | TASK-03=— | TC-AUTH-05=—, TC-AUTH-06=— | COVERED | дефекты: DEF-07 |
| REQ-AUTH-03 | RISK-SEC-04 | TASK-04=— | TC-AUTH-07=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-08: спецификация не задаёт параметры временной блокировки (порог неудачных попыток, окно подсчёта, длительность, порядок разблокировки), поэтому позитивный приёмочный контракт блокировки нельзя сформулировать без додумывания. В модели — негативный кейс TC-AUTH-07 на код 423 (FACT-LOGIN-STATUS-423) с blocked_by Q-01.; High-дефекты: DEF-08; дефекты: DEF-08 |
| REQ-2FA-01 | — | TASK-05=— | TC-2FA-01=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-25 (противоречие): для ролей ADMIN и SUPPORT_LEAD 2FA обязательна, но контракт POST /api/v1/auth/login при 200 OK сразу возвращает пару токенов и не предусматривает шага OTP и enrollment 2FA. Позитивный контракт обязательной 2FA в спецификации отсутствует. В модели — негативный кейс TC-2FA-01.; High-дефекты: DEF-25; дефекты: DEF-02, DEF-18, DEF-25 |
| REQ-2FA-02 | RISK-SEC-04 | TASK-06=— | TC-2FA-02=— | COVERED | дефекты: DEF-03, DEF-19 |
| REQ-2FA-03 | RISK-2FA-RESET-01 | TASK-07=— | TC-2FA-03=—, TC-2FA-04=— | COVERED | дефекты: DEF-04, DEF-20 |
| REQ-2FA-04 | — | TASK-08=— | TC-2FA-05=— | COVERED | дефекты: DEF-05 |
| REQ-CLINIC-01 | RISK-ABAC-01 | TASK-09=—, TASK-10=—, TASK-11=—, TASK-12=—, TASK-13=— | TC-CLINIC-01=—, TC-CLINIC-02=—, TC-CLINIC-03=—, TC-CLINIC-04=—, TC-CLINIC-05=—, TC-CLINIC-06=—, TC-CLINIC-07=—, TC-CLINIC-08=—, TC-CLINIC-09=—, TC-CLINIC-10=—, TC-CLINIC-11=—, TC-CLINIC-12=—, TC-CLINIC-13=—, TC-CLINIC-14=—, TC-CLINIC-15=— | COVERED | дефекты: DEF-09, DEF-10, DEF-11, DEF-12, DEF-13, DEF-26 |
| REQ-CLINIC-02 | — | TASK-09=—, TASK-11=— | TC-CLINIC-16=—, TC-CLINIC-17=—, TC-CLINIC-18=— | COVERED | — |
| REQ-CLINIC-03 | RISK-ABAC-01 | TASK-14=— | TC-CLINIC-19=—, TC-CLINIC-20=—, TC-CLINIC-21=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-26 (противоречие): REQ-CLINIC-03 требует брать departmentId и doctorId строго из JWT и игнорировать URI/тело, тогда как контракт GET /api/v1/measurements/export задаёт departmentId query-параметром; для POST не описан исход записи чужому пациенту (DEF-01). Позитивный контракт изоляции идентификаторов не проверяем без выбора трактовки. В модели — негативные кейсы TC-CLINIC-19..21.; High-дефекты: DEF-01, DEF-26; дефекты: DEF-01, DEF-14, DEF-23, DEF-26 |
| REQ-AUDIT-01 | RISK-HIPAA-01 | TASK-15=— | TC-AUDIT-01=—, TC-AUDIT-02=— | COVERED | дефекты: DEF-06, DEF-21 |
| REQ-AUDIT-02 | — | TASK-16=— | TC-AUDIT-03=— | COVERED | — |

Итого: 16 требований, COVERED 13, PARTIAL 0, BLOCKED 3.
