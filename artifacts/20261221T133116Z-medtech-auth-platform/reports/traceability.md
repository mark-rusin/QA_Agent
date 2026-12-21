# Матрица трассируемости

> RUN_ID: `20261221T133116Z-medtech-auth-platform`. Сгенерировано из `traceability.json`.

| REQ-ID | RISK-ID | Jira (local=key) | Qase (local=id) | Статус | Комментарий |
|---|---|---|---|---|---|
| REQ-REG-01 | — | TASK-01=—, TASK-05=— | TC-REG-01=—, TC-REG-18=— | COVERED | дефекты: DEF-25, DEF-30 |
| REQ-REG-02 | RISK-SEC-06, RISK-ARCH-01 | TASK-02=— | TC-REG-02=—, TC-REG-03=—, TC-REG-04=—, TC-REG-05=— | COVERED | дефекты: DEF-06, DEF-31, DEF-39, DEF-40 |
| REQ-REG-03 | RISK-SEC-09 | TASK-03=— | TC-REG-06=—, TC-REG-07=—, TC-REG-08=—, TC-REG-09=—, TC-REG-10=—, TC-REG-11=—, TC-REG-12=—, TC-REG-13=— | COVERED | дефекты: DEF-07, DEF-32 |
| REQ-REG-04 | RISK-SEC-06, RISK-ARCH-01 | TASK-04=— | TC-REG-14=—, TC-REG-15=—, TC-REG-16=—, TC-REG-17=— | COVERED | дефекты: DEF-06, DEF-33, DEF-39 |
| REQ-AUTH-01 | — | TASK-06=— | TC-AUTH-01=—, TC-AUTH-02=—, TC-AUTH-03=— | COVERED | дефекты: DEF-27 |
| REQ-AUTH-02 | RISK-SEC-02, RISK-SEC-04, RISK-SEC-07, RISK-SEC-08, RISK-COMPLIANCE-01 | TASK-07=— | TC-AUTH-04=—, TC-AUTH-05=—, TC-AUTH-06=—, TC-AUTH-07=—, TC-AUTH-08=— | COVERED | дефекты: DEF-03, DEF-04, DEF-05, DEF-14, DEF-15, DEF-16, DEF-35 |
| REQ-AUTH-03 | RISK-SEC-01 | TASK-08=— | TC-AUTH-09=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: DEF-17 (High, Gap): не заданы параметры блокировки — порог числа неудачных попыток, окно подсчёта, длительность блокировки и механизм разблокировки (FACT-ATTEMPT-LIMIT NOT_SPECIFIED, Q-01). Позитивный приёмочный сценарий «N попыток → блокировка 423» нельзя сформулировать без выдумывания N; в модели — негативный кейс TC-AUTH-09 на наблюдаемое поведение 423 Locked без числа.; High-дефекты: DEF-17; дефекты: DEF-17 |
| REQ-2FA-01 | RISK-SEC-04 | TASK-09=— | TC-2FA-01=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: DEF-35 (High, Contradiction): требование обязательной 2FA для ADMIN и SUPPORT_LEAD противоречит контракту входа § 3.2 (200 OK сразу с парой токенов, без промежуточного шага/ответа «требуется OTP» и без эндпоинта подтверждения OTP); DEF-34 (High) — роли 2FA не согласованы с матрицей REQ-CLINIC-01. Проверяемого позитивного потока 2FA нет; в модели — негативный кейс TC-2FA-01 (привилегированные роли без OTP не получают токены).; High-дефекты: DEF-34, DEF-35; дефекты: DEF-08, DEF-34, DEF-35 |
| REQ-2FA-02 | RISK-SEC-05 | TASK-10=— | TC-2FA-02=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: DEF-09 (High, Gap): не заданы длина OTP, срок жизни, лимит попыток, cooldown, одноразовость и привязка к сессии; эндпоинт подтверждения OTP в § 3 отсутствует (FACT-OTP-POLICY NOT_SPECIFIED, Q-03). Канал доставки известен (FACT-OTP-CHANNEL: SMS/Telegram), но позитивный контракт доставки и подтверждения непроверяем; в модели — негативный кейс TC-2FA-02 на одноразовость OTP.; High-дефекты: DEF-09; дефекты: DEF-09, DEF-10 |
| REQ-2FA-03 | RISK-2FA-01 | TASK-11=— | TC-2FA-03=—, TC-2FA-04=—, TC-2FA-05=— | PARTIAL | все задачи заблокированы: TASK-11; дефекты: DEF-01, DEF-11 |
| REQ-2FA-04 | RISK-SEC-06 | TASK-12=— | TC-2FA-06=— | COVERED | дефекты: DEF-12 |
| REQ-CLINIC-01 | RISK-SEC-08, RISK-COMPLIANCE-01 | TASK-13=—, TASK-14=—, TASK-15=—, TASK-16=—, TASK-17=— | TC-CLINIC-01=—, TC-CLINIC-02=—, TC-CLINIC-03=—, TC-CLINIC-04=—, TC-CLINIC-05=—, TC-CLINIC-06=—, TC-CLINIC-07=—, TC-CLINIC-08=—, TC-CLINIC-09=—, TC-CLINIC-10=—, TC-CLINIC-11=—, TC-CLINIC-12=—, TC-CLINIC-13=— | COVERED | дефекты: DEF-05, DEF-18, DEF-19, DEF-20, DEF-21, DEF-22, DEF-28, DEF-34, DEF-37 |
| REQ-CLINIC-02 | RISK-SEC-03, RISK-PRIV-01 | TASK-18=— | TC-CLINIC-14=—, TC-CLINIC-15=—, TC-CLINIC-16=— | COVERED | дефекты: DEF-23, DEF-24, DEF-38 |
| REQ-CLINIC-03 | RISK-SEC-03 | TASK-19=— | TC-CLINIC-17=—, TC-CLINIC-18=—, TC-CLINIC-19=— | COVERED | дефекты: DEF-29, DEF-38 |
| REQ-AUDIT-01 | RISK-AUDIT-01 | TASK-20=— | TC-AUDIT-03=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: DEF-13 (High, Gap): не определён контракт аудита — перечень аудируемых событий, схема записи, срок хранения (FACT-AUDIT-RETENTION NOT_SPECIFIED, Q-06), интерфейс доступа к журналу; эндпоинтов профиля и аудита в § 3 нет. Позитивная проверка фиксации операций в сервисе аудита невозможна без додумывания; в модели — негативная проверка TC-AUDIT-03 (отсутствие записи аудита недопустимо, blocked_by DEF-13) и проверки маскирования REQ-AUDIT-02 (TC-AUDIT-01, TC-AUDIT-02).; High-дефекты: DEF-13; дефекты: DEF-02, DEF-13, DEF-36 |
| REQ-AUDIT-02 | RISK-AUDIT-01 | TASK-21=— | TC-AUDIT-01=—, TC-AUDIT-02=— | COVERED | дефекты: DEF-26, DEF-36 |

Итого: 16 требований, COVERED 11, PARTIAL 1, BLOCKED 4.
