---
name: test-design
description: Проектирование тест-кейсов Qase на основе требований и рисков (позитивные, негативные и граничные сценарии).
---

## 1. Purpose
Скилл `test-design` предназначен для автоматического проектирования структурированной тестовой модели и генерации исполняемого набора тест-кейсов (Test Suite) для системы управления тестированием **Qase TMS** на основе бизнес-требований Confluence, контрактов REST API и артефакта аудита требований (`requirements_review.json`).

Скилл обеспечивает 100% покрытие требований (`REQ-ID`) и выявленных рисков (`RISK-ID`), строгое разграничение позитивных, негативных и граничных сценариев, а также гарантирует атомарность негативных проверок.

---

## 2. Inputs
* **`requirements_spec`** (Markdown): Замаскированная спецификация `artifacts/{RUN_ID}/requirements_masked.md`.
* **`requirements_review`** (JSON): Артефакт аудита требований `artifacts/{RUN_ID}/requirements_review.json`.
* **`qase_config`** (JSON): Параметры проекта Qase TMS (`project_code`, `suite_id?` — ID существующего сьюта, если импорт идёт в него).
* **`prompt_playbook_patterns`** *(опционально)*: Паттерны RBAC Pairwise, Few-shot, Self-Verification из `qa-prompt-playbook-v2.md`. Если файл не передан, используются правила этого скилла.

---

## 3. Procedure (Алгоритм выполнения)

### Этап 1. Анализ и выбор техник тест-дизайна
1.1. Проанализировать все требования `REQ-*` и контракты REST API.
1.2. Применить классические техники тест-дизайна:
   * **Equivalence Partitioning (Эквивалентное разделение):** для валидации полей (Email, Password, Phone).
   * **Boundary Value Analysis (Граничные значения):** длина пароля (7, 8, 64, 65 символов), срок жизни токенов (`exp`), лимит попыток ввода пароля.
   * **RBAC/ABAC Pairwise Testing:** пересечение клинических ролей (`INTERN`, `RESIDENT`, `ATTENDING`, `CHIEF`, `ADMIN`) и операций над измерениями (`GET`, `POST`, `PATCH`, `DELETE`, `GET /export`). Платформенные роли `USER` и `SUPPORT_LEAD` проверяются в сценариях 2FA/сброса 2FA отдельно.
   * **State Transition Testing:** сброс 2FA саппортом и ротация Refresh-токенов.

### Этап 2. Проектирование проверок по правилу «Atomic Negative Tests Rule»
2.1. Для каждого негативного сценария менять **строго ОДНУ переменную** (One Mutated Variable):
   * Пример: При проверке недопустимого токена сохранять валидными все остальные поля JSON-тела и заголовков.
2.2. Зафиксировать точные ожидания по HTTP Status Codes:
   * `200 OK` / `201 Created` / `204 No Content` — для валидных бизнес-транзакций.
   * `400 Bad Request` — ошибка валидации полей JSON-тела/Query.
   * `401 Unauthorized` — отсутствие, повреждение или истечение срока действия JWT-токена (`exp`).
   * `403 Forbidden` — нехватка прав роли, недостаточный Scope или доступ к чужому пациенту (`assignedDoctorId != doctorId`).
   * `404 Not Found` — измерение с указанным ID не найдено.
   * `409 Conflict` — регистрация с уже существующим Email/телефоном.
   * `423 Locked` — заблокированный аккаунт при Brute-force.

### Этап 3. Сборка и Self-Verification Qase JSON
3.1. Сформировать древовидную структуру тест-сюитов в Qase TMS (например, `Registration`, `Authentication & 2FA`, `RBAC & ABAC Access Control`, `Measurement CRUD & Validation`, `Audit & HIPAA`).
3.2. Выполнить этап **Self-Verification**:
   * Проверить отсутствие дублирующих проверок.
   * Убедиться в маскировании персональных данных (`***`).
   * Проверить соответствие `qase_test_suite.json` Output Contract: схема обязательна — `.opencode/schemas/qase_test_suite.schema.json`, механическая проверка — `node scripts/qa-artifacts.mjs validate artifacts/{RUN_ID} --stage qg2`.

---

## 4. Rules & Constraints (Правила и ограничения)

1. **Atomic Negative Tests Rule:** Запрещено комбинировать несколько невалидных условий в одном негативном тесте. Одно изменение за один тест.
2. **Strict HTTP Status Code Mapping:** Ожидаемый результат любого API-теста должен содержать точный HTTP Status Code (`200`, `201`, `204`, `400`, `401`, `403`, `404`, `409`, `423`). Запрещено писать размытые формулировки вида «возвращается ошибка».
3. **Traceability Guarantee:** Каждый тест-кейс обязан содержать явные привязки к `REQ-ID`; при наличии связанного риска — к `RISK-ID`.
4. **No Unstated Features:** Запрещено генерировать тесты на функционал, отсутствующий в спецификации.
5. **PII/PHI Sanitization:** Запрещено использовать реальные персональные или медицинские данные в preconditions и тестовых шагах. Все Bearer-токены и API-ключи маскируются `***`.
6. **Exemption Rule:** `coverage.uncovered` — не способ обойти позитивное покрытие. Запись допустима только для локально заблокированного требования: `status` = `DEFECT`/`UNKNOWN`, по `REQ-ID` есть `High`-дефект, все связанные `Task` в `jira_tasks.json` имеют `is_blocked: true` с `blocking_reason`; `reason` обязан содержать `DEF-ID`. Иначе валидатор QG2 отклоняет артефакт.

---

## 5. Output Contract (Спецификация артефакта)

Результат сохраняется в файл `artifacts/{RUN_ID}/qase_test_suite.json` и валидируется по `.opencode/schemas/qase_test_suite.schema.json`. Это **промежуточный контракт**: `local_id` — внутренний идентификатор дерева, `qase_suite_id` / `qase_case_id` заполняются адаптером после импорта (до него — `null`); числовые ID Qase не выдумываются.

```json
{
  "run_id": "20261213T190000Z-medtech-auth",
  "artifact": "ART-QASE",
  "version": 1,
  "generated_at": "2026-12-13T19:40:00Z",
  "project_code": "MEDTECH",
  "suite_target_id": null,
  "totals": {
    "suites": 1,
    "cases": 1,
    "by_type": { "positive": 0, "negative": 1, "boundary": 0 },
    "by_severity": { "critical": 1, "high": 0, "medium": 0, "low": 0 }
  },
  "suites": [
    {
      "local_id": "SUITE-RBAC",
      "qase_suite_id": null,
      "title": "RBAC & ABAC Access Control",
      "description": "Тесты разграничения доступа по ролям и атрибутам (REQ-CLINIC-*)",
      "cases": [
        {
          "local_id": "TC-SEC-01",
          "qase_case_id": null,
          "title": "Проверка запрета доступа роли ADMIN к клиническим данным (PHI)",
          "req_ids": ["REQ-CLINIC-01"],
          "risk_ids": ["RISK-SEC-01"],
          "severity": "critical",
          "priority": "high",
          "type": "negative",
          "automation": "automated",
          "preconditions": "В системе зарегистрирован администратор с Bearer-токеном роли ADMIN (***)",
          "postconditions": "Лог аудита содержит запись попытки несанкционированного доступа",
          "steps": [
            {
              "position": 1,
              "action": "Отправить GET /api/v1/measurements с заголовком Authorization: Bearer <ADMIN_TOKEN>",
              "input_data": "Header Authorization: Bearer ***",
              "expected_result": "HTTP 403 Forbidden. Доступ к клиническим данным запрещен для роли ADMIN."
            }
          ],
          "tags": ["run:20261213T190000Z-medtech-auth", "local:TC-SEC-01", "req:REQ-CLINIC-01", "risk:RISK-SEC-01"]
        }
      ]
    }
  ],
  "coverage": { "requirements_total": 1, "covered": 1, "positive_coverage": 0, "uncovered": [], "high_risks_covered": ["RISK-SEC-01"] },
  "self_verification": {
    "duplicates_checked": true,
    "masking_checked": true,
    "schema_checked": true,
    "atomic_negative_checked": true
  }
}
```

Примечания:
* `project_code` в примере иллюстративен; фактический код передаётся во входе и проверяется через `qase_list {entity: "project"}`.
* `qase_config.suite_id` (если задан) — ID **существующего** сьюта, в который импортируются кейсы; при его отсутствии дерево сьютов создаётся из `suites[]`.
* Значения `severity`/`type` должны соответствовать допустимым значениям Qase проекта; при расхождении адаптер маппит их и фиксирует маппинг в отчёте.
* `tags` содержат `run:<RUN_ID>` и `local:<TC-ID>` — без них невозможна дедупликация при импорте.

---

## 6. Completion Criteria (Критерии завершения)
* [x] Файл `artifacts/{RUN_ID}/qase_test_suite.json` успешно создан, JSON валиден и соответствует §5 и схеме.
* [x] 100% требований `REQ-*` покрыты хотя бы 1 позитивным тест-кейсом, кроме `OUT_OF_SCOPE` и локально заблокированных требований, перечисленных в `coverage.uncovered` с `DEF-ID` в причине; негативные кейсы добавлены для требований с негативными сценариями.
* [x] Все выявленные в `requirements_review.json` риски высокой критичности (`High`) имеют покрывающие негативные проверки.
* [x] Соблюдено правило `Atomic Negative Tests Rule` во всех негативных сценариях.
* [x] Все токены и PII-данные маскированы `***`.