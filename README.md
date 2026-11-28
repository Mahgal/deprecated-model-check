# deprecated-model-check

![deprecated-model-check demo](demo.png)

**Find every LLM model ID in your repo that providers have already deprecated or removed — before an SDK upgrade breaks your app at runtime.** On the bundled demo repo it finds 7 hits across 3 files in **0.054 s** (median of 7 `--demo` runs, measured 2026-11-28). Stdlib only, no API key, no network.

## Why now

On 2026-11-27, Cline v4.1.28 refreshed its model catalog and removed deprecated IDs — `gpt-4o`, `gpt-4.1`, `gpt-5`, `gpt-5-mini`, `gpt-5.1`, `gpt-5.3-codex`, `o3`, `o3-pro` — and `gpt-5.3-codex-spark` is no longer listed for ChatGPT subscriptions. The same day, Pydantic AI v2.77.0 started raising `DeprecatedModelWarning` for requests targeting deprecated Anthropic or OpenAI models. If your code, config, or docs still pin one of these IDs, you find out from a warning in production or a failed request. This tool finds them first, with file and line numbers, and exits 1 so CI can gate on it.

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
config.yaml                  2      gpt-4.1                removed
config.yaml                  3      gpt-5.3-codex          removed
config.yaml                  4      gpt-5.3-codex-spark    unlisted

7 hit(s), 7 deprecated model(s): gpt-4.1, gpt-4o, gpt-5-mini, gpt-5.1, gpt-5.3-codex, gpt-5.3-codex-spark, o3
Fix: point each hit at a model your provider still lists;
Pydantic AI v2.77+ now warns on these, Cline v4.1.28 dropped them.
```

Before: grepping by hand and hoping you remembered every ID. After: one table, every hit located. Matching is boundary-aware — `gpt-4o-mini` does not match `gpt-4o`, and `gpt-5.1` is reported as itself, not as `gpt-5`. Exit code is 1 when hits exist (the demo exits 1 by design), 0 when clean, 2 on error. `--json` gives machine-readable output for scripts and agents.

## Tests

```bash
python3 tests/run_tests.py   # 8/8, stdlib only
```

Covers detection with line numbers, both boundary cases, `.git`/binary skipping, exit codes, JSON output, and the demo fixture's exact model set.

## License

MIT
