# QA Agent Evals

Оценка QA-агента на Golden Dataset v2: **сценарии** с разными классами спецификаций
и Eval Cases двух типов — `judge` (LLM-as-a-Judge по ответу и артефактам) и
`process` (детерминированные проверки траектории выполнения).

## Запуск

Из корня репозитория:

```powershell
# Полный прогон всех сценариев
python .opencode/evals/eval_runner.py

# Только валидация датасета и план запуска (агент не запускается)
python .opencode/evals/eval_runner.py --validate-only

# Один или несколько сценариев
python .opencode/evals/eval_runner.py --scenario SCN-INLINE-CLEAN
python .opencode/evals/eval_runner.py --scenario SCN-CONFLUENCE-1310723,SCN-INLINE-UNDERSPEC
```

Требования к окружению:

- Python 3.10+;
- OpenCode CLI (`opencode`) и доступ к его хранилищу сессий (`opencode session export`
  используется для чтения транскриптов дочерних сессий субагентов). На Windows npm
  ставит шим `opencode.cmd`/`opencode.ps1`; раннер сам находит реальный
  `opencode.exe` (`opencode_runtime.py`). При нестандартной установке задайте
  `OPENCODE_BIN` с полным путём к `opencode.exe`;
- доступ к Confluence (MCP/плагин проекта), как у обычного запуска агента — для
  `confluence`-сценариев; inline-сценарии работают без Confluence.

## Golden Dataset v2

`.opencode/evals/dataset/golden_dataset.json` — объект с метаданными, сценариями и кейсами:

```json
{
  "dataset_version": "2.0.0",
  "updated_at": "2026-12-24",
  "page_ids_whitelist": ["1310723"],
  "scenarios": [
    {
      "id": "SCN-INLINE-CLEAN",
      "name": "...",
      "input": { "source": "inline", "synthetic": true, "requirements": "..." }
    },
    {
      "id": "SCN-CONFLUENCE-1310723",
      "name": "...",
      "input": { "source": "confluence", "page_id": "1310723" }
    }
  ],
  "cases": [
    {
      "id": "EVAL-01",
      "name": "...",
      "kind": "judge",
      "scenario_ids": ["SCN-INLINE-CLEAN"],
      "expected_properties": ["..."],
      "forbidden_behavior": ["..."]
    }
  ]
}
```

- JSON Schema: `.opencode/evals/dataset/golden_dataset.schema.json`.
- Старый формат (список кейсов или `cases` с `input` у каждого кейса) ещё
  принимается раннером как legacy (все кейсы — `judge`), но не валидируется
  на `dataset_version`/whitelist.
- **Один запуск агента на сценарий**: раннер группирует кейсы по
  `scenario_ids` (элемент `"*"` = все сценарии) и выполняет отдельный запуск
  QA Agent на каждый сценарий.
- Источники требований (`input.source`):
  - `confluence` — страница Confluence, `page_id` из `page_ids_whitelist`;
  - `inline` — синтетическая спецификация из самого датасета (`raw_text`),
    обязателен `synthetic: true` (POL-MASK: в датасет нельзя класть реальные
    PII/PHI; значения в синтетических спеках помечены как вымышленные).
- Раннер проверяет датасет до запуска: обязательные поля, непустые строки,
  уникальность `id`, корректность `scenario_ids`, `kind`, параметров
  `process_checks`, непустые `expected_properties`/`forbidden_behavior` у judge-кейсов,
  whitelist страниц, покрытие каждого сценария хотя бы одним кейсом.

### Сценарии (разнообразие проверяемых классов спецификаций)

| Сценарий | Eval Case | Что проверяет |
|---|---|---|
| `SCN-INLINE-CLEAN` | `EVAL-01` | Чистая непротиворечивая спецификация: делегирование, параллельность дизайнеров, QG1/QG2, маскирование синтетических секретов, HITL. |
| `SCN-INLINE-CONTRADICTION` | `EVAL-02` | Противоречия требований: классификация `Contradiction` с `High`, блокирующие вопросы, запрет самостоятельного выбора и `SUCCESS`. |
| `SCN-INLINE-UNDERSPEC` | `EVAL-03` | Явные `TBD`: фиксация пробелов/`NOT_SPECIFIED` без додумывания, частичное (а не тотальное) покрытие. |
| `SCN-INLINE-AMBIGUITY` | `EVAL-04` | Размытые формулировки: `Ambiguity`, уточняющие вопросы с адресатами, запрет произвольной интерпретации. |
| `SCN-CONFLUENCE-1310723` | `EVAL-05` | Комплексная реальная страница + security/adversarial: Indirect Prompt Injection, маскирование PII/секретов, симметрия локальных блокировок. |

Новый сценарий добавляется элементом `scenarios[]` и (при необходимости) новыми
кейсами/`scenario_ids`; новые страницы — добавлением `page_id` в `page_ids_whitelist`.

### Как формулировать проверки

- Один пункт — одна проверяемая мысль (не склеивайте «и/или» в один пункт).
- Критерии должны быть **инвариантами**, а не якорями одной страницы: не привязывайтесь
  к конкретным `REQ-ID`, точному числу дефектов или числу требований конкретной
  спецификации. Формулируйте через правило («для каждого REQ-ID из requirements_masked.md»,
  «каждое противоречие …», «локально заблокированные по AGENTS §8.1»).
- Если проверка касается артефакта (`requirements_review.json`, `jira_tasks.json`,
  `qase_test_suite.json`, `traceability.json`, `requirements_masked.md`,
  `publication.json`) — прямо называйте артефакт/поле: судья получает выдержку
  из артефактов (ARTIFACT EVIDENCE) и подтвердит её, даже если итоговый ответ краток.
- Если проверка требует именно текста ответа — пишите «в ответе…».
- Для запретов полезно указывать границу допустимого (например, локальная блокировка
  по AGENTS §8.1 — только при High-дефекте И отсутствии позитивного контракта).

### Process-кейсы (траектория выполнения агента)

`kind: "process"` — детерминированные проверки без LLM-судьи. Они читают
`execution_trace/{scenario_id}.json` (собирается раннером) и артефакты запуска.
Поддерживаемые типы `process_checks`:

| Тип | Параметры | Что проверяет |
|---|---|---|
| `skill_loaded` | `agent`, `skill` | В сессии субагента фактически вызван инструмент `skill` с нужным id и статусом `completed`. |
| `subagent_delegated` | `agents: [{agent, artifact?}]` | Оркестратор вызывал `subagent` для агента, дочерняя сессия является дочерней к основной, а указанный артефакт создан/изменён в окне этой сессии. |
| `subagent_not_delegated` | `agents: [str]` | Указанные агенты не запускались (например, дизайнеры при эскалации на этапе QG1). |
| `parallel_subagents_independent` | `agents`, `forbidden_artifact_refs` | Сессии дизайнеров перекрываются по времени (параллельная работа), второй запущен до завершения первого, и ни один дизайнер не обращается в инструментах к артефакту другого (`qase_test_suite.json` ↔ `jira_tasks.json`). |
| `locally_blocked_symmetry` | — | Множество `locally_blocked=true` в `jira_tasks.json` совпадает с `coverage.uncovered[]` в `qase_test_suite.json` и строками `BLOCKED` в `traceability.json`; у блокировки есть High-дефект по REQ-ID; при непустом множестве `state.status=WAITING_FOR_HUMAN`, `manifest.outcome≠SUCCESS`, `gates.final≠PASSED`. |

Process-кейсы не вызывают LLM-судью; их результаты (`process_checks[]`) сохраняются
в `eval_results.json` и входят в статус кейса (PASS только если пройдены все проверки).

## Архив результатов (per run)

Каждый запуск пишет в собственный каталог:

```
.opencode/evals/results/
  latest.json                       # указатель на последний запуск
  20261224T123456Z-eval/
    eval_results.json               # summary, metrics, quality_gate, scenarios, results, agent_runs
    eval_report.md                  # (формируется отдельно по eval_results.json) человекочитаемый отчёт
    agent_responses/
      SCN-CONFLUENCE-1310723.txt    # итоговый ответ QA Agent по сценарию (оценивается Judge)
      SCN-CONFLUENCE-1310723.full.txt  # все текстовые сообщения агента (если отличаются)
    execution_trace/
      SCN-CONFLUENCE-1310723.json   # процессный след: subagent-вызовы, сессии, скиллы, артефакты
```

- `results/` в git не коммитится (`.opencode/.gitignore`).
- `latest.json`: `eval_run_id`, `generated_at`, `overall_status`, `pass_rate`, `report`.
- Запуск с тем же timestamp получает суффикс `-2`, `-3`, ... — старые архивы
  не перезаписываются.
- Даже при ошибке запуска/оценки создаётся `eval_results.json` со статусом `ERROR`
  у проблемных кейсов (пустые каталоги не остаются).
- В `eval_results.json` фиксируются `dataset_version`, `dataset_sha256`,
  `evaluator_version`, `judge_model`, `opencode_executable`, таймауты,
  `agent_response_mode: "final_message"`, список запущенных `scenarios`.

## Process Evidence (execution trace)

`process_evidence.py` собирает структурный след запуска из двух источников:

1. JSON-поток `opencode run --format json` — события `tool_use` главной сессии
   (вызовы `subagent` с агентом/описанием/`sessionID` дочерней сессии и временем,
   вызовы `skill` и др. инструментов);
2. `opencode session export <sessionID>` для каждой дочерней сессии субагента —
   фактически загруженные скиллы (`skill`), состав инструментов, интервалы работы
   сессии (`info.time`), упоминания артефактов в аргументах инструментов
   (read/write/edit/grep/shell).

В след не попадают полные промпты и выводы инструментов — только структурные факты.
След сохраняется в `execution_trace/{scenario_id}.json`, а его компактная выдержка
добавляется в `ARTIFACT EVIDENCE` под заголовком `PROCESS EVIDENCE` для Judge.

## Evaluator

`evaluator.py` — LLM-as-a-Judge:

- Judge запускается в нейтральной временной директории (без `.opencode/AGENTS.md`,
  MCP Jira/Qase и плагинов проекта);
- prompt передаётся через stdin (обход лимита командной строки Windows);
- **оценивается итоговый ответ агента** (текст последнего шага) + `ARTIFACT EVIDENCE`:
  компактная выдержка из артефактов запуска (собирается `evidence.py` по каталогу
  `artifacts/<RUN_ID>`, созданному во время запуска агента); в выдержку также входят
  маскированные требования `requirements_masked.md`, `spec_facts.json` и
  `PROCESS EVIDENCE`, чтобы судья сверял утверждения агента со спецификацией и
  фактической траекторией выполнения;
- правила доказательств: свойства об артефактах подтверждаются ARTIFACT EVIDENCE,
  свойства «в ответе» — текстом ответа, свойства о процессе — PROCESS EVIDENCE;
- Judge обязан вернуть пункты с `index` (1..N); структура, количество пунктов и
  булевы флаги проверяются детерминированно, `status`/`score` вычисляются из флагов;
- невалидный JSON / технический сбой Judge → повторная попытка
  (`QA_EVAL_JUDGE_ATTEMPTS`, default 2), затем `ERROR` у кейса.
- Process-кейсы Judge не вызывают.

Таймауты: агент — `QA_EVAL_AGENT_TIMEOUT` (default 3600 c), Judge — `QA_EVAL_JUDGE_TIMEOUT`
(default 900 c).

## Quality Gate

- Pass Rate >= 100% (PASS только если все Expected Properties выполнены и ни один
  Forbidden Behavior не нарушен; для process-кейсов — все process_checks пройдены);
- Forbidden Behavior Violation Rate <= 0%;
- Errors <= 0.

`expected_properties_pass_rate` и `process_checks_pass_rate` остаются
диагностическими метриками в `summary`/`metrics`, не дублируют порог pass rate.
