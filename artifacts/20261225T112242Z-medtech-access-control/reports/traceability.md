# Матрица трассируемости

> RUN_ID: `20261225T112242Z-medtech-access-control`. Сгенерировано из `traceability.json`.

| REQ-ID | RISK-ID | Jira (local=key) | Qase (local=id) | Статус | Комментарий |
|---|---|---|---|---|---|
| REQ-REG-01 | — | TASK-01=— | TC-REG-01=— | COVERED | дефекты: DEF-25, DEF-26 |
| REQ-REG-02 | RISK-PRIV-01 | TASK-02=— | TC-REG-02=—, TC-REG-03=—, TC-REG-04=—, TC-REG-05=— | COVERED | дефекты: DEF-36 |
| REQ-REG-03 | RISK-SEC-04 | TASK-03=— | TC-REG-06=—, TC-REG-07=—, TC-REG-08=—, TC-REG-09=—, TC-REG-10=—, TC-REG-11=—, TC-REG-12=—, TC-REG-13=— | COVERED | дефекты: DEF-08, DEF-37 |
| REQ-REG-04 | RISK-PRIV-01 | TASK-04=— | TC-REG-14=—, TC-REG-15=—, TC-REG-16=—, TC-REG-17=— | COVERED | дефекты: DEF-27, DEF-41 |
| REQ-AUTH-01 | RISK-PRIV-01 | TASK-05=— | TC-AUTH-01=—, TC-AUTH-02=—, TC-AUTH-03=—, TC-AUTH-04=— | COVERED | дефекты: DEF-14, DEF-15, DEF-31 |
| REQ-AUTH-02 | RISK-SEC-02, RISK-SEC-03, RISK-ARCH-01 | TASK-06=— | TC-AUTH-05=—, TC-AUTH-06=—, TC-AUTH-07=— | COVERED | дефекты: DEF-16, DEF-17, DEF-32 |
| REQ-AUTH-03 | RISK-SEC-01 | TASK-07=— | TC-AUTH-08=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-05: лимит неудачных попыток, окно подсчёта и длительность блокировки не заданы (FACT-ATTEMPT-LIMIT/FACT-LOGIN-LOCK-POLICY = NOT_SPECIFIED, Q-01). Проверяемый позитивный контракт отсутствует: детерминированно достичь 423 Locked невозможно без выдумывания порога. Негативные кейсы добавлены: TC-AUTH-03, TC-AUTH-08.; High-дефекты: DEF-05; дефекты: DEF-05, DEF-18 |
| REQ-2FA-01 | — | TASK-08=— | TC-2FA-01=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-09: контракт 2FA отсутствует (нет эндпоинтов и шагов challenge/проверки OTP, кодов ответа в §3); позитивный приёмочный сценарий обязательности 2FA для ADMIN и SUPPORT_LEAD не формулируется без додумывания. Негативный кейс противоречия (§3.2 против REQ-2FA-01) добавлен: TC-2FA-01.; High-дефекты: DEF-09; дефекты: DEF-09, DEF-28, DEF-38 |
| REQ-2FA-02 | RISK-SEC-01 | TASK-09=— | TC-2FA-07=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-01: параметры OTP (длина, срок жизни, лимит попыток ввода, повторная отправка) не заданы (FACT-OTP-POLICY = NOT_SPECIFIED, Q-02), контракт отправки и проверки OTP в спецификации отсутствует; позитивный сценарий доставки OTP не проверяем без додумывания. Негативный кейс перебора OTP добавлен: TC-2FA-07.; High-дефекты: DEF-01; дефекты: DEF-01, DEF-29 |
| REQ-2FA-03 | RISK-SEC-03 | TASK-10=— | TC-2FA-02=—, TC-2FA-03=—, TC-2FA-04=— | COVERED | дефекты: DEF-02, DEF-10, DEF-30 |
| REQ-2FA-04 | — | TASK-11=— | TC-2FA-05=—, TC-2FA-06=— | COVERED | дефекты: DEF-11 |
| REQ-CLINIC-01 | RISK-HIPAA-02, RISK-ARCH-02 | TASK-12=—, TASK-13=—, TASK-14=—, TASK-15=—, TASK-16=— | TC-CLINIC-01=—, TC-CLINIC-02=—, TC-CLINIC-04=—, TC-CLINIC-08=—, TC-CLINIC-03=—, TC-CLINIC-05=—, TC-CLINIC-06=—, TC-CLINIC-07=—, TC-CLINIC-09=—, TC-CLINIC-10=—, TC-CLINIC-11=—, TC-CLINIC-12=—, TC-CLINIC-13=—, TC-CLINIC-14=—, TC-CLINIC-15=—, TC-CLINIC-16=—, TC-CLINIC-17=—, TC-CLINIC-18=—, TC-CLINIC-19=—, TC-CLINIC-20=—, TC-CLINIC-21=— | COVERED | дефекты: DEF-06, DEF-19, DEF-20, DEF-21, DEF-33 |
| REQ-CLINIC-02 | RISK-ABAC-01 | TASK-17=—, TASK-18=— | TC-CLINIC-22=—, TC-CLINIC-23=—, TC-CLINIC-24=—, TC-CLINIC-25=—, TC-CLINIC-26=— | COVERED | дефекты: DEF-07, DEF-22, DEF-23, DEF-34, DEF-40 |
| REQ-CLINIC-03 | RISK-SEC-02 | TASK-19=— | TC-CLINIC-27=—, TC-CLINIC-28=—, TC-CLINIC-29=— | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-24: состав claims JWT (имена, типы, обязательность, кто и когда заполняет doctorId/departmentId) не определён; позитивный приёмочный сценарий извлечения идентификаторов строго из JWT не формулируется без додумывания (усугубляется DEF-23 — не определено поведение списка, и DEF-40 — противоречие по departmentId в URI). Негативные IDOR-кейсы добавлены: TC-CLINIC-27, TC-CLINIC-28, TC-CLINIC-29.; High-дефекты: DEF-24; дефекты: DEF-24, DEF-35, DEF-40 |
| REQ-AUDIT-01 | RISK-HIPAA-01, RISK-HIPAA-02 | TASK-20=— | — | BLOCKED | нет позитивного тест-кейса; исключено из QG2: High-дефект DEF-12: перечень аудируемых событий, состав записи, формат и место хранения не определены (FACT-AUDIT-EVENTS/FACT-AUDIT-RETENTION = NOT_SPECIFIED, Q-07); проверяемый позитивный контракт сервиса аудита отсутствует, критерий «все операции» не операционализируем.; High-дефекты: DEF-12; дефекты: DEF-03, DEF-12, DEF-13, DEF-39 |
| REQ-AUDIT-02 | RISK-UNTRUSTED-01 | TASK-21=— | TC-AUDIT-01=—, TC-AUDIT-02=—, TC-AUDIT-03=— | COVERED | дефекты: DEF-04, DEF-39, DEF-42 |

Итого: 16 требований, COVERED 11, PARTIAL 0, BLOCKED 5.
