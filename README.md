# deprecated-model-check

![deprecated-model-check demo](demo.png)

**Find every LLM model ID in your repo that providers have already deprecated, removed, retired, or silently rerouted — before an SDK upgrade breaks your app at runtime.** On the bundled demo repo it finds 9 hits across 3 files in **0.0558 s** (median of 7 `--demo` runs, measured 2026-12-02). Stdlib only, no API key, no network.

## Why now

**Status 2026-12-02:** the list grew again this week. Claude Sonnet 4.5 (`claude-sonnet-4-5-20250929` and the `claude-sonnet-4-5` alias) retired on the Claude API on 2026-11-30 — requests to it now fail, and Anthropic recommends `claude-sonnet-5-5`. From 2026-12-01, Gemini API requests to `gemini-2.5-pro` route to `gemini-3.8-flash` and `gemini-2.5-flash` routes to `gemini-3.5-flash-lite`, billed at the new model rates: your pinned ID still "works", but a different model answers and a different price applies. This tool now reports that case as **rerouted**, distinct from **removed** and **retired**.

The original batch still applies: on 2026-11-27, Cline v4.1.28 refreshed its model catalog and removed deprecated IDs — `gpt-4o`, `gpt-4.1`, `gpt-5`, `gpt-5-mini`, `gpt-5.1`, `gpt-5.3-codex`, `o3`, `o3-pro` — and `gpt-5.3-codex-spark` is no longer listed for ChatGPT subscriptions. The same day, Pydantic AI v2.77.0 started raising `DeprecatedModelWarning` for requests targeting deprecated Anthropic or OpenAI models. If your code, config, or docs still pin one of these IDs, you find out from a warning in production, a failed request, or a silent reroute. This tool finds them first, with file and line numbers, and exits 1 so CI can gate on it.

## Quick start (30 seconds, zero setup)

```bash
git clone https://github.com/Mahgal/deprecated-model-check.git
cd deprecated-model-check
python3 deprecated_model_check.py --demo     # bundled demo repo
python3 deprecated_model_check.py /path/to/your/repo
```

## What it shows

Real output of `python3 deprecated_model_check.py --demo` (captured verbatim to `demo.txt`):

```text
deprecated-model-check  examples/demo-repo
File                         Line   Model                  Status
--------------------------------------------------------------------------
README.md                    3      gpt-5.1                removed
app.py                       3      gpt-4o                 removed
app.py                       4      o3                     removed
app.py                       5      gpt-5-mini             removed
app.py                       6      claude-sonnet-4-5-20250929 retired
config.yaml                  2      gpt-4.1                removed
config.yaml                  3      gpt-5.3-codex          removed
config.yaml                  4      gpt-5.3-codex-spark    unlisted
config.yaml                  5      gemini-2.5-pro         rerouted

9 hit(s), 9 deprecated model(s): claude-sonnet-4-5-20250929, gemini-2.5-pro, gpt-4.1, gpt-4o, gpt-5-mini, gpt-5.1, gpt-5.3-codex, gpt-5.3-codex-spark, o3
Fix: point each hit at a model your provider still lists;
retired IDs fail, rerouted IDs silently run (and bill as) a different model.
```

Before: grepping by hand and hoping you remembered every ID. After: one table, every hit located. Matching is boundary-aware — `gpt-4o-mini` does not match `gpt-4o`, `gpt-5.1` is reported as itself rather than as `gpt-5`, and `gemini-2.5-flash-lite` does not match the rerouted `gemini-2.5-flash`. Exit code is 1 when hits exist (the demo exits 1 by design), 0 when clean, 2 on error. `--json` gives machine-readable output for scripts and agents.

Honest boundary: the deprecation list is bundled and sourced (each entry carries its source note in the code), not fetched live. A model deprecated after 2026-12-02 will not be flagged until the list is updated.

## Tests

```bash
python3 tests/run_tests.py   # 11/11, stdlib only
```

Covers detection with line numbers, the boundary cases (`gpt-4o-mini`, `gpt-5.1` vs `gpt-5`, `gemini-2.5-flash-lite`), the retired and rerouted statuses, `.git`/binary skipping, exit codes, JSON output, and the demo fixture's exact model set.

## License

MIT
