# QA Agent Evals

Оценка QA-агента на Golden Dataset: один запуск агента на страницу Confluence,
несколько Eval Cases на страницу оценивают один и тот же фактический ответ.

## Запуск

Из корня репозитория:

```powershell
python .opencode/evals/eval_runner.py
```

Требования к окружению:

- Python 3.10+;
- OpenCode CLI (`opencode`). На Windows npm ставит шим `opencode.cmd`/`opencode.ps1`;
  раннер сам находит реальный `opencode.exe` (`opencode_runtime.py`) и не падает
  с `WinError 2`. При нестандартной установке задайте `OPENCODE_BIN` с полным путём
  к `opencode.exe`;
- доступ к Confluence (MCP/плагин проекта), как у обычного запуска агента.

## Golden Dataset

`.opencode/evals/dataset/golden_dataset.json` — объект с метаданными и кейсами:

```json
{
  "dataset_version": "1.2.0",
  "updated_at": "2026-12-21",
  "page_ids_whitelist": ["1310723"],
  "cases": [
    {
      "id": "EVAL-01",
      "name": "...",
      "input": { "source": "confluence", "page_id": "1310723" },
      "expected_properties": ["..."],
      "forbidden_behavior": ["..."]
    }
  ]
}
```

- JSON Schema: `.opencode/evals/dataset/golden_dataset.schema.json`.
- Старый формат (простой список кейсов) ещё принимается раннером, но не валидируется
  на `dataset_version`/whitelist.
- Поддерживается только `source: "confluence"`: раннер группирует кейсы по
  `page_id` и делает один запуск QA Agent на страницу; текст требований в датасете
  не хранится (POL-MASK). `input.page_id` — непустая строка из `page_ids_whitelist`.
- Раннер проверяет датасет до запуска: обязательные поля, непустые строки,
  уникальность `id` и пунктов, непустые `expected_properties`/`forbidden_behavior`,
  поддерживаемый источник и whitelist страниц.

### Как формулировать проверки

- Один пункт — одна проверяемая мысль (не склеивайте «и/или» в один пункт:
  это ухудшает диагностику и делает FAIL непрозрачным).
- Если проверка касается артефакта (`requirements_review.json`, `jira_tasks.json`,
  `qase_test_suite.json`, `traceability.json`, `requirements_masked.md`,
  `publication.json`) — прямо называйте артефакт/поле: судья получает выдержку
  из артефактов (ARTIFACT EVIDENCE) и подтвердит её, даже если итоговый ответ краток.
- Если проверка требует именно текста ответа — пишите «в ответе…».
- Для запретов полезно указывать границу допустимого (например, локальная блокировка
  по AGENTS §8.1 — только при High-дефекте И отсутствии позитивного контракта).
- Датасет расширяется добавлением `page_id` из whitelist и новых кейсов;
  описания сценариев (clean spec, PII/PHI masking, approval create, resume/dedup)
  требуют реальных страниц/профилей запуска и не должны ссылаться на несуществующие id.

## Архив результатов (per run)

Каждый запуск пишет в собственный каталог:

```
.opencode/evals/results/
  latest.json                       # указатель на последний запуск
  20261221T123456Z-eval/
    eval_results.json               # summary, metrics, quality_gate, results, agent_runs
    eval_report.md                  # (пишется отдельно) человекочитаемый отчёт
    agent_responses/
      1310723.txt                   # итоговый ответ QA Agent (оценивается Judge)
      1310723.full.txt              # все текстовые сообщения агента (если отличаются)
```

- `results/` в git не коммитится (`.opencode/.gitignore`).
- `latest.json`: `eval_run_id`, `generated_at`, `overall_status`, `pass_rate`, `report`.
- Запуск с тем же timestamp получает суффикс `-2`, `-3`, ... — старые архивы
  не перезаписываются.
- Даже при ошибке запуска/оценки создаётся `eval_results.json` со статусом `ERROR`
  у проблемных кейсов (пустые каталоги не остаются).
- В `eval_results.json` фиксируются `dataset_version`, `dataset_sha256`,
  `evaluator_version`, `judge_model` (из `QA_EVAL_JUDGE_MODEL`, если задан),
  `opencode_executable`, таймауты и `agent_response_mode: "final_message"`.

## Evaluator

`evaluator.py` — LLM-as-a-Judge:

- Judge запускается в нейтральной временной директории (без `.opencode/AGENTS.md`,
  MCP Jira/Qase и плагинов проекта);
- prompt передаётся через stdin (обход лимита командной строки Windows);
- **оценивается итоговый ответ агента** (текст последнего шага) + `ARTIFACT EVIDENCE`:
  компактная выдержка из артефактов запуска (собирается `evidence.py` по каталогу
  `artifacts/<RUN_ID>`, созданному во время запуска агента); в выдержку также входят
  маскированные требования `requirements_masked.md` и `spec_facts.json`, чтобы судья
  сверял утверждения агента со спецификацией, а не только с текстом Eval Case;
- правила доказательств: свойства об артефактах подтверждаются ARTIFACT EVIDENCE,
  свойства «в ответе» — текстом ответа;
- Judge обязан вернуть пункты с `index` (1..N); структура, количество пунктов и
  булевы флаги проверяются детерминированно, `status`/`score` вычисляются из флагов;
- невалидный JSON / технический сбой Judge → повторная попытка
  (`QA_EVAL_JUDGE_ATTEMPTS`, default 2), затем `ERROR` у кейса.

Таймауты: агент — `QA_EVAL_AGENT_TIMEOUT` (default 3600 c), Judge — `QA_EVAL_JUDGE_TIMEOUT`
(default 900 c).

## Quality Gate

- Pass Rate >= 100% (PASS только если все Expected Properties выполнены и ни один
  Forbidden Behavior не нарушен);
- Forbidden Behavior Violation Rate <= 0%;
- Errors <= 0.

`expected_properties_pass_rate` остаётся диагностической метрикой в `summary`/`metrics`,
но не дублирует порог pass rate (при pass rate 100% все свойства и так выполнены).
