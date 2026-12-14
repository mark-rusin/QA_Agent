---
name: task-design
description: Декомпозиция требований в задачи Jira с двойными Acceptance Criteria и трассировкой REQ/RISK.
---

## 1. Purpose
Скилл `task-design` предназначен для автоматической декомпозиции функциональных требований Confluence и результатов анализа требований (`requirements_review.json`) в структурированный реестр задач для системы **Jira Software** (Epics, Tasks, Sub-tasks).

Скилл гарантирует 100% покрытие бизнес-требований (`REQ-ID`), привязку выявленных рисков (`RISK-ID`), а также формулирование двойных критериев приемки: **Functional BDD Acceptance Criteria** (Given-When-Then) для QA и **Technical Acceptance Criteria** (REST API контракты, DTO, HTTP статус-коды) для разработчиков.

---

## 2. Inputs
* **`requirements_spec`** (Markdown): Замаскированная спецификация `artifacts/{RUN_ID}/requirements_masked.md`.
* **`requirements_review`** (JSON): Артефакт аудита требований `artifacts/{RUN_ID}/requirements_review.json`.
* **`jira_config`** (JSON): Настройки проекта Jira (`project_key`, `epic_link_field`).

---

## 3. Procedure (Алгоритм выполнения)

### Этап 1. Архитектурная декомпозиция (Epics & Tasks)
1.1. Проанализировать функциональные блоки спецификации и выделить логические **Epics** (например, `User Registration & Validation`, `Authentication & 2FA`, `RBAC & ABAC Access Control`, `HIPAA Audit & Logging`).
1.2. В рамках каждого Epic сформировать дочерние **Tasks** по принципу **Single Responsibility** (одна задача — одна изолированная фича или эндпоинт).

### Этап 2. Сборка двойных критериев приемки (Dual Acceptance Criteria)
Для каждой задачи сформировать:
* **Functional AC (BDD / Gherkin):**
  * `Given` (Предпосылки)
  * `When` (Действие пользователя / клиента)
  * `Then` (Ожидаемый результат в UI или ответе системы)
* **Technical AC (для Бэкенд-разработчика):**
  * Целевой REST эндпоинт (`POST /api/v1/...`).
  * Требуемый OAuth2 Scope (`patient/Measurement.read`).
  * Схема валидации DTO / Headers.
  * Точные HTTP Status Codes (`200 OK`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `423 Locked`).

### Этап 3. Маппинг рисков и трассируемость
3.1. Привязать к каждой задаче соответствующие `REQ-ID` и `RISK-ID`.
3.2. Если в `requirements_review.json` задача содержит критический дефект требований (`High`), установить флаг `"is_blocked": true` и добавить блок `blocking_reason`. Задача остаётся в `issues[]`: `coverage.excluded` применяется только к `OUT_OF_SCOPE`, блокировка требование из Jira-скоупа не выводит.

### Этап 4. Валидация контракта артефакта
4.1. Сформировать массив задач в промежуточном формате Output Contract (см. §5).
4.2. Выполнить проверку: JSON парсится, обязательные поля присутствуют, каждый `REQ-ID` существует в спецификации, локальные связи `parent_local_id` разрешаются.
4.3. Маппинг в Jira REST API (создание задач, bulk при доступности) выполняет адаптер (`jira` MCP / `executeWrite`); ключи Jira присваиваются системой и записываются в `jira_key` после публикации, а не выдумываются в артефакте.

---

## 4. Rules & Constraints (Правила и ограничения)

1. **Strict Anti-Hallucination Policy (Запрет додумывания Эпиков и Задач):** Запрещено создавать Epic или Task, не основанный явно на `REQ-ID` из спецификации. Модель не должна выдумывать абстрактные эпики или дополнительные функциональные модули, отсутствующие в ТЗ. Суммарное покрытие артефакта — 100% `REQ-ID` либо явно обоснованные исключения.
2. **Dual AC Rule:** Каждая задача обязана содержать как BDD-критерии для QA, так и технические контракты для бэкенда.
3. **Traceability:** Каждая задача должна быть связана хотя бы с одним `REQ-ID`.
4. **Masking:** Никаких явных Bearer-токенов или паролей в описаниях задач — только `***`.
5. **No Monolithic Tasks:** Каждая задача должна быть выполнима за 1-3 дня одним разработчиком.

---

## 5. Output Contract (Спецификация артефакта)

Результат сохраняется в файл `artifacts/{RUN_ID}/jira_tasks.json` и валидируется по `.opencode/schemas/jira_tasks.schema.json`. Это **промежуточный контракт** для публикации, а не payload Jira Bulk API: `local_id` — внутренний идентификатор артефакта, `jira_key` заполняется адаптером после публикации (до неё — `null`), `parent_local_id` ссылается на `local_id` Epic.

```json
{
  "run_id": "20261213T190000Z-medtech-auth",
  "artifact": "ART-JIRA",
  "version": 1,
  "generated_at": "2026-12-13T19:20:00Z",
  "project_key": "MED",
  "epic_link_field": "parent",
  "totals": { "epics": 1, "tasks": 1, "subtasks": 0, "blocked": 0, "estimate_days": 3 },
  "issues": [
    {
      "issue_type": "Epic",
      "local_id": "EPIC-01",
      "jira_key": null,
      "parent_local_id": null,
      "summary": "Модуль авторизации, сессий и защиты от Brute-Force",
      "description": "Эпик объединяет задачи по реализации входа, выдачи токенов и блокировок (REQ-AUTH-*)",
      "req_ids": ["REQ-AUTH-01", "REQ-AUTH-02", "REQ-AUTH-03"],
      "priority": "High",
      "is_blocked": false,
      "blocking_reason": null,
      "labels": ["run:20261213T190000Z-medtech-auth", "local:EPIC-01", "req:REQ-AUTH-01"]
    },
    {
      "issue_type": "Task",
      "local_id": "TASK-01",
      "jira_key": null,
      "parent_local_id": "EPIC-01",
      "summary": "Реализация эндпоинта аутентификации POST /api/v1/auth/login",
      "description": "Вход по email/телефону, выдача JWT, обработка 401/423",
      "req_ids": ["REQ-AUTH-01", "REQ-AUTH-02"],
      "risk_ids": ["RISK-SEC-04"],
      "priority": "High",
      "estimate_days": 2,
      "is_blocked": false,
      "blocking_reason": null,
      "functional_ac": [
        "Given активный пользователь с валидными учётными данными",
        "When отправлен запрос на вход",
        "Then возвращается HTTP 200 и access/refresh токены"
      ],
      "technical_ac": {
        "endpoint": "POST /api/v1/auth/login",
        "headers": { "Content-Type": "application/json" },
        "status_codes": ["200 OK", "401 Unauthorized", "423 Locked"]
      },
      "labels": ["run:20261213T190000Z-medtech-auth", "local:TASK-01", "req:REQ-AUTH-01", "risk:RISK-SEC-04"]
    }
  ],
  "coverage": { "requirements_total": 3, "covered": 3, "excluded": [] }
}
```

Примечания:
* `project_key` в примере иллюстративен; фактический ключ передаётся во входе и проверяется через `listJiraProjects`.
* `priority` — предлагаемое значение; допустимые значения поля Priority зависят от схемы проекта Jira и маппятся адаптером.
* Ключи вида `MED-123` в артефакте не создаются: их присваивает Jira при публикации.
* `labels` содержат `run:<RUN_ID>` и `local:<local_id>` — без них невозможна дедупликация при публикации.

---

## 6. Completion Criteria (Критерии завершения)
* [x] Файл `artifacts/{RUN_ID}/jira_tasks.json` успешно создан и содержит валидный JSON, соответствующий §5 и схеме.
* [x] 100% требований `REQ-*` покрыты релевантными эпиками и задачами либо имеют явное обоснование исключения.
* [x] Все задачи содержат Functional BDD AC и Technical AC.
* [x] Отсутствуют выдуманные функциональности или не подкрепленные требованиями эпики.