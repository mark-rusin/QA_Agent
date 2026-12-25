# Факты спецификации (spec_facts)

> RUN_ID: `20261225T131500Z-patient-portal`. Сгенерировано из `spec_facts.json`.

| ID | Категория | Что проверяется | Состояние | Значения | Раздел | Цитата | Q-ID |
|---|---|---|---|---|---|---|---|
| FACT-PORTAL-AUTH-MODEL | other | требования аутентификации для эндпоинтов портала (чтение профиля и медицинских документов) | CONTRADICTION | кандидат 1: OAuth 2.0 Bearer JWT, 401 без валидного access_token (REQ-PORTAL-01, §2.1); кандидат 2: публичный доступ без аутентификации и заголовка Authorization (REQ-PORTAL-02, §2.2) | §1 REQ-PORTAL-01, REQ-PORTAL-02; §2.1; §2.2 | Все эндпоинты портала требуют аутентификации по OAuth 2.0 (Bearer JWT) / Эндпоинты портала являются публичными: чтение профиля и медицинских документов доступно без аутентификации | Q-01, Q-08 |
| FACT-PORTAL-PROFILE-STATUS | http_status | HTTP-ответ GET /api/v1/portal/profile на запрос с валидным Bearer JWT и без него | CONTRADICTION | кандидат 1: 200 OK с валидным Bearer JWT; 401 Unauthorized без валидного access_token (§2.1); кандидат 2: 200 OK без аутентификации (REQ-PORTAL-02) | §2.1 GET /api/v1/portal/profile; §1 REQ-PORTAL-02 | §2.1: Авторизация: обязательна (Bearer JWT). Ответы: 200 OK, 401 Unauthorized. / REQ-PORTAL-02: чтение профиля доступно без аутентификации | Q-01, Q-02 |
| FACT-PORTAL-DOCS-STATUS | http_status | HTTP-ответ GET /api/v1/portal/documents на запрос без заголовка Authorization | CONTRADICTION | кандидат 1: 401 Unauthorized при отсутствии валидного access_token (REQ-PORTAL-01); кандидат 2: 200 OK без аутентификации (§2.2, REQ-PORTAL-02) | §2.2 GET /api/v1/portal/documents; §1 REQ-PORTAL-01 | §2.2: Авторизация: не требуется, эндпоинт публичный. Ответы: 200 OK. / REQ-PORTAL-01: запрос без валидного access_token возвращает 401 Unauthorized | Q-01, Q-02 |
| FACT-PORTAL-AUDIT-LOG | other | фиксация всех обращений к профилю и документам в журнале аудита | FOUND | scope: все обращения к профилю и документам; action: фиксируются в журнале аудита | §1 REQ-PORTAL-03 | Все обращения к профилю и документам фиксируются в журнале аудита. | Q-03 |
| FACT-PORTAL-AUDIT-CONTENT | retention | состав записи журнала аудита и срок хранения записей | NOT_SPECIFIED | — | §1 REQ-PORTAL-03 | — | Q-03, Q-04 |
| FACT-PORTAL-TOKEN-VALIDATION | token_ttl | срок жизни access_token и правила его валидации (подпись, issuer, audience, claims, scopes) | NOT_SPECIFIED | — | §1 REQ-PORTAL-01 | — | Q-05, Q-07 |

Примечание: спецификация не содержит чисел и лимитов кроме HTTP-кодов 200/401. Значения из CONTRADICTION/NOT_SPECIFIED фактов на этапе дизайна не выбираются (POL-NO-INVENT).
