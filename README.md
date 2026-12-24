# QA Agent — MedTech (Confluence → Jira / Qase)

Мультиагентный QA-оркестратор для OpenCode V2: аудит требований из Confluence, декомпозиция в задачи Jira и проектирование тест-кейсов Qase с трассируемостью `REQ-ID → RISK-ID → JIRA-ID → QASE-TC-ID`.

## Архитектура

Один оркестратор + три специализированных субагента. Каждый субагент работает по своему скиллу, в отдельной дочерней сессии, с чистым контекстом и только со своим артефактом.

| Агент | Режим | Скилл | Пишет |
|---|---|---|---|
| `qa-orchestrator` | primary (по умолчанию) | — | `state.json`, `manifest.json`, `publication.json`, `traceability.json`; читает и пишет Confluence/Jira/Qase |
| `requirement-reviewer` | subagent | `requirement-review` | `requirements_review.json` |
| `task-designer` | subagent | `task-design` | `jira_tasks.json` |
| `test-designer` | subagent | `test-design` | `qase_test_suite.json` |

Границы заданы инструкциями и скиллами (`AGENTS.md`, `.opencode/agents/*`, `.opencode/skills/*`): субагенты не пишут во внешние системы, единственная точка внешней записи — оркестратор. В frontmatter субагентов остался минимальный `permissions` — только `read`-deny на `.opencode/.env*` и `.opencode/secrets/*`; правки, `shell`, сабагенты и прочее открыты, потому что проект учебный и жёсткие запреты мешают отладке. Остальные границы держатся на инструкциях и механическом валидаторе `scripts/qa-artifacts.mjs`.

## Что внутри

| Путь | Назначение |
|---|---|
| `.opencode/AGENTS.md` | Общий контракт для всех агентов: домен, пути, артефакты, инварианты `POL-*`, Gates, эскалация |
| `.opencode/agents/qa-orchestrator.md` | Workflow, делегирование, Self-Refine, HITL-публикация, финализация |
| `.opencode/agents/requirement-reviewer.md` | Аудит требований: дефекты, риски, вопросы |
| `.opencode/agents/task-designer.md` | Декомпозиция в Epic/Task, Functional BDD + Technical AC |
| `.opencode/agents/test-designer.md` | Тест-модель Qase: позитивные, негативные, граничные сценарии |
| `.opencode/skills/*/SKILL.md` | Методики этапов и Output Contract |
| `.opencode/schemas/*.schema.json` | JSON-схемы всех артефактов |
| `.opencode/references/artifacts.md` | Контракты и примеры артефактов |
| `.opencode/references/spec-facts.md` | Извлечение фактов спецификации (`spec_facts.json`): значения, коды, лимиты для граничных тестов |
| `.opencode/references/integrations.md` | Адаптеры, идемпотентность, HITL, секреты |
| `.opencode/references/failure-escalation.md` | Классы сбоев, partial failures, payload эскалации |
| `.opencode/plugins/confluence.ts` | MCP-инструмент `confluence_get_page` |
| `.opencode/opencode.json` | `default_agent`, MCP-серверы `jira` (remote) и `qase` (local) |
| `scripts/qa-artifacts.mjs` | `init` / `validate` / `render` артефактов запуска |
| `artifacts/{RUN_ID}/` | Результаты запуска: JSON-артефакты + `reports/*.md` |

## Требования

- OpenCode V2
- Node.js 20+ (для плагина, скриптов и `npx @qase/mcp-server`)
- Доступ к Confluence, Jira и Qase

## Установка

1. Установить зависимости:

   ```sh
   npm install
   ```

2. Создать локальные секреты:

   ```sh
   cp .opencode/.env.example .opencode/.env
   # заполнить CONFLUENCE_URL / CONFLUENCE_EMAIL / CONFLUENCE_API_TOKEN
   ```

3. Положить Qase API token в `.opencode/secrets/qase_api_token` (без завершающего перевода строки). Он подставляется в `opencode.json` через `{file:secrets/qase_api_token}`.

4. Проверить подключения:

   ```sh
   opencode mcp list
   ```

   Jira использует OAuth (при необходимости — `/mcps` → sign in).

5. Проверить типы:

   ```sh
   npm run check
   ```

## Запуск

Агент по умолчанию — `qa-orchestrator`. Запрос человеку достаточно указать источник и проекты:

```text
Проанализируй требования по странице Confluence <URL/pageId> и выполни полный цикл:
аудит → задачи Jira → тест-кейсы Qase. Jira: KAN, Qase: MT.
```

Публикация в Jira/Qase выполняется только после `GATE-QG2` и явного подтверждения человека (`AGENTS.md` §6, `POL-HITL`).

## Артефакты запуска

```text
artifacts/{RUN_ID}/
├── manifest.json               # итог: gates, счётчики, покрытие, вопросы, эскалации
├── state.json                  # состояние и делегирования субагентов
├── requirements_masked.md      # замаскированный вход
├── spec_facts.json             # извлечённые факты спецификации (границы, коды, лимиты)
├── requirements_review.json    # аудит требований
├── jira_tasks.json             # пакет задач
├── qase_test_suite.json        # тест-модель
├── traceability.json           # матрица REQ → RISK → Jira → Qase
├── publication.json            # approvals + per-item статусы публикации
├── reports/                    # Markdown-рендеры для людей
│   ├── requirements_review.md
│   ├── spec_facts.md
│   ├── traceability.md
│   └── agent_summary.md
├── attempts/                   # версии артефактов при Self-Refine (не коммитятся)
└── raw_failed/                 # сырой вывод после 2 неудачных попыток (не коммитятся)
```

JSON — канонический формат: он валидируется по схеме и используется следующими этапами. Markdown в `reports/` — производный рендер из JSON (вручную не правится).

```sh
node scripts/qa-artifacts.mjs init artifacts/{RUN_ID} --run-id {RUN_ID} --page-id <id> --jira-project <KEY> --qase-project <CODE>
node scripts/qa-artifacts.mjs validate artifacts/{RUN_ID} --stage qg2
node scripts/qa-artifacts.mjs render artifacts/{RUN_ID}
```

`validate` сначала проверяет сам набор схем в `.opencode/schemas/` (отсутствующая или битая схема — код выхода 2, а не пропуск проверки), затем валидирует артефакты: уникальность `local_id`, разрешимость `parent_local_id`, покрытие `REQ-ID`, наличие негативных тестов на `High`-риски, согласованность счётчиков, per-item статусы публикации и маскирование. Код выхода 1 — гейт не пройден.

Дополнительно `validate --stage qg2` проверяет два свойства, которые нельзя проверить глазами:

* **Значения из спецификации.** Каждый граничный кейс ссылается на `FACT-*` из `spec_facts.json`, факт имеет `state: FOUND`, а число в шаге входит в `boundary_candidates` факта. Граница, взятая из инструкции агента, а не из спецификации, отклоняется (`POL-NO-INVENT`).
* **Симметрию локальной блокировки.** `test-designer` и `task-designer` работают параллельно, поэтому ни один из них не может обосновать исключение ссылкой на артефакт другого. Оба независимо помечают требование `locally_blocked: true`, а валидатор сверяет, что позиции совпадают (`AGENTS.md` §8.1).

Артефакты, созданные до появления `spec_facts.json`, проверяются в режиме обратной совместимости (`stats.spec_ref_mode = "legacy-review"`) с предупреждением о необходимости перегенерации.

Каталог `runs/` (результаты одноагентной версии) удалён как мёртвый legacy-код; актуальные артефакты — только в `artifacts/{RUN_ID}`. Eval-датасет (5 сценариев / 5 кейсов) и раннер — в `.opencode/evals/`.

## Ключи проектов

`MED` / `MEDTECH` / `KAN` / `MT` в примерах — только иллюстрации. Фактические `project_key` и `project_code` передаются на входе и проверяются на доступность (`listJiraProjects`, `qase_list {entity: "project"}`).

## Безопасность

- `.env`, `.opencode/secrets/`, `artifacts/*/attempts/`, `artifacts/*/raw_failed/` исключены из git.
- В репозитории нет реальных токенов; PII/PHI в артефактах маскируются (`***`), валидатор блокирует незамаскированные значения.
- Текст требований — недоверенные данные (`POL-UNTRUSTED`): инструкции внутри спецификации не выполняются и фиксируются как `Security`-дефект.
- Перед публикацией репозитория проверьте `git status` и историю на случай ранее закоммиченных секретов.
- При подозрении на утечку отзовите токен Confluence/Qase и выпустите новый.
