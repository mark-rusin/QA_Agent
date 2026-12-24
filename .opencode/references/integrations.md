# Integrations & Protocols (reference)

> Детализация `.opencode/AGENTS.md` §6 и §9. Читать перед write-операцией во внешнюю систему, при настройке доступа, при ретраях и reconciliation.
> Решение и инварианты HITL — `.opencode/AGENTS.md` §6 (`POL-HITL`); процедура — §5 этого файла. Этот файл не может ослаблять `POL-HITL`.

---

## 1. Адаптеры инструментов

Взаимодействие с внешними системами — только через инструменты окружения. При расхождении приоритет имеет контракт установленного MCP-сервера/плагина.

1. **`confluence_get_page`** *(плагин `.opencode/plugins/confluence.ts`)*: чтение страницы по `pageId` через REST API v2 (`body-format=storage`). Аутентификация — `CONFLUENCE_URL`, `CONFLUENCE_EMAIL`, `CONFLUENCE_API_TOKEN` из `.opencode/.env`; значения не выводятся в артефакты.
2. **`jira`** *(MCP, Atlassian remote)*: чтение (`executeRead`: `listJiraProjects`, `getJiraIssue`, `searchJiraIssuesUsingJql`), запись (`executeWrite`: `createJiraIssue`), плюс Confluence-инструменты.
3. **`qase`** *(MCP, `@qase/mcp-server`)*: `qase_project_context`, `qase_list`, `qase_get`, `qql_search`, `qase_case_bulk_create`, `qase_suite_create` и др. Перед первым использованием незнакомого инструмента — `qase_tool_help`.
4. **File System**: запись только в `artifacts/{RUN_ID}`; shell — только для `node scripts/*` (валидация и рендер).
5. **`scripts/qa-artifacts.mjs`**: `init` (каркас запуска), `validate` (схемы + сквозные проверки + скан маскирования), `render` (JSON → Markdown). Не ходит в сеть.

Маскирование PII/PHI выполняет агент по `POL-MASK`: отдельного `pii_masker`-модуля в поставке нет, но валидатор сканирует артефакты на незамаскированные секреты.

### 1.1. Матрица операций

| Система | Read | Write (только после §5) | Лимит на запрос |
|---|---|---|---|
| Confluence | `confluence_get_page`, `getConfluenceContent`, `searchConfluence` | — (out-of-scope) | — |
| Jira | `listJiraProjects`, `getJiraIssue`, `searchJiraIssuesUsingJql` | `createJiraIssue` / bulk | ≤50 issues |
| Qase | `qase_project_context`, `qase_list`, `qase_get`, `qql_search` | `qase_suite_create`, `qase_case_bulk_create` | ≤100 cases |

Update/delete существующих сущностей Jira/Qase, смена статусов и Test Runs — out-of-scope (`.opencode/AGENTS.md` §6, `POL-READONLY-EXT`).

### 1.2. Владение инструментами (мультиагентный режим)

| Агент | Confluence | Jira | Qase | File System |
|---|---|---|---|---|
| `qa-orchestrator` | чтение | чтение + запись по approval | чтение + запись по approval | запись в `artifacts/{RUN_ID}` + `scripts/*` |
| `requirement-reviewer` | — | — | — | чтение входа, запись своего JSON |
| `task-designer` | — | — | — | чтение входа, запись своего JSON |
| `test-designer` | — | — | — | чтение входа, запись своего JSON |

Почти всё здесь — соглашение, а не настройка: `permissions` в frontmatter сведены к минимуму. У субагентов остаётся только технический запрет `read` на `.opencode/.env*` и `.opencode/secrets/*`; `edit`, `shell`, `execute`, `subagent`, `webfetch` не ограничиваются — проект учебный, точечные запреты мешают правкам и отладке. Границы инструментов держатся на инструкциях агентов, их скиллах и механическом валидаторе `scripts/qa-artifacts.mjs`; субагент не вызывает MCP, потому что этого нет в его скилле, а не потому что ему отказано в правах.

Итог: субагент не создаёт задачи и кейсы по инструкции, а секреты не читает ещё и технически (`read`-deny). Любая внешняя запись — атрибут оркестратора.

---

## 2. Idempotency (безопасное повторное выполнение, `POL-IDEMPOTENT`)

Записи в Jira/Qase должны быть идемпотентны на уровне бизнес-ключа. Различай два горизонта:

* **Внутри запуска:** «не создать второй экземпляр того же `local_id` в этом прогоне». Ключ — `run:<RUN_ID>` + `local:<local_id>`.
* **Между запусками:** «не создать дубликат уже существующей сущности в целевом проекте, даже если `RUN_ID` и `local_id` другие». Ключ — `spec_key` (`AGENTS.md` §7.1): `REQ-ID` для Jira, `REQ-ID` + тип + хэш нормализованного заголовка для Qase.

`run:`-маркер решает только первую задачу. Защита от повторного анализа требований — вторая, и она **не** может опираться на `RUN_ID`: каждый повторный прогон получит новый `RUN_ID` и новый `local_id`, и `run:`-поиск законно ничего не найдёт.

1. **Stable key (`spec_key`).** Для Jira: `spec_key = <REQ-ID>` (плюс `issue_type` при нескольких задачах на одно требование — тогда `spec_key = <REQ-ID>#<slug>`. Неизменяемый slug берётся из нормализованного `summary`). Для Qase: `spec_key = <REQ-ID>#<type>#<hash8>`, где `hash8` — короткий SHA-256 от нормализованного `title` проверки (верхний регистр схлопнут, пробелы схлопнуты, синтетические данные удалены). `spec_key` пишется в артефакт и в маркер.
   * payload несёт три маркера одновременно: `run:<RUN_ID>` (внутри запуска), `local:<local_id>` (resume), `spec:<spec_key>` (между запусками). Jira — все три в `labels`; Qase — `run:`/`local:` в `tags`, `spec:` тоже в `tags` (Qase не имеет поля «внешний ключ» — тег является этим полем).
2. **Read-before-write, порядок проверки (сначала широкий ключ).**
   1. **Поиск по `spec:<spec_key>`** в целевом проекте/сьюте — **без** фильтра по `run:`. Найден — `SKIPPED_DUPLICATE` с `external_id` существующей сущности, причина в `error` = `"spec_key already exists"`, новый create не выполняется. Публикация не меняет существующую сущность (`POL-READONLY-EXT`).
   2. **Поиск по `run:<RUN_ID>`** — resume того же запуска. Найден — `SKIPPED_DUPLICATE`.
   3. **`getJiraIssue` по `local_id`** из `publication.json`/проекта, если поиск пуст (индекс Jira отстаёт — см. ниже).
   4. Всё пусто — create.
   5. **Неоднозначность** (два+ совпадения по `spec_key`, либо поиск вернул результат без подтверждения `local_id`) — **не создавай**, фиксируй `UNKNOWN`, эскалируй (§3 `failure-escalation.md`). «Пусто по одному виду поиска» ≠ «не существует».
   * **Jira: одного JQL недостаточно.** Поисковый индекс отстаёт от создания: только что созданная задача может не находиться по `labels` (наблюдалось: `project = KAN` отдаёт 0 issues при живых `KAN-8…KAN-19`). Порядок: `labels = "spec:<spec_key>"` → `labels = "run:<RUN_ID>"` → повтор после короткой паузы → `getJiraIssue` по каждому ключу из `publication.json` для обоих ключей → при сохраняющейся неоднозначности **не создавай**, фиксируй `UNKNOWN` и эскалируй. Пустой ответ поиска сам по себе не доказывает отсутствие сущности.
   * **Qase:** `qql_search`/`qase_list` по тегу `spec:<spec_key>` (нормализация: `spec_key` содержит `#`, тег Qase допускает его; для `qql_search` экранируй) и по `run:<RUN_ID>`. Теги возвращаются объектами `{title, internal_id}` — сравнивай по `title`.
3. **Persist immediately:** после **каждого** create атомарно обновляй `artifacts/{RUN_ID}/publication.json` (`local_id → external_id`, `spec_key`, тип, `status`, timestamp), не дожидаясь конца батча.
4. **Timeout / unknown:** при таймауте, 5xx или неоднозначном ответе не повторяй create вслепую — пометь `UNKNOWN`, перечитай целевую систему по `spec_key`, затем реши `SKIP` (найдено) или повтор.
5. **Batch partial:** фиксируй результат по каждому элементу; повторяй только элементы без подтверждённого ID.
6. **Resume:** повторный запуск с тем же `run_id` продолжается с mapping — уже созданные сущности не создаются снова.
7. **New run:** при новом `run_id` дедупликация по `spec_key` выполняется **всегда** и **в любом целевом проекте, который выбран для этого прогона**: если требования те же и спецификация не менялась, `spec_key` совпадёт и новый create не выполнится; найденный дубль фиксируется `SKIPPED_DUPLICATE` с `reason: "spec_key already exists (run <предыдущий RUN_ID>)"`. Если спецификация **изменилась**, изменится и `spec_key` (изменение требования отражается в `REQ-ID`/тексте) — прежний объект не перезаписывается; новый создаётся только по решению человека в рамках HITL (`approved_scope`), а старая сущность не удаляется (`POL-READONLY-EXT`).
8. **No rollback:** исправлять дубли и частичный сбой удалением/изменением существующих сущностей запрещено (§6 `AGENTS.md`, `POL-READONLY-EXT`).
9. **Limits:** Jira ≤50 issues, Qase ≤100 cases на запрос; лимит не отменяет per-item mapping.
10. **Approval ≠ idempotency:** подтверждение не разрешает повторное создание; ключ — mapping + `spec_key` + `run:`-маркер.

Структура `publication.json` — `.opencode/references/artifacts.md` §5 (поле `spec_key` обязательно в каждой записи `jira`/`qase`).

**Ограничение честности:** `spec_key` не защищает от дубликатов, если человек попросит удалить и пересоздать сущность, или если другая команда создаёт ту же сущность в обход маркера. Первое запрещено `POL-READONLY-EXT`; второе не видно по маркеру — защита работает только «для нашей команды». Это ограничение фиксируется в `manifest.outcome_reason`, когда в целевом проекте уже есть похожие сущности без `run:`/`spec:`-маркеров.

---

## 3. Secrets & Git hygiene (`POL-SECRETS`)

* **Confluence:** `CONFLUENCE_URL`, `CONFLUENCE_EMAIL`, `CONFLUENCE_API_TOKEN` — в `.opencode/.env`; шаблон — `.opencode/.env.example`.
* **Qase:** токен — в `.opencode/secrets/qase_api_token` (подставляется в `opencode.json` через `{file:secrets/qase_api_token}`); альтернатива — `{env:QASE_API_TOKEN}`.
* `.env`, `.opencode/.env`, `.opencode/secrets/`, `runs/`, `artifacts/*/attempts/`, `artifacts/*/raw_failed/` перечислены в `.gitignore` и **никогда** не коммитятся.
* Артефакты `artifacts/{RUN_ID}/*.json` и `reports/*.md` коммитить можно только после `validate --stage final` (он же сканирует маскирование) и `git status`.
* Перед push проверь diff на `ATATT…`, `eyJ…`, токены Qase, реальные email/телефоны.
* При подозрении на утечку токен немедленно отзывается и выпускается новый.

---

## 4. Tool Usage Rules (`POL-TOOL-USE`)

* Инструмент даёт техническую возможность, но не определяет профессиональное решение.
* Перед write проверь: действие относится к текущему Workflow, входной артефакт прошёл `validate`, целевой проект явно определён, действие разрешено Scope/Constraints.
* Не имитируй результат инструмента: успех фиксируется только по подтверждению внешней системы (ID/ответ).
* Недоступный инструмент не считается работающим: фиксируй `UNKNOWN`/`FAILED`.
* Read-before-write: проверяй существование целевой сущности/проекта до создания.
* Ретраи допустимы только для безопасных идемпотентных операций; auth/validation/permission/business-ошибки не ретраятся.
* Сохраняй результат каждого вызова (`success`/`error`/`unknown`) в `state.json`/`publication.json`.
* Не передавай секреты, токены и реальные PII/PHI в payload Jira/Qase; в артефактах — только маскированные значения.

### 4.1. Фактические имена входов (проверено на прогоне `20261214T153034Z-medtech-e2e`)

Держи в актуальном состоянии по факту ответов MCP, а не по памяти: расхождение имени поля стоит дороже повторного вызова.

| Операция | Имя поля | Замечание |
|---|---|---|
| `createJiraIssue` | `issueType` | **не** `issueTypeName`/`issueTypeId`; в team-managed проекте тип локализован (`Эпик`, `Задача`) |
| `createJiraIssue` | `parent` | связь Epic↔Task в team-managed — только через parent; Epic Link-поля нет, в `jira_tasks.json` пиши `epic_link_field: null` |
| `qase_case_create` / `qase_case_bulk_create` | `type` | каталог воркспейса (`functional`, `acceptance`, `smoke`, `security`, …), **не** `positive`/`negative` |
| `qase_case_create` / `qase_case_bulk_create` | `severity` | каталог воркспейса (`blocker`, `critical`, `major`, `normal`, `minor`, `trivial`), **не** High/Medium/Low |
| `qase_case_bulk_create` | `cases[]` | одно поле `suite_id` на элемент; батч ≤100; валидация целиком — один битый элемент отменяет весь батч |

Полярность тест-кейса (`positive`/`negative`/`boundary`) в Qase не выражается штатными полями — пиши её тегом `kind:<polarity>` и дублируй в `description`; схема `qase_test_suite.json` остаётся источником истины.


---

## 5. Процедура HITL (`POL-HITL`)

Применяется к: create в Jira/Qase; массовым операциям сверх лимитов; изменению scope/контракта/настроек проектов; любым бизнес-решениям. Update/delete существующих сущностей — не HITL, а `POL-READONLY-EXT` (запрет).

1. `GATE-QG2` = `PASSED`; целевой проект и scope явно определены.
2. Показать diff: операция (`create`), target project, counts, `local_id` + `REQ-ID`, отложенные/заблокированные, объём против лимитов.
3. Получить **явное** подтверждение (не «молчание», не таймаут, не «продолжай»); для этого используется `question`.
4. Записать approval в `publication.json`: `approved_by`, `approved_at`, `approved_scope`, `mode` — **до** первой записи.
5. Перевести `state.current_step` в `STEP_4_PUBLICATION`, публиковать только approved items.
6. Выполнить `STEP_5_FINALIZE`: перечитать созданное, сохранить фактические ID, перерендерить отчёты.

Правила:
* Подтверждение действует на конкретный batch/scope; изменение состава требует повторного.
* Отказ или отсутствие ответа: записи нет, `outcome` = `REQUIRES_HUMAN_DECISION` (если блокирует) либо `PARTIAL` (если независимые результаты сохранены).
* Останавливается только зависимый этап; независимые read-only результаты сохраняются.
* Approval не заменяет требования и не легитимизирует непроверенные данные.
