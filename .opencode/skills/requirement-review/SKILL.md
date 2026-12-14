---
name: requirement-review
description: Анализ и аудит требований к ПО (Confluence / PRD / OpenAPI) с выявлением дефектов, пробелов и рисков безопасности.
---

## 1. Purpose (Назначение и цель)
**Системная компетенция:** Глубинный статический анализ, декомпозиция и критический аудит требований к программному обеспечению (Confluence / PRD / OpenAPI).

**Продуктовая задача:** Автоматическое выявление дефектов документирования (пробелы, противоречия, неоднозначности, неполнота, нетестируемые формулировки, потенциальные уязвимости безопасности и комплаенса) на этапе до передачи требований в разработку и тестирование. Скилл формирует выверенный JSON-артефакт `requirements_review.json` и реестр адресованных вопросов стейкхолдерам.

---

## 2. Inputs (Входные данные и переменные)
* **`confluence_page_content`** *(text / markdown, обязательный)*: Замаскированный текст требований (файл `artifacts/{RUN_ID}/requirements_masked.md`); агент читает файл, а не получает текст в промпте.
* **`project_context`** *(string, обязательный)*: Доменная область и контекст системы (например, *"Единая MedTech-платформа авторизации и доступа к клиническим данным"*).
* **`compliance_standards`** *(array of strings, опциональный)*: Регуляторные стандарты (например, `["HIPAA", "GDPR", "OAuth 2.0 / OIDC", "SMART on FHIR"]`).
* **`sources_map`** *(object, обязательный)*: Карта идентификаторов страниц и разделов для обеспечения трассируемости (`REQ-ID -> Confluence Anchor/Section`).

---

## 3. Procedure (Пошаговый алгоритм выполнения)

Скилл использует паттерн **Critic-Reflection (Generator -> Critic -> Revision)** для предотвращения пропусков скрытых дефектов:

### ЭТАП 1. ИЗВЛЕЧЕНИЕ И СТРУКТУРИРОВАНИЕ (GENERATOR)
1. Извлеки все явные и неявные бизнес-правила, пользовательские сценарии и технические контракты из `confluence_page_content`.
2. Присвой каждому атомарному требованию уникальный системный идентификатор (например, `REQ-REG-01`, `REQ-AUTH-02`, `REQ-CLINIC-01`, `REQ-AUDIT-01`).
3. Сформируй первичный реестр функциональных компонентов, ролевых матриц (RBAC/ABAC) и эндпоинтов REST API.

### ЭТАП 2. КРИТИЧЕСКИЙ АУДИТ И САМОПРОВЕРКА (CRITIC)
Выступи в роли независимого **Senior QA Security Analyst & System Architect**. Проведи перекрестный анализ извлеченного реестра по 6 ключевым критериям качества требований:
1. **Атомарность:** Проверь, содержит ли одно требование ровно одну бизнес-ситуацию или условие.
2. **Полнота:** Проверь наличие граничных условий, лимитов (таймауты, лимиты попыток), вариантов обработки ошибок и описания реакций системы для отрицательных сценариев.
3. **Непротиворечивость:** Сверь бизнес-правила между собой, а также функциональные требования с контрактами REST API и HTTP Status Codes.
4. **Недвусмысленность:** Выяви качественные и неопределенные формулировки (*«быстро»*, *«надежно»*, *«несколько попыток»*, *«соответствующий тип»*), допускающие разное толкование.
5. **Проверяемость (Testability):** Убедись, что для каждого правила можно написать объективный автотест с детерминированным ожидаемым результатом.
6. **Безопасность и Комплаенс:** Проверь изоляцию PHI/PII-данных, правила блокировки Brute-force, валидацию JWT/Scopes, маскирование токенов и аудит-трассировку (HIPAA).

### ЭТАП 3. ФИНАЛЬНАЯ РЕВИЗИЯ И СБОРКА АРТЕФАКТА (REVISION)
1. Классифицируй каждую обнаруженную проблему по категории: `Пробел`, `Неоднозначность`, `Противоречие`, `Нетестируемость`, `Риск безопасности`.
2. Оцени критичность каждой проблемы:
   * **`High`:** Блокирует разработку/тестирование, создает критическую уязвимость (IDOR, утечка PHI) или делает систему неработоспособной.
   * **`Medium`:** Создает неоднозначность алгоритма, отсутствие деталей интерфейсного отклика или некорректный статус-код ошибки.
   * **`Low`:** Минорная неполнота описания, косметические опечатки.
3. Сгруппируй уточняющие вопросы по ролям адресатов (**Системный аналитик**, **Разработчик (Backend/Frontend)**, **Комплаенс / ИБ**).
4. Зафиксируй итоговый результат в артефакте `artifacts/{RUN_ID}/requirements_review.json`.

---

## 4. Rules (Правила и ограничения)
1. **Zero-Hallucination Guardrail:** Используй строго факты из `confluence_page_content`. Если параметр или поведение не описаны, явно ставь статус **`UNKNOWN`** и выноси в открытые вопросы. Запрещено додумывать бизнес-логику!
2. **Абсолютная трассируемость:** Каждое замечание, дефект и вопрос должны содержать точную ссылку на `REQ-ID` или раздел исходного документа.
3. **Безопасность данных (PII/PHI Masking):** Запрещено переносить открытые пароли, секреты и персональные данные в отчет. Используй маскирование `***` или плейсхолдеры.
4. **Запрет модификации источников:** Скилл проводит только чтение и аудит. Исходные требования в Confluence остаются неизменными.

---

## 5. Output Contract (артефакт `requirements_review.json`)

Канонический артефакт — **JSON** `artifacts/{RUN_ID}/requirements_review.json`; схема — `.opencode/schemas/review.schema.json`, проверка — `node scripts/qa-artifacts.mjs validate artifacts/{RUN_ID} --stage qg1`. Markdown-отчёт `reports/requirements_review.md` — производный рендер оркестратора, скилл его не пишет.

| Блок JSON | Обязательное содержание |
|---|---|
| `source` | `type` (`confluence`/`raw_text`), `page_id`, `url`, `masked_file` |
| `scope` | `in_scope[]`, `out_of_scope[]` |
| `summary` | `goal`, `requirements_total`, `findings_total`, `findings_by_severity{High,Medium,Low}`, `risks_total`, `questions_total` |
| `requirements[]` | `id`, `title`, `section`, `status` (`OK`/`DEFECT`/`UNKNOWN`/`OUT_OF_SCOPE`), `finding_ids[]` |
| `findings[]` | `id` (`DEF-NN`), `req_ids[]`, `section`, `category` (`Gap`/`Ambiguity`/`Contradiction`/`Untestable`/`Security`), `severity`, `description`, `impact`, `evidence`, `status` |
| `risks[]` | `id` (`RISK-…`), `category`, `standard`, `severity`, `description`, `recommendation`, `req_ids[]` |
| `questions[]` | `id` (`Q-NN`), `audience` (`analyst`/`backend`/`frontend`/`security`), `ref`, `question`, `blocking` |
| `gate` | `id` = `GATE-QG1`, `status`, `reasons[]` |

Минимальный пример:

```json
{
  "run_id": "20261214T120000Z-fixture",
  "artifact": "ART-REVIEW",
  "version": 1,
  "generated_at": "2026-12-14T12:00:00Z",
  "source": { "type": "confluence", "page_id": "123", "url": null, "title": null, "masked_file": "requirements_masked.md" },
  "project_context": "MedTech auth platform",
  "compliance_standards": ["HIPAA"],
  "scope": { "in_scope": ["REQ-A-01…03"], "out_of_scope": ["UI"] },
  "summary": {
    "goal": "Регистрация, вход, аудит",
    "requirements_total": 3,
    "findings_total": 1,
    "findings_by_severity": { "High": 1, "Medium": 0, "Low": 0 },
    "risks_total": 1,
    "questions_total": 1
  },
  "requirements": [
    { "id": "REQ-A-02", "title": "Вход", "section": "2", "status": "DEFECT", "finding_ids": ["DEF-01"] }
  ],
  "findings": [
    {
      "id": "DEF-01",
      "req_ids": ["REQ-A-02"],
      "section": "2",
      "category": "Gap",
      "severity": "High",
      "description": "Не указан лимит попыток входа",
      "impact": "Невозможен детерминированный тест brute-force",
      "evidence": "«лимит попыток не указан»",
      "status": "OPEN",
      "resolution": null
    }
  ],
  "risks": [
    { "id": "RISK-SEC-01", "category": "Security", "severity": "High", "description": "Перебор пароля", "recommendation": "Порог и окно блокировки", "req_ids": ["REQ-A-02"] }
  ],
  "questions": [{ "id": "Q-01", "audience": "analyst", "ref": "REQ-A-02", "question": "Сколько попыток до блокировки?", "blocking": true }],
  "gate": { "id": "GATE-QG1", "status": "PASSED", "reasons": [] }
}
```

Структура человекочитаемого рендера (проверь, что JSON даёт все эти секции):

```markdown
# Отчет по анализу и аудиту требований (Requirements Review Report)

## 1. Краткая выжимка и Scope
* Цель системы, In-Scope, Out-of-Scope, итоговые счётчики

## 2. Сводная матрица классифицированных проблем
| № | DEF-ID | REQ-ID / Раздел | Тип | Описание | Влияние | Критичность | Статус |

## 3. Реестр рисков
| Risk-ID | Категория | Стандарт | Описание | Рекомендация | Критичность | REQ-ID |

## 4. Вопросы к стейкхолдерам
### Аналитик / Backend / Frontend / ИБ
1. **Q-01 / REQ-A-02:** … [blocking]

## 5. Реестр требований
| REQ-ID | Раздел | Требование | Статус | Дефекты |

## 6. Вывод по GATE-QG1
```

---

## 6. Completion Criteria (Критерии успешного завершения)
1. 100% требований из входного документа проанализированы и получили статус проверки.
2. Сформирован файл `artifacts/{RUN_ID}/requirements_review.json`, проходящий `schemas/review.schema.json` и `validate --stage qg1`.
3. Все обнаруженные проблемы имеют критичность (`High`/`Medium`/`Low`) и привязаны к конкретным `REQ-ID`.
4. Отсутствуют выдуманные факты и несуществующие требования (проверено по правилу Zero-Hallucination).