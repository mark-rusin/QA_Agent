# QA Agent — MedTech (Confluence → Jira / Qase)

Автономный QA-оркестратор для OpenCode V2: аудит требований из Confluence, декомпозиция в задачи Jira и проектирование тест-кейсов Qase с трассируемостью `REQ-ID → RISK-ID → JIRA-ID → QASE-TC-ID`.

## Что внутри

| Путь | Назначение |
|---|---|
| `.opencode/AGENTS.md` | Спецификация поведения агента (роль, scope, workflow, Quality Gates, правила публикации) |
| `.opencode/skills/requirement-review/` | Аудит требований → `requirements_review.md` |
| `.opencode/skills/task-design/` | Декомпозиция в задачи Jira → `jira_tasks.json` |
| `.opencode/skills/test-design/` | Тест-дизайн Qase → `qase_test_suite.json` |
| `.opencode/plugins/confluence.ts` | MCP-инструмент `confluence_get_page` (Confluence REST API v2) |
| `.opencode/opencode.json` | MCP-серверы `jira` (remote) и `qase` (local) |
| `.opencode/.env.example` | Шаблон секретов |
| `runs/{RUN_ID}/` | Изолированные результаты запуска: `out/` и `scratch/` |

## Требования

- OpenCode V2
- Node.js 20+ (для плагина и `npx @qase/mcp-server`)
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
   npm run typecheck
   ```

## Запуск

Попросите агента выполнить пайплайн по странице Confluence, например:

```text
Проанализируй требования по странице Confluence <URL/pageId> и выполни полный цикл:
requirement-review → task-design + test-design → summary.
```

Публикация в Jira/Qase выполняется только после Quality Gate 2 и явного подтверждения человека (`AGENTS.md` §7.2). Артефакты пишутся в `runs/{RUN_ID}/out`:

- `requirements_review.md`
- `jira_tasks.json`
- `qase_test_suite.json`
- `agent_summary.md` (включая матрицу трассируемости)

## Ключи проектов

`MED` / `MEDTECH` / `KAN` / `MT` в примерах — только иллюстрации. Фактические `project_key` и `project_code` передаются на входе и проверяются на доступность (`jira.listJiraProjects`, `qase_list {entity: "project"}`).

## Безопасность

- `.env`, `.opencode/secrets/` и `runs/` исключены из git корневым `.gitignore`.
- В репозитории нет реальных токенов; в артефактах PII/PHI маскируются (`***`).
- Перед публикацией репозитория проверьте `git status` и историю на случай ранее закоммиченных секретов.
- При подозрении на утечку отзовите токен Confluence/Qase и выпустите новый.
